"""Single-pass portrait export with floating-point shutter accumulation."""

from pathlib import Path

import cv2 as cv
import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter1d

from ..camera import project
from ..characters import _material, _palette, _skull
from ..core import Mesh, V, ease, unit
from ..context import create_context
from ..export import _font, caption, caption_groups, draw_text
from ..lighting import SUNS, sunlight
from ..transitions import apply

cv.setNumThreads(3)
quad = """out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,0.,1.);
}"""


def _code(path):
    return (
        Path(__file__).parent / "shaders" / (path if path.endswith(".glsl") else path + ".glsl")
    ).read_text(encoding="utf-8-sig")


def _set_uniform(p, **args):
    for k, v in args.items():
        if k not in p:
            continue
        if isinstance(v, np.ndarray):
            p[k].write(v.astype("f4").tobytes())
        else:
            p[k].value = v


def _load_texture(ctx, ar, mips=True):
    h, w, d = ar.shape
    tex = ctx.texture((w, h), d, np.ascontiguousarray(ar))
    tex.repeat_x = tex.repeat_y = False
    if mips:
        tex.build_mipmaps()
    return tex


def _textures(ctx, signs):
    title, *labels = (*signs, "", "", "")

    def draw(im, pos, text, size):
        font = _font(size)
        draw = ImageDraw.Draw(im)
        if font.getlength(text) > im.width:
            font = _font(max(1, int(size * im.width / font.getlength(text))))
        draw_text(draw, pos, text, font, 255, anchor="mm")

    a = Image.new("L", (2048, 180))
    draw(a, (1024, 84), title, 144)
    letters = _load_texture(ctx, np.asarray(a)[:, :, None])
    noise = np.random.default_rng(42).random((1024, 1024, 3), dtype="f4")
    for ch, sig in [(0, 13), (1, 4), (2, 1.3)]:
        a = gaussian_filter1d(
            gaussian_filter1d(noise[:, :, ch], sig, axis=0, mode="wrap"), sig, axis=1, mode="wrap"
        )
        noise[:, :, ch] = 0.5 + (a - 0.5) * 0.177 / a.std()
    field = _load_texture(ctx, np.clip(noise * 255, 0, 255).astype("u1"))
    field.repeat_x = field.repeat_y = True
    sign = Image.new("L", (1024, 432))
    for j, label in enumerate(labels[:2]):
        draw(sign, (512, 108 + j * 216), label, 174)
    return letters, field, _load_texture(ctx, np.asarray(sign)[:, :, None])


class Renderer:
    def __init__(self, scene, width=540, words=()):
        self.scene = scene
        self.words = [w for w in words if w["s"] >= scene.audio_start]
        if scene.caption_words > 1:
            self.words = caption_groups(self.words, scene.caption_words)
        self.w = width
        self.h = width * 16 // 9
        ctx = self.ctx = create_context()
        print(ctx.info["GL_RENDERER"], flush=True)
        import os
        inner=int(os.getenv("INNER",str(width)))
        size=(inner,inner*16//9)
        scale = 2 if width == 2160 else 1

        def target():
            tex = ctx.texture(size, 4, dtype="f2")
            tex.repeat_x = tex.repeat_y = False
            return ctx.framebuffer(tex, ctx.depth_renderbuffer(size)), tex

        self.img, self.ct = target()
        self.final, _ = target()
        src = _code("common.glsl").replace(
            "#scene",
            scene.shader
            or """
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){}
""",
        )

        def program(vert, frag):
            pixel = src.replace("#version 330", "#version 330\n#define FRAGMENT", 1)
            return ctx.program(vertex_shader=src + vert, fragment_shader=pixel + frag)

        self.model = program(_code("model.vert"), _code("model.frag").replace("#costume", _code("costume.glsl")))
        self.post = program(quad, _code("finish.frag"))
        self.sky = program(quad.replace("0.,1.);","0.999999,1.);"), "in vec2 uv;out vec4 color;void main(){color=vec4(sky(ray(uv)),360.);}")
        self.flat = ctx.vertex_array(self.sky, [])
        self.fx = ctx.vertex_array(self.post, [])
        self.snow = program(_code("spray.vert"), _code("spray.frag"))
        self.drops = ctx.buffer(reserve=490000, dynamic=True)
        self.spray = ctx.vertex_array(self.snow, [(self.drops, "3f 4f /i", "center", "settings")])
        self.letters, self.field, self.signs = _textures(ctx, scene.signs)
        self.art = None
        if scene.art is not None:
            self.art = _load_texture(ctx, np.asarray(scene.art)[::-1])
            self.art.anisotropy = 8.0
        self.signs.use(6)
        self.letters.use(1)
        self.field.use(2)
        depth = program(
            "in vec3 pos; in float kind; void main(){gl_Position=(kind==3.||kind==40.||kind>=200.)?vec4(0.,0.,2.,1.):vp*vec4(pos,1.);}",
            "void main(){}",
        )
        self.depth = depth

        def meshes(buf, idx):
            return (
                ctx.vertex_array(
                    self.model, [(buf, "3f 3f 3f f f", "pos", "nrm", "uv3", "kind", "seed")], idx
                ),
                ctx.vertex_array(depth, [(buf, "3f 24x f 4x", "pos", "kind")], idx),
            )

        m = Mesh()
        scene.world(m)
        self.land = meshes(*(ctx.buffer(a) for a in m.pack())) if m.count else None
        self.buf = ctx.buffer(reserve=24_000_000, dynamic=True)
        self.idx = ctx.buffer(reserve=6_000_000, dynamic=True)
        self.people, self.cast = meshes(self.buf, self.idx)

        def shadow(n):
            tex = ctx.depth_texture((n, n))
            tex.repeat_x = tex.repeat_y = False
            return ctx.framebuffer(depth_attachment=tex), tex

        self.static, self.sun = shadow(2048 * scale)
        self.dynamic, self.sh = shadow(1024 * scale)
        _set_uniform(self.post, mipOffset=float(scale - 1))
        self.current = None
        for p in (self.model, self.sky, self.post, self.snow):
            _set_uniform(
                p, letters=1, field=2, shade=3, actor=4, source=5, signs=6, art=7, texel=(1 / size[0], 1 / size[1])
            )

    def _select(self, shot):
        if shot is self.current:
            return
        self.current = shot
        o, scale = shot.shadow
        direction, self.dawn, self.storm = SUNS[shot.light]
        self.light = unit(V(*direction))
        self.solar = sunlight(o, scale, self.light)
        self.ctx.enable(gl.DEPTH_TEST)
        self.static.use()
        self.static.clear()
        _set_uniform(self.depth, vp=self.solar.T)
        if self.land:
            self.land[1].render()
        _set_uniform(self.model, solar=self.solar.T)

    def _exposure(self, t, weight):
        eye, basis, lens, vp, focus = project(self.current.spline(t))
        m = self.scene.geometry(t, eye, self.current)
        geom, flakes, soles = m.pack(), m.air.pack(), m.soles[:20]
        pads = np.zeros((40, 3), "f4")
        if soles:
            pads[: 2 * len(soles)] = np.reshape(soles, (-1, 3))
        _set_uniform(self.model, pads=pads, count=len(soles))
        if geom is not None:
            v, i = geom
            see = v[i[::3], 9] >= 110
            see &= v[i[::3], 9] < 112
            if see.any():                    # see-through triangles go last and are drawn separately
                tri = i.reshape(-1, 3)
                i = np.concatenate((tri[~see], tri[see])).ravel()
            solid = i.size - 3 * int(see.sum())
            geom = v, i
            for buf, data in [(self.buf, v), (self.idx, i)]:
                if data.nbytes > buf.size:
                    buf.orphan(data.nbytes)
                buf.write(data)
        loc = sunlight(eye - basis[:, 2] * focus, 12.0, self.light, self.sh.width)
        ctx = self.ctx

        args = dict(
            light=self.light,
            eye=eye,
            basis=basis.T,
            lens=lens,
            vp=vp.T,
            localSun=loc.T,
            sec=t + self.scene.audio_start,
            storm=self.storm,
            dawn=self.dawn,
            wide=ease(12, 82, focus),
            rimGain=self.current.rim,
            **m.uniforms,
        )
        _set_uniform(self.model, palette=_palette(m, self.scene.cast), trace=False)
        self.elements = solid if geom is not None else 0
        if getattr(self,'mask_only',False):
            _set_uniform(self.model, **args)
            return
        self.dynamic.use()
        self.dynamic.clear()
        ctx.enable(gl.DEPTH_TEST)
        _set_uniform(self.depth, vp=loc.T)
        if geom is not None:
            self.cast.render(vertices=solid)
        self.img.use()
        self.img.clear()
        self.signs.use(6)
        self.letters.use(1)
        self.field.use(2)
        self.sun.use(3)
        if self.art:
            self.art.use(7)
        self.sh.use(4)

        _set_uniform(self.model, **args)
        if self.land:
            self.land[0].render()
        if geom is not None:
            self.people.render(vertices=solid)
        _set_uniform(self.sky, **args)
        self.flat.render(vertices=3)
        if geom is not None and solid < i.size:
            ctx.enable(gl.BLEND)
            self.img.depth_mask = False
            ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE
            self.people.render(vertices=i.size - solid, first=solid)
            self.img.depth_mask = True
            ctx.disable(gl.BLEND)
        if flakes is not None and flakes.size:
            z = (eye - flakes[:, :3]) @ basis[:, 2]
            flakes[:, 4] *= np.clip((z - 0.32) / (flakes[:, 3] * 1.3 + 0.38), 0, 1)
            order = np.argsort(-z)
            fl = flakes[order[(z[order] > 0.09) & (flakes[order, 4] > 0.001)]]
            if len(fl):
                if fl.nbytes > self.drops.size:
                    self.drops.orphan(fl.nbytes)
                self.drops.write(fl)
                ctx.enable(gl.BLEND)
                self.img.depth_mask = False
                ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE
                _set_uniform(self.snow, **args)
                self.spray.render(mode=gl.TRIANGLE_STRIP, vertices=4, instances=len(fl))
                self.img.depth_mask = True
        ctx.disable(gl.DEPTH_TEST)
        self.final.use()
        self.ct.build_mipmaps()
        self.ct.use(5)
        blur = 0.49 + 0.46 * ease(12, 3, focus)
        _set_uniform(self.post, weight=weight, focus=focus, blur=blur, **args)
        ctx.enable(gl.BLEND)
        ctx.blend_func = gl.ONE, gl.ONE
        self.fx.render(vertices=3)
        ctx.disable(gl.BLEND)

    def draw(self, f, still=False):
        shot = self.scene.shot(f)
        frame = self._picture(f, shot, still)
        if self.scene.transitions:
            frame = apply(self.scene, f, frame, lambda other: self._picture(f, other, still))
        caption(frame, f / self.scene.fps + self.scene.audio_start, self.words, shot.caption, self.scene.caption_size)
        return frame

    def _picture(self, f, shot, still=False):
        self.final.use()
        self.final.clear()
        self._select(shot)
        quick = any(a <= f / self.scene.fps <= b for a, b in shot.fast)
        rush = any(a <= f / self.scene.fps <= b for a, b in shot.rush)
        samples = (
            (10 if rush else 5 if quick else 2) if self.w == 540 else (20 if rush else 11 if quick else 5)
        )
        if self.w == 2160:
            samples *= 2
        if still or self.w<=1080:
            samples = 1
        shutter = 0.253 if quick else 0.23
        for i in range(samples):
            t = (f + ((i + 0.5) / samples - 0.5) * shutter) / self.scene.fps
            self._exposure(t, 1.0 / samples)
        arr = np.frombuffer(self.final.read(components=3), dtype="u1").reshape(
            self.final.height, self.final.width, 3
        )
        return cv.resize(arr, (self.w, self.h), interpolation=cv.INTER_AREA)[::-1, :, ::-1].copy()

    def _mask(self):
        self.img.use()
        self.img.clear()
        self.ctx.enable(gl.DEPTH_TEST)
        _set_uniform(self.model, trace=True)
        if self.land:
            self.land[0].render()
        if self.elements:
            self.people.render(vertices=self.elements)
        arr = np.frombuffer(self.img.read(components=3), dtype="u1").reshape(
            self.img.height, self.img.width, 3
        )
        return cv.resize(arr, (self.w, self.h), interpolation=cv.INTER_NEAREST)[::-1]

    def _head_mask(self, spec):
        m = Mesh()
        m.eye = V(0, 0, 9)
        who, slot = _material(m, spec, None)
        _skull(m, V(0, 0, 0), np.eye(3), who, spec, slot)
        v, i = m.pack()
        self.buf.write(v)
        self.idx.write(i)
        vp = project(np.r_[m.eye, 0, 0, -1, 9, 16, 0])[3]
        _set_uniform(self.model, trace=True, eye=m.eye, vp=vp.T, palette=_palette(m, (spec,)))
        self.img.use()
        self.img.clear()
        self.ctx.enable(gl.DEPTH_TEST)
        self.people.render(vertices=i.size)
        return (
            np.frombuffer(self.img.read(components=1), dtype="u1").reshape(self.img.height, self.img.width)
            > 0
        )
