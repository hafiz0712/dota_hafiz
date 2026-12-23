DOTA 2 PERSONAL DASHBOARD — NO PYTHON INSTALL REQUIRED

This project can be built into a portable Windows .EXE using GitHub Actions.
The build runner packages the Python runtime inside the executable. Python does
NOT need to be installed on the PC where you run the finished EXE.

BUILD WITHOUT INSTALLING PYTHON ON YOUR PC
1. Sign in to GitHub or create a free account.
2. Create a new repository, e.g. Dota2PersonalDashboard.
3. Upload the contents of this project folder to the repository root.
   IMPORTANT: include the hidden .github/workflows/build-windows.yml file.
4. Open the repository's Actions tab.
5. Select "Build Windows Portable EXE".
6. Click "Run workflow" and wait for the build to finish.
7. Open the completed workflow run, find Artifacts, and download
   "Dota2PersonalDashboard-Windows".
8. Extract the downloaded ZIP. Run Dota2PersonalDashboard.exe.

The GitHub-hosted Windows runner installs Python only in its temporary build
environment. It is not installed on your own PC.

LIVE DOTA 2 DATA
The dashboard listens on 127.0.0.1:3001.
WiseDraft uses port 3000, so both can run together.

Copy gamestate_integration_dota_dashboard.cfg to:
...\Steam\steamapps\common\dota 2 beta\game\dota\cfg\gamestate_integration\

Do not remove or overwrite WiseDraft's GSI configuration.
Keep the Dota 2 launch option:
-gamestateintegration

Then start the EXE, start Dota 2, and enter a match.

DATA NOTES
- OpenDota provides community-sourced public player statistics. Some values can
  be missing or delayed.
- OpenDota computed_mmr is an estimate, not Valve's official live MMR.
- Live match data depends on Dota 2 sending GSI updates to the local listener.
- The app uses the Steam account supplied for this dashboard:
  Steam64: 76561198128954650
  OpenDota/Steam32 account ID: 168688922

WINDOWS SECURITY
The portable executable is not code-signed. Windows SmartScreen or antivirus
may show a warning for an unsigned self-built app. Only run the EXE produced
from your own repository and review the source before building.

TROUBLESHOOTING
- If port 3001 is in use, close the other app using it.
- If the EXE is blocked, check Windows Security's Protection History.
- If live data is empty, confirm the GSI CFG is in the correct folder and
  restart Dota 2.
