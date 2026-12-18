# Installing senior-fde in Antigravity

1. Clone the repo and run `bash setup.sh` so `./skills/` is mirrored into `.agents/skills/`.
2. Point Antigravity at this directory as a local plugin, or copy `plugin.json` into your Antigravity plugins folder.
3. Keep `AGENTS.md` at the repository root. Antigravity reads it for the deterministic pipeline rules.
4. Start a session and prompt: `Run the senior-fde workflow for: <customer discovery notes>`.

The skills bundle is the same `./skills/` directory that every other harness uses, so no fork is needed.
