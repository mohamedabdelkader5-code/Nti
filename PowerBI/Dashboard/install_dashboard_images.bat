@echo off
setlocal
set "SRC=C:\Users\MSiv\.gemini\antigravity\brain\3aeac2b5-1be7-453e-b45c-39b152129d8e"
set "REG=%~dp0FIFA_World_Cup_Dashboard.Report\StaticResources\RegisteredResources"
set "ASSETS=%~dp0..\Assets"

if not exist "%REG%" mkdir "%REG%"
if not exist "%ASSETS%" mkdir "%ASSETS%"

for %%F in ("%SRC%\hero_overview_stadium_*.jpg") do (
    copy /Y "%%~fF" "%REG%\hero_overview_stadium.jpg" >nul
    copy /Y "%%~fF" "%ASSETS%\hero_overview_stadium.jpg" >nul
)
for %%F in ("%SRC%\accent_gold_trophy_*.jpg") do (
    copy /Y "%%~fF" "%REG%\accent_gold_trophy.jpg" >nul
    copy /Y "%%~fF" "%ASSETS%\accent_gold_trophy.jpg" >nul
)
for %%F in ("%SRC%\hero_team_stadium_*.jpg") do (
    copy /Y "%%~fF" "%REG%\hero_team_stadium.jpg" >nul
    copy /Y "%%~fF" "%ASSETS%\hero_team_stadium.jpg" >nul
)
for %%F in ("%SRC%\hero_player_action_*.jpg") do (
    copy /Y "%%~fF" "%REG%\hero_player_action.jpg" >nul
    copy /Y "%%~fF" "%ASSETS%\hero_player_action.jpg" >nul
)
for %%F in ("%SRC%\hero_match_atmosphere_*.jpg") do (
    copy /Y "%%~fF" "%REG%\hero_match_atmosphere.jpg" >nul
    copy /Y "%%~fF" "%ASSETS%\hero_match_atmosphere.jpg" >nul
)
for %%F in ("%SRC%\hero_modern_arena_*.jpg") do (
    copy /Y "%%~fF" "%REG%\hero_modern_arena.jpg" >nul
    copy /Y "%%~fF" "%ASSETS%\hero_modern_arena.jpg" >nul
)

echo.
echo === Verifying RegisteredResources image assets ===
dir /b "%REG%\*.jpg"
echo.
echo Done! You can now open FIFA_World_Cup_Dashboard.pbip in Power BI Desktop.
endlocal
