# Dummy Fight: rules for any AI working on this project

Two people work on this game, each with their own Claude. Follow these rules exactly.
If a rule blocks you, say so and ask. Do not quietly do it another way.

## 1. Before writing any code
- Ask for the latest version of every file you are going to change. Never rebuild a file from memory or from a description.
- Edit the existing code. Do not rewrite, reformat, rename or "clean up" anything you were not asked to change.
- State which files and sections you will change. One task at a time.
- If the request conflicts with the code or these rules, ask first.

## 2. Current state
- `index.html`: the whole game. `effects.js`: generated models. `make_effects.py`: Blender 5.3 script that generates them. The mp3 files sit beside them.
- Libraries: three.js 0.188.0 and cannon-es 0.20.0, loaded from cdn.jsdelivr.net through an import map.
- Single player: the user against a "Dummy" that does not move or attack.

## 3. Code standard
- Plain JavaScript ES modules. No TypeScript, frameworks or build step.
- 2-space indent, semicolons, single quotes, `const` by default.
- `camelCase` for variables and functions, `PascalCase` for classes, `UPPER_CASE` for fixed constants.
- All damage, cooldowns, durations, sizes and colours go in `CONFIG`. No magic numbers for game balance.
- Keep the `// ====` section headers. Put new code in the section it belongs to.
- Comments explain why, briefly, in English.
- Do not add or upgrade a library without both owners agreeing.
- Do not edit `effects.js` by hand. Change `make_effects.py` and regenerate.
- Deliver complete files or exact replacements. No placeholders such as "rest of code here".

## 4. Gameplay that must not change unless asked
The values in `CONFIG` and the current controls (WASD, mouse, Space, left click, 1 to 4, K, L) are the source of truth.

## 5. Planned multiplayer structure (not built yet)
Only ONE person's AI builds this foundation. The other starts after it is merged.

    package.json
    server/server.js      Node.js 24 or newer, `ws` 8: serves public/ and runs the match
    shared/config.js      CONFIG, used by server and browser
    shared/protocol.js    every message type, in one place
    public/index.html     markup and styles
    public/src/           main.js, characters.js, actions.js, projectiles.js, effects.js, net.js, ui.js
    public/assets/        sounds and generated models

- The server owns health, damage, cooldowns, hits, projectiles, random results (ball colour), death and respawn.
- The browser sends only inputs and aim. It never tells the server that it hit someone or how much health it has.
- The browser handles camera, animation, sound, effects and ragdoll visuals.
- Messages are JSON: `{ type, ...data }`. Define each one in `shared/protocol.js` before using it.
- First version: exactly 2 players, Dummy kept as a shared target.

## 6. Git
- `main` must always run. Never commit directly to it.
- One branch per task: `name/short-task`. Small commits that say what changed.
- Pull the latest `main` before starting. The other owner checks the change before it is merged.
- Never commit passwords, tokens or personal addresses.

## 7. Definition of done
- Tested in two browser windows: both see the same health, cooldowns, hits and respawns.
- No errors in the browser console or the server terminal.
- Single-player features still work.
- Finish with: files changed, what was tested, what was NOT tested.
