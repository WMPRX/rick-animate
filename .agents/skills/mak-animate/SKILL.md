---
name: mak-animate
description: NoCodeHack animation engine in the toon style of five measured reference films, Doğru Açı and İnce Buz. Makes animated 9:16 Shorts (toon bean characters, moving 3D camera, ink outline, motion blur, snow and powder effects, captions on the word times, sound) from a story, with Python and ModernGL. One agent does both jobs, director and developer. Use when the user types /mak-animate, says "use the mak-animate skill", or asks to install, check, write, voice, direct, render, review or fix an animated Short with this engine, to direct Turkish reference-based animation, stage prop interactions, animate characters and crowds (karakter hareketleri), or to make matching Shorts covers or thumbnails (kapak görselleri).
---

# mak-animate · NoCodeHack animation engine

You make animated Shorts in code. You do both jobs yourself: the **director** (story, voice, camera brief, review) and the
**developer** (scene code, renders, fixes). One agent is enough. Talk to the user in short plain sentences.

## Default visual direction · Toon Short

New Shorts use the toon look measured from five reference films and proven in **Doğru Açı** (`stories/kolera`). Read `ROOT/docs/style.md` first, then the matching film in `ROOT/docs/references.md`, then `ROOT/examples/toon/scene.py`, which shows every device in eleven seconds. The original videos are not needed. Use **İnce Buz** (`stories/buz`) instead when the user asks for it or continues that story. Its cast, winter world and motion library remain available.

- **Build with `engine.toon`.** `who` and `act` / `stride` for people, `room`, `curtain` and props for sets, `Atlas`, `card` and `counter` for lettering, `look` for each shot's colour, `xray` for hidden causes. Add story-specific surfaces through `shader(extra)`.
- **Look.** Cream round heads about a third of the figure, thick dark ink line, hard purple shadow, dot eyes, loud brows, bean torso, thin dark limbs. One silhouette accessory per person. One dominant colour per place, darker for the explanation. Soft-focus backgrounds with inked edges.
- **Pace.** Something new about every two seconds. Nearly every shot drifts, mostly slowly closer. Hold 4–6 s when a strange action must be read.
- **Changes.** Hard cut by default. `dive` / `emerge` through cloth of one colour to change place, `dissolve` for time, one or two `burst` or `stencil` frames for a single decisive word. Never chain flashes.
- **Story.** Strange action in the first three seconds, ridicule, a repeated marker or counter in matching framing, escalation, a "you see" explanation with a physical cutaway at 60–75 %, then the opening object with a new meaning.
- **Captions.** 1–3 words, white with a dark outline, baseline at 71 % of the height. `Scene(caption_words=2, caption_size=.8)` matches the references. Set `Shot(caption=.80)` when a face or clue sits under the text. Preserve Turkish spelling and check ş, ğ, ı and İ at full size.
- Deliver 9:16, 30 fps, 1080 × 1920, about −14 LUFS.

### Which reference for which story

- **1, physical cause.** Danger and people in one frame, a full visible action, a cutaway that follows the hidden flow, then the person affected.
- **2, escalation over time.** One marker changes in matching framing. Costume, gait and prop state stay consistent between attempts.
- **3, comic misunderstanding.** The viewer knows the innocent truth, serious people misread it. Show the document full frame once, return to the same tree with more soldiers.
- **4, clue and reveal.** Witnesses and object, hidden contact, dark explanation, one difference on the hands.
- **5, a claim that sounds wrong.** Failed measures, a jumping counter, then the same shots again with the behaviour reversed.
- Combine these where the text warrants it. Design a new place, prop and cast each time. Do not copy characters, text or shots from the films.

### Default character motion · Karakter hareketleri

Use these movement rules for every new animated Short unless the user asks otherwise. This applies to how the cast moves throughout the film. The cover workflow is separate. Read `ROOT/docs/motion.md` and use `from engine.animation import motion`. See `examples/motion/scene.py` for seven timed shots. The library is independent of that story and works beside `engine.toon`, whose `act` and `stride` cover standing, gestures and walking.

- **Heads hold still.** Never drive `turn`, `nod`, `bank`, `yaw` or `lean` with an endless slow `sin(t)`. It reads as a head that keeps wobbling. A head moves for a reason, takes about 0.2 s and then rests. Use `glance(t, amount, hold, seed)` from `engine.animation` for people who wait, with another seed for each. The rigs breathe with the chest only.
- Before coding each beat, write who moves, their intention, start pose, weight transfer, action or impact, reaction and settling pose. Time the decisive contact to the corresponding spoken word. Preserve the action clock and direction through camera cuts. Adapt the movement to the new story and actor size.
- Use `stand` for breathing, leaning, glances, nods, crouches and hand targets. Use `walk` and `run` with a fixed origin, opposite arm swing, planted feet and a short flight phase for running. Vary `react` timing, expressions and gestures between bystanders.
- Use `prone` or `crawl` for lowering the torso, spreading the arms, advancing with alternating limbs and reaching. Use `swim` for a fall into water and bobbing. Couple `pull` and `rope` through a shared hand target. Use `roll_sideways` to rotate about the spine while travelling perpendicular to it. Select only actions motivated by the scene. For other actions, animate the same rig with matching contact, inertia and follow-through.
- Use `from engine.animation import performance` for tool and clue work. `shovel` controls a rigid shaft and planted stance. `present` raises a prop and returns its transform for drawing it. `reveal` includes a glance, blink, recoil, offset hands and settling. Set delay and side for each witness. Use the same rules of contact, weight and gaze for new actions.
- Keep the body, hands, feet, gaze and props in world space. Animate the actors themselves, including subtle reactions while waiting. Camera movement alone cannot convey an actor's movement. Inspect a moving preview plus entry, contact and exit frames. Check planted-foot drift below 2 px and continuous hand contact during a grip. Review breathing, blinks, eye lines, slips, abrupt pose changes and collisions before delivery.
- For a movement-only request, skip narration and cover generation. Work on the requested choreography and preview. Run `PY motion_preview.py` for the bundled silent demonstration.

### Shorts covers · Kapak görselleri

For a cover request, go directly to the existing scene. Leave the video and voice files unchanged. Do not regenerate the voice or send the frames to an outside service.
1. Pick distinct beats from the film, including a clear tool silhouette, a repeated visual marker or a reaction to a clue where relevant. Avoid spoiling a mystery. Use the chosen moments and use the same mesh, shader, proportions, lighting, costumes and environment. Reframe the camera in 3D as needed. Avoid changing to an illustrated poster style. If only a finished video exists, choose clean frames from that video.
2. When a selection is requested with no count, offer five numbered choices. Vary the action, face, danger, overhead view and a clean text-free option. Keep numbers on the comparison sheet only. Respect any specified count and requested text.
3. In the story folder create `covers.json`, an array of objects. Each needs `"at"` in local scene seconds. Optional `"camera"` is [eye, aim, vertical field of view, bank in degrees]. For a headline use `"title"` with one or two short lines, `"top"` as a fraction of height and `"size"` as a fraction of width. Omit the title for a clean render. Example for İnce Buz:

```json
[
  {"at": 39.6, "title": ["Neden", "sürünüyor?"], "top": 0.115, "camera": [[-0.28, 0.81, -3.59], [0, 0.68, -5.93], 56, -4]},
  {"at": 54.5}
]
```

4. Run `PY -m engine.covers stories/<name> --draft` and inspect `out/cover-tests/Secim.jpg`. Check title spelling, faces, actions and framing at phone size. Correct the camera or text if needed. Run `PY -m engine.covers stories/<name>` and inspect `out/covers/Secim.jpg`. Deliver the numbered sheet and individual 1080 × 1920 PNGs. Keep prior alternatives intact.

## 0. Find the engine (every session)
- Read `engine-root.txt` next to this SKILL.md. Line 1 = engine root, line 2 = the Python to use. Call them ROOT and PY.
- Without a pointer, if this file is next to the `engine/` directory, its folder is ROOT. In a project skill folder such as `.agents/skills/mak-animate` or `.claude/skills/mak-animate`, ROOT is three levels above this file. PY is `<ROOT>/.venv/Scripts/python.exe` (Windows) or `<ROOT>/.venv/bin/python`.
- Verify that `engine/toon/__init__.py`, `engine/animation/performance.py` and `docs/style.md` exist. If the folder moved, locate the extracted mak-animate package and refresh its installer pointer. A standalone SKILL.md requires the matching package.
- Every command below is `PY -m engine ...` run with the working directory = ROOT. Story folders can live anywhere; pass their path.
  Use the user's current project folder: `./stories/<name>/`.

## 1. Install and check (first run, or when the user says "check my setup")
1. In ROOT: Windows `powershell -ExecutionPolicy Bypass -File install.ps1`, macOS/Linux `bash install.sh`.
   It makes `.venv`, installs `requirements.txt`, runs the setup check and registers this skill for Claude Code
   (`~/.claude/skills/mak-animate`) and Codex (`~/.agents/skills/mak-animate`).
2. Read the `doctor` table it prints and tell the user, one line each: Python, GPU (name), FFmpeg, ElevenLabs key.
   A FAIL line: explain the fix in plain words (docs/troubleshooting.md) and stop until it passes. The key is only a warning.
3. For a setup-only request stop after the check. For a quick-test request, run
   `PY -m engine still examples/quick-test --at 1 4 5.6`, inspect the stills, then
   `PY -m engine render examples/quick-test --quality draft`. Run
   `PY -m engine sheet examples/quick-test/out/draft.mp4`, inspect the sheet and run
   `PY -m engine check examples/quick-test --video examples/quick-test/out/draft.mp4`. Report failures and the full output path.
4. Tell them: in Claude Code type `/mak-animate`, in Codex say "use the mak-animate skill" (a new Claude Code session
   may be needed before the slash command shows up).

## 2. Direct a new Short

For a request to make the whole film with creative control delegated, run each review in sequence and continue. Pause at the user's requested approval points or if essential input is missing. For a skill update or packaging task keep existing projects intact and use the local silent previews.

### Step 1 · Story and performance

Use the user's script verbatim when provided. Otherwise develop an original story around physical cause, escalating repetition, a clue, or a combination. Use `prompts/storytelling.md` as an optional example. Preserve the requested duration or follow the recording. Write `stories/<name>/story.md` with cast, palette, world, the main prop, changes in state and the payoff. Distinguish fiction from verified claims. Save only the narration to `script.txt` in the story folder.

### Step 2 · Voice with word times

- For a new voiceover with ElevenLabs requested, use George and the previously selected v4 settings unless the user specifies another voice or model. Run `PY -m engine voice stories/<name> --text stories/<name>/script.txt --voice JBFqnCBsd6RMkjVDRZzb --model eleven_v4 --speed 1.05`. Check service availability and report any model error. Never silently substitute another model. The command writes `voice.mp3` and `words.json` together. Read the key only from the environment or a local `.env`. Never include keys in chat or archives.
- **Existing recording:** copy the supplied audio as `voice.mp3` (convert with FFmpeg if needed) and its matching word timings as
  `words.json`, a list like `[{"w":"Hello","s":0.0,"e":0.4}]` in seconds. Use the existing recording and word times without regenerating either.
If they lack timings, ask permission before sending audio to ElevenLabs with `PY -m engine voice stories/<name> --audio <file>`.
Check for missing, overlapping or out-of-order words and read back 2-3 key times. Lock the voice before directing.

### Step 3 · Camera brief for the hardest shot (director)
Read story.md, the cast and words.json. Make a shot list using the table in docs/references.md. Record the spoken cue, intention, pose change, contact, eye line, shot, sound and visual check for each beat. Pick the HARDEST shot (the one most likely to fail: fast, long, many things on cue).
Write `stories/<name>/brief.md`: where the camera STARTS (composition), WHAT WE FOLLOW, WHERE the camera is on each key word
(word + its time from words.json), the end frame, and ONE visible test for success. Review the brief against the narration.

### Step 4 · One test shot (developer)
Start from an example: `PY -m engine new stories/<name> --from toon` (it keeps your story.md, brief.md and voice files).
Write `scene.py` with the scene API (`ROOT/engine/SCENE_API.md`; examples: `examples/toon`, `examples/quick-test`, `examples/character-swap`,
`examples/avalanche`). Build ONLY the hardest shot from the brief, keyed to the word times.
`PY -m engine still stories/<name> --at <times>` to check framing fast, then
`PY -m engine render stories/<name> --shot <shot> --quality draft`. Inspect entry, contact and release frames before building the rest.

### Step 5 · Review: one frame per second
`PY -m engine sheet stories/<name>/out/draft.mp4` makes a contact sheet, one frame per second, labelled.
Look at it next to the words. Answer one question: **where does the picture stop keeping up with the story?**
Give the time, what should change, what must stay fixed (the voice timing always), and the frames to compare.

### Step 6 · Measure the mistake, then fix it
A fix is only done when a number says so. `PY -m engine check stories/<name>` measures:
- **head**: head WIDTH against head HEIGHT (not two widths: two widths can both grow and the test still passes),
- **rim**: the rim edge at least 20 % brighter than the cheek next to it,
- **feet**: a planted foot stays on its spot (slip under 2 px), even while the camera moves,
- **camera**: no jerk spikes or sudden rotation steps,
- **sway**: no standing head drifts back and forth without rest. Mark a shot that really swims, shovels or pulls with `Shot(rocking=True)`.
  Do not use that flag to silence a head that sways for no reason.
When the user says something looks wrong and no check covers it, first add a way to measure it (a number, a target, what could fool
the test), then fix, then measure again. Keep the old render; show before and after on the same frames.

### Step 7 · The full Short
Build the other shots, then render the whole film with several processes: `PY -m engine film stories/<name> --width 540 --name draft`,
sheet + check, then `PY -m engine film stories/<name>` for 1080x1920. `--span 12 20` renders only those seconds, silently, for a quick look.
Run long renders in the background. `render --quality final` (4K, slow) only if they want it.
Sound: write a cue sheet `sound.py` with `engine.audio.studio` (section, foley, laugh, mixdown), as in `examples/toon/sound.py` and
`stories/kolera/sound.py`. Without one the engine synthesizes the `cues` in `scene.py` over a light music bed. Both master to about -14 LUFS.
Compare the finished pace with docs/style.md: `PY -m engine rhythm <film.mp4>`. Captions pop on the word times.
Deliver the full path of the mp4, its contact sheet and the check result.

## 3. Their own characters
"Give the skill your own references and it runs the same checks for you."
- They give pictures or a description. Turn them into a character spec (examples/character-swap/scene.py shows Dew, Pip and Ren):
  body shape, skin, clothes, hair or hat, colours, head width:height ratio, face.
- Keep the SAME rig, camera and lighting. Render the swap shot. **First check: the feet are still planted on the same spot**
  (`check` feet), then head ratio and rim. Show the side-by-side still from character-swap next to their reference.

## 4. Rules
- Never change the voice timing to fit the picture. Never post or upload anything.
- Never print or commit API keys. `.env` stays local.
- Start small: draft before preview before final, one shot before the film.
- Free-RAM: renders are heavy; one film at a time. `film` already uses up to four processes.
- When the user supplies new reference videos, run `PY -m engine rhythm` on each, look at the half-second sheets and frame-by-frame at the
  transitions, and add findings to docs/references.md and docs/style.md. Keep their footage out of the repository.
- Before a large change to this skill, save a backup branch or git bundle first.
- Treat cost as account-specific. Never extrapolate quotas across plans.

## 5. Verify and package this edition

Run `PY -m unittest discover -s tests -v`. For motion changes inspect the preview, including the matching frames across each cut. Keep the root, .agents and .claude copies of this file identical. Include the source, installers, docs, original license notices and usable examples. Exclude .env, local engine pointers, virtual environments, caches, user reference footage and intermediate render folders. Extract to a clean folder and run tests and the doctor from there.
