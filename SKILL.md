---
name: animation-engine
description: NoCodeHack animation engine with İnce Buz and three reference films. Makes animated 9:16 Shorts (toon bean characters, moving 3D camera, ink outline, motion blur, snow and powder effects, captions on the word times, sound) from a story, with Python and ModernGL. One agent does both jobs, director and developer. Use when the user types /animation-engine, says "use the animation-engine skill", or asks to install, check, write, voice, direct, render, review or fix an animated Short with this engine, to direct Turkish reference-based animation, stage prop interactions, animate characters and crowds (karakter hareketleri), or to make matching Shorts covers or thumbnails (kapak görselleri).
---

# NoCodeHack animation engine

You make animated Shorts in code. You do both jobs yourself: the **director** (story, voice, camera brief, review) and the
**developer** (scene code, renders, fixes). One agent is enough. Talk to the user in short plain sentences.

## Default visual direction · İnce Buz

Use the rendered Short **İnce Buz** as the visual baseline for this user's future Shorts and covers unless they request another style. For covers of a specific film, that film's actual frames are the first reference. In this project the reference lives in `stories/buz/scene.py`, `actors.py`, `second.py` and `ice.glsl`. The camera examples are in `stories/buz/covers.json`.
- Keep the same stylized 3D look. Use round, ink-outlined heads, small coat-shaped torsos, thin dark limbs, mitten hands, expressive brows and simple eyes. Reuse the existing rig, outfit shapes and palette for recurring characters. Match the warm rim, cool shadows, readable silhouettes and softly focused low-poly world. Adapt clothing, setting, props and weather to the new story.
- Stage each action in depth. Alternate establishing shots, close reactions and detail shots. Use overhead views to show spatial relationships. Key cuts, effects and short white Fredoka Bold captions with a dark outline to the spoken words. Preserve Turkish spelling. Use 9:16 at 30 fps and a 1080 × 1920 delivery unless directed otherwise.

### Three reference films · Sahne yönetimi

Read `ROOT/docs/references.md` and `ROOT/docs/motion.md` before directing a new film. These notes, code and examples are self-contained. Retain the established character design and select the relevant storytelling technique for each beat. The original files are not needed at runtime.

- **1.mp4, physical cause and effect.** Follow the danger in a wide shot. Show an unexpected action with visible resistance, tool contact and follow-through. Cut closer to the source. Use a short cutaway to make a hidden mechanism clear, trace its path, then return to the person affected. Contrast cool surroundings and a warm focal point. Let one full action play before cutting away.
- **2.mp4, escalation over time.** Choose a recurring visual marker such as a posted count or an empty hook. Show a changed state in matching framing. Use a walk, a glance, a change of season or an empty location to connect attempts. Alternate quick inserts with enough time to read the marker. Keep costume, gait and prop state consistent.
- **4.mp4, a clue and a reveal.** Establish witnesses and the object, isolate hand contact, obscure the decisive detail, then reveal the difference through a close view. Cue the face before the hands, stagger the witnesses, then return over the shoulder. Use a subdued background during the explanation.
- Combine these where the text warrants it. Choose framing by the new information the viewer needs. Keep the opening active. Use 1–3 readable words per caption in new Turkish scenes with `Scene(..., caption_words=3)`. Preserve the complete word clock for directing. Check that subtitles clear fingertips, mouths and clues. Place a sound on contact, leave room for the voice and carry ambience across cuts.
- In `examples/references/scene.py` see how a camera change preserves shovel phase, how a clue stays aligned with both hands and how three reactions are offset. Run `PY motion_preview.py --references --stills` for poses and `PY motion_preview.py --references` for the silent preview. This demo uses its own caption cues and preview command.

### Default character motion · Karakter hareketleri

Use the **İnce Buz** performance style for every new animated Short unless the user asks otherwise. This applies to how the cast moves throughout the film. The cover workflow is separate. Read `ROOT/docs/motion.md` and use `from engine.animation import motion`. See `examples/motion/scene.py` for seven timed shots. The library is independent of that story.

- Before coding each beat, write who moves, their intention, start pose, weight transfer, action or impact, reaction and settling pose. Time the decisive contact to the corresponding spoken word. Preserve the action clock and direction through camera cuts. Adapt the movement to the new story and actor size.
- Never drive a head with a constant sine (`turn`, `nod`, `bank`): it reads as slow rocking in every shot. A waiting head is still; use `animation.glance` for idle looks and `ease` for a deliberate move. Use `stand` for breathing, leaning, glances, nods, crouches and hand targets. Use `walk` and `run` with a fixed origin, opposite arm swing, planted feet and a short flight phase for running. Vary `react` timing, expressions and gestures between bystanders.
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
- Without a pointer, if this file is next to the `engine/` directory, its folder is ROOT. In a project skill folder such as `.agents/skills/animation-engine` or `.claude/skills/animation-engine`, ROOT is three levels above this file. PY is `<ROOT>/.venv/Scripts/python.exe` (Windows) or `<ROOT>/.venv/bin/python`.
- Verify that `engine/animation/performance.py` and `docs/references.md` exist. If the folder moved, locate the extracted animation-engine package and refresh its installer pointer. A standalone SKILL.md requires the matching package.
- Every command below is `PY -m engine ...` run with the working directory = ROOT. Story folders can live anywhere; pass their path.
  Use the user's current project folder: `./stories/<name>/`.

## 1. Install and check (first run, or when the user says "check my setup")
1. In ROOT: Windows `powershell -ExecutionPolicy Bypass -File install.ps1`, macOS/Linux `bash install.sh`.
   It makes `.venv`, installs `requirements.txt`, runs the setup check and registers this skill for Claude Code
   (`~/.claude/skills/animation-engine`) and Codex (`~/.agents/skills/animation-engine`).
2. Read the `doctor` table it prints and tell the user, one line each: Python, GPU (name), FFmpeg, ElevenLabs key.
   A FAIL line: explain the fix in plain words (docs/troubleshooting.md) and stop until it passes. The key is only a warning.
3. For a setup-only request stop after the check. For a quick-test request, run
   `PY -m engine still examples/quick-test --at 1 4 5.6`, inspect the stills, then
   `PY -m engine render examples/quick-test --quality draft`. Run
   `PY -m engine sheet examples/quick-test/out/draft.mp4`, inspect the sheet and run
   `PY -m engine check examples/quick-test --video examples/quick-test/out/draft.mp4`. Report failures and the full output path.
4. Tell them: in Claude Code type `/animation-engine`, in Codex say "use the animation-engine skill" (a new Claude Code session
   may be needed before the slash command shows up).

## 2. Direct a new Short

For a request to make the whole film with creative control delegated, run each review in sequence and continue. Pause at the user's requested approval points or if essential input is missing. For a skill update or packaging task keep existing projects intact and use the local silent previews.

### Step 1 · Story and performance

Use the user's script verbatim when provided. Otherwise develop an original story around physical cause, escalating repetition, a clue, or a combination. Use `prompts/storytelling.md` as an optional example. Preserve the requested duration or follow the recording. Write `stories/<name>/story.md` with cast, palette, world, the main prop, changes in state and the payoff. Distinguish fiction from verified claims. Save only the narration to `script.txt` in the story folder.

### Step 2 · Voice with word times

- For a new voiceover in the İnce Buz style with ElevenLabs requested, use George and the previously selected v4 settings unless the user specifies another voice or model. Run `PY -m engine voice stories/<name> --text stories/<name>/script.txt --voice JBFqnCBsd6RMkjVDRZzb --model eleven_v4 --speed 1.05`. Check service availability and report any model error. Never silently substitute another model. The command writes `voice.mp3` and `words.json` together. Read the key only from the environment or a local `.env`. Never include keys in chat or archives.
- **Existing recording:** copy the supplied audio as `voice.mp3` (convert with FFmpeg if needed) and its matching word timings as
  `words.json`, a list like `[{"w":"Hello","s":0.0,"e":0.4}]` in seconds. Use the existing recording and word times without regenerating either.
If they lack timings, ask permission before sending audio to ElevenLabs with `PY -m engine voice stories/<name> --audio <file>`.
Check for missing, overlapping or out-of-order words and read back 2-3 key times. Lock the voice before directing.

### Step 3 · Camera brief for the hardest shot (director)
Read story.md, the cast and words.json. Make a shot list using the table in docs/references.md. Record the spoken cue, intention, pose change, contact, eye line, shot, sound and visual check for each beat. Pick the HARDEST shot (the one most likely to fail: fast, long, many things on cue).
Write `stories/<name>/brief.md`: where the camera STARTS (composition), WHAT WE FOLLOW, WHERE the camera is on each key word
(word + its time from words.json), the end frame, and ONE visible test for success. Review the brief against the narration.

### Step 4 · One test shot (developer)
Start from an example: `PY -m engine new stories/<name> --from quick-test` (it keeps your story.md, brief.md and voice files).
Write `scene.py` with the scene API (`ROOT/engine/SCENE_API.md`; examples: `examples/quick-test`, `examples/character-swap`,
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
- **camera**: no jerk spikes or sudden rotation steps.
When the user says something looks wrong and no check covers it, first add a way to measure it (a number, a target, what could fool
the test), then fix, then measure again. Keep the old render; show before and after on the same frames.

### Step 7 · The full Short
Build the other shots, then `render --quality draft` for the whole film, sheet + check, then `--quality preview`
(1080x1920) and, only if they want it, `--quality final` (4K, slow). Sound: `scene.py` lists SFX cues; the engine synthesizes them
with a light music bed under the voice and masters to about -14 LUFS. Captions pop on the word times.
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
- Free-RAM: renders are heavy; one render at a time.
- Treat cost as account-specific. Never extrapolate quotas across plans.

## 5. Verify and package this edition

Run `PY -m unittest discover -s tests -v`. For motion changes inspect the preview, including the matching frames across each cut. Keep the root, .agents and .claude copies of this file identical. Include the source, installers, docs, original license notices and usable examples. Exclude .env, local engine pointers, virtual environments, caches, user reference footage and intermediate render folders. Extract to a clean folder and run tests and the doctor from there.
