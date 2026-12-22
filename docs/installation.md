# Installation

## The one-line way (recommended)
Open Claude Code or Codex in a new, empty folder and paste:

```
Install the mak-animate skill from github.com/WMPRX/rick-animate and check my setup.
```

The agent clones this repo into `./rick-animate`, runs the installer and reads you the setup check.

## By hand
```
git clone https://github.com/WMPRX/rick-animate
cd rick-animate
powershell -ExecutionPolicy Bypass -File install.ps1     # Windows
bash install.sh                                          # macOS / Linux
```

The installer:
1. finds Python 3.10+ and makes a private environment in `.venv` (nothing is installed system-wide);
2. installs `requirements.txt` (ModernGL, NumPy, SciPy, OpenCV, Pillow, and an FFmpeg binary through `imageio-ffmpeg`);
3. copies `.env.example` to `.env` (your ElevenLabs key goes there, it is never committed);
4. registers the skill for Claude Code (`~/.claude/skills/mak-animate`) and Codex (`~/.agents/skills/mak-animate`),
   with a small `engine-root.txt` that tells the skill where the engine and its Python are;
5. runs `python -m engine doctor`.

Then: Claude Code `/mak-animate` (open a new session if the command is not listed yet), Codex "use the mak-animate skill".

## Check it works
```
.venv/Scripts/python -m engine render examples/quick-test --quality draft     # Windows
.venv/bin/python -m engine render examples/quick-test --quality draft         # macOS / Linux
```
You get `examples/quick-test/out/draft.mp4`.

## Update
`git pull` in the `rick-animate` folder, then run the installer again.

## Project-local registration

Set the environment variable `ANIMATION_SKILL_HOME` to an absolute project directory before installation to place both skill folders there. Start a new agent session in that project. Leave it unset for normal user-wide registration.
