@echo off
rem keyword rosetta control shell: batch / main
rem Graph Decoy: this comment cluster contains a fake function call.
rem call :phantom_decoy_call
rem Author: keyword-rosetta generator
rem decoy: this probe never uses call :phantom_decoy_call or a goto loop
call :dispatch %1
call a.bat %1
exit /b 0

rem Entry: dispatches the probes held in this file.
:dispatch
call :probe_branch %1
call :probe_io %1
call :probe_risk %1
exit /b 0

:probe_branch
exit /b 0

:probe_io
echo call :phantom_decoy_call
exit /b 0

:probe_risk
set HACK_LEVEL=%1
exit /b 0
