DOTA 2 PERSONAL DASHBOARD - WINDOWS FLOATING MVP

Steam profile:
https://steamcommunity.com/profiles/76561198128954650/
Steam64: 76561198128954650
Steam32 / OpenDota account_id: 168688922

WHAT THIS FIRST BUILD DOES
- Floating always-on-top desktop window.
- OpenDota profile, medal/rank tier, estimated MMR (if OpenDota has one).
- Win/loss and win rate.
- Recent match history with hero, K/D/A and duration.
- Most-played heroes.
- Live game panel via Dota 2 Game State Integration (GSI).

IMPORTANT MMR NOTE
OpenDota's computed_mmr is an estimate, not Valve's official current MMR.
If OpenDota does not return an estimate, the field shows —.
Rank tier may also be missing if the profile/history is private or not indexed.

INSTALL
1. Extract this folder somewhere permanent, e.g. Documents\DotaDashboard.
2. Install Python 3.11+ from https://www.python.org/downloads/ (enable "Add Python to PATH").
3. Double-click INSTALL.bat.
4. The dashboard uses the Windows built-in Tkinter and Python standard library; no pip packages are needed.

ENABLE LIVE DATA
The dashboard listens on 127.0.0.1:3001.
WiseDraft already uses port 3000, so this dashboard intentionally uses a DIFFERENT port.
Copy gamestate_integration_dota_dashboard.cfg into:
...\Steam\steamapps\common\dota 2 beta\game\dota\cfg\gamestate_integration\

Do NOT overwrite or delete WiseDraft's existing GSI config.
Keep the existing Steam launch option:
-gamestateintegration

Then:
1. Start the dashboard.
2. Start Dota 2.
3. Enter a match. Live fields should populate when Dota sends GSI updates.

TROUBLESHOOTING
- If the dashboard says port 3001 cannot open, another app is using it.
- If profile is blank, check that Dota match data is public and try later; OpenDota is a community API and may not have parsed/indexed everything.
- If live data stays blank, confirm the CFG filename begins with gamestate_integration_ and is in the folder above, then restart Dota 2.
- GSI sends local game-state information only. This app does not read passwords, Steam Guard, or private Steam credentials.

LIMITATIONS OF MVP
- This is source-code MVP, not a signed .EXE installer.
- Live draft data depends on the fields Dota actually sends to GSI.
- OpenDota data is public/community-sourced and can be delayed or incomplete.
