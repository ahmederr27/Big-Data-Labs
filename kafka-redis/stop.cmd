@echo off
setlocal
pushd "%~dp0" || exit /b 1
echo Arretez les trois processus Python avec Ctrl+C dans leurs consoles.
docker compose down
set "TP_IOT_EXIT=%ERRORLEVEL%"
popd
exit /b %TP_IOT_EXIT%
