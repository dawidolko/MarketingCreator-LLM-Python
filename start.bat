@echo off
rem ===========================================================================
rem Starts Marketing Creator in Docker: Ollama, the models and the web app.
rem ===========================================================================
cd /d "%~dp0"
docker compose -f .tools\docker\docker-compose.yml up --build -d
if errorlevel 1 exit /b 1
echo Waiting for http://localhost:7870 ...
:wait
curl -sf http://localhost:7870/ >nul 2>&1 || (timeout /t 3 >nul & goto wait)
echo Marketing Creator is ready: http://localhost:7870
echo CLI in the container: docker compose -f .tools\docker\docker-compose.yml exec app marketer --help
