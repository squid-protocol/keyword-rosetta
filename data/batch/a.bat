@echo off
rem keyword rosetta control shell: batch / a
rem decoy: furniture line keeps the four files parallel
call :probe_globals %1
call :probe_test %1
call :probe_safety %1
call b.bat %1
exit /b 0

:probe_globals
exit /b 0

:probe_test
exit /b 0

:probe_safety
exit /b 0
