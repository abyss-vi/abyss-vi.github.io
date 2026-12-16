@echo off
call "%~dp0run.cmd" encode
if errorlevel 1 echo Check frames and music input. See README.md.
pause
