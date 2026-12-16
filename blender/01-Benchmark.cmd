@echo off
call "%~dp0run.cmd" bench
if errorlevel 1 echo Benchmark failed. See the messages above.
pause
