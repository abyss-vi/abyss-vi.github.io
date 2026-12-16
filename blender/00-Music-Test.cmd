@echo off
call "%~dp0run.cmd" music-test
if errorlevel 1 echo Check music input. See README.md.
pause
