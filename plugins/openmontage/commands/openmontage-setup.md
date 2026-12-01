---
description: Install the full OpenMontage pipeline (git clone plus Python and Node dependencies) into ~/OpenMontage. Run once before the other OpenMontage commands.
argument-hint: [optional target folder, default ~/OpenMontage]
---

Set up the full OpenMontage repository on this machine so the pipeline tools and skills work.

Target folder: `$ARGUMENTS` if given, otherwise `~/OpenMontage`. Use absolute paths for every command you run. Repository: https://github.com/portalindo/OpenMontage.git

Steps:

1. Check prerequisites: `git --version`, Python 3.11 or newer (`python3 --version`, or `py -3 --version` on Windows), and Node 22 or newer (`node --version`). If something is missing, stop and tell the user what to install. Do not install system software yourself.
2. Clone or update the repository:
   - If the target folder does not exist, run `git clone https://github.com/portalindo/OpenMontage.git <target>`.
   - If it exists and is a git repository, run `git -C <target> pull --ff-only`. If that fails, stop and report it. Do not reset or discard local changes.
   - If it exists and is not a git repository, stop and ask the user what to do.
3. Create a virtual environment inside the target: `python -m venv <target>/.venv` (use `py -3` on Windows if `python` is not 3.11+).
4. Install Python dependencies with the venv's interpreter. Use `<target>/.venv/Scripts/python.exe` on Windows and `<target>/.venv/bin/python` on macOS and Linux:
   - `python -m pip install 'pip>=26.2.2'`
   - `python -m pip install -r <target>/requirements.txt`
5. Install the Remotion composer: `cd <target>/remotion-composer && npm install`. On Windows, if this fails with `ERR_INVALID_ARG_TYPE`, run `npx --yes npm install` instead.
6. Optional: `python -m pip install piper-tts` for free offline text-to-speech. If it fails, note that and continue.
7. If `<target>/.env` does not exist, copy `<target>/.env.example` to `<target>/.env`. Never write API keys yourself. Tell the user which keys to add to `.env` for the providers they plan to use.
8. Verify: run `python -m pip check` inside the venv, and confirm that `<target>/remotion-composer/node_modules` exists.
9. Report the install path and the next steps. From now on, run every OpenMontage task from `<target>`: use its tools and skill paths there, and start Claude Code with `<target>` as the working folder for the best results.
