@echo off
call "%~dp0run.cmd" render
if errorlevel 1 echo Render stopped. Check the messages above before resuming.
pause
