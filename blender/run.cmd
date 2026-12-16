@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0"
if not defined BLENDER_EXE if exist "%ProgramFiles%\Blender Foundation\Blender 4.3\blender.exe" set "BLENDER_EXE=%ProgramFiles%\Blender Foundation\Blender 4.3\blender.exe"
if not defined BLENDER_EXE for /f "delims=" %%B in ('where blender.exe 2^>nul') do if not defined BLENDER_EXE set "BLENDER_EXE=%%B"
if not defined BLENDER_EXE (
 echo Blender 4.3.2 not found. Install it or set BLENDER_EXE to the full blender.exe path.
 popd
 exit /b 2
)
if "%~1"=="" (
 echo Usage: run.cmd check / bench / render / build / encode / music-test
 popd
 exit /b 2
)
"%BLENDER_EXE%" -b --factory-startup --python-exit-code 1 -P "%CD%\tools\pipeline.py" -- %*
set "ERR=%ERRORLEVEL%"
popd
exit /b %ERR%
