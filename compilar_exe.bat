@echo off
rem ===========================================================================
rem  compilar_exe.bat - Genera y ejecuta progfte.exe en DOSBox
rem ---------------------------------------------------------------------------
rem  1) Ejecuta el analizador (genera salida\progfte.asm y demas salidas).
rem  2) Copia macros\macros.lib junto al .asm (para el INCLUDE).
rem  3) Abre DOSBox, ensambla con TASM, enlaza con TLINK y ejecuta el .exe.
rem
rem  Requiere: Python en el PATH y DOSBox 0.74-3 instalado (ruta abajo).
rem  Herramientas incluidas en esta carpeta: tools\TASM.EXE y tools\TLINK.EXE
rem ===========================================================================
setlocal
cd /d "%~dp0"
for %%i in ("%~dp0.") do set "PROY=%%~fi"
set "DOSBOXPATH=C:\Program Files (x86)\DOSBox-0.74-3\DOSBox.exe"

if not exist "%DOSBOXPATH%" goto nodosbox

echo [1/3] Generando codigo ensamblador...
python src\analizador_lexico.py
if errorlevel 1 goto errorpython

echo [2/3] Preparando macros y configuracion de DOSBox...
if not exist "salida\macros" mkdir "salida\macros"
copy /y "macros\macros.lib" "salida\macros\macros.lib" >nul
if not exist "build" mkdir "build"

(
    echo [sdl]
    echo autolock=false
    echo output=ddraw
    echo windowresolution=1000x700
    echo [dosbox]
    echo memsize=16
    echo [cpu]
    echo core=auto
    echo cycles=auto
    echo [autoexec]
    echo @echo off
    echo mount c %PROY%
    echo mount d %PROY%\tools
    echo set PATH=%%PATH%%;d:\
    echo c:
    echo cd salida
    echo echo [3/3] Ensamblando con TASM...
    echo tasm progfte.asm
    echo if errorlevel 1 goto error
    echo echo Enlazando con TLINK...
    echo tlink progfte
    echo if errorlevel 1 goto error
    echo echo.
    echo echo ============== Ejecutando progfte.exe ==============
    echo progfte.exe
    echo echo ====================================================
    echo echo Programa terminado. Cierra esta ventana para salir.
    echo goto fin
    echo :error
    echo echo.
    echo echo *** Hubo errores al ensamblar o enlazar ***
    echo :fin
) > "build\dosbox_build.conf"

echo [3/3] Abriendo DOSBox...
start "" "%DOSBOXPATH%" -conf "%PROY%\build\dosbox_build.conf"
goto :eof

:nodosbox
echo [ERROR] No se encontro DOSBox en:
echo         %DOSBOXPATH%
echo Edita la linea "set DOSBOXPATH=..." de este archivo con la ruta correcta.
pause
exit /b 1

:errorpython
echo [ERROR] El analizador termino con error.
pause
exit /b 1
