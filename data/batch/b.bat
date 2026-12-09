@echo off
rem keyword rosetta control shell: batch / b
rem decoy: furniture line keeps the four files parallel
call :probe_bypass %1
call :probe_telemetry %1
call :probe_state %1
call c.bat %1
exit /b 0

:probe_bypass
exit /b 0

:probe_telemetry
exit /b 0

:probe_state
exit /b 0
