@echo off
rem ===========================================================================
rem  compilar_exe.bat - Analiza un fuente PF2025, lo ensambla en DOSBox y lo
rem                     ejecuta como .exe
rem ---------------------------------------------------------------------------
rem  Uso:
rem      compilar_exe.bat                  -> usa entrada\progfte.txt
rem      compilar_exe.bat calc             -> usa entrada\calc.txt (calculadora)
rem      compilar_calc.bat                 -> atajo de doble clic para la calculadora
rem
rem  Pasos:
rem   1) Ejecuta el analizador (genera salida\<programa>.* y el .asm).
rem   2) Copia macros\macros.lib junto al .asm (para el INCLUDE).
rem   3) Abre DOSBox: TASM -> TLINK -> ejecuta <programa>.exe
rem
rem  Requiere: Python 3 y DOSBox 0.74-3.
rem  Ensamblador incluido en esta carpeta: tools\TASM.EXE y tools\TLINK.EXE
rem ===========================================================================
setlocal
cd /d "%~dp0"
for %%i in ("%~dp0.") do set "PROY=%%~fi"

rem ---------------------------------------------------------------------------
rem Programa a compilar (por omision progfte)
rem ---------------------------------------------------------------------------
set "PROGRAMA=%~1"
if "%PROGRAMA%"=="" set "PROGRAMA=progfte"
for %%f in ("%PROGRAMA%") do set "PROGRAMA=%%~nf"
rem TASM corre dentro de DOS: el nombre debe caber en 8.3
if not "%PROGRAMA:~8%"=="" goto :nombre_largo
if not exist "entrada\%PROGRAMA%.txt" goto :sin_fuente

rem ---------------------------------------------------------------------------
rem 1) Localizar Python (py, python, o una instalacion conocida)
rem ---------------------------------------------------------------------------
set "PYEXE="
set "PYARGS="

py -3 -c "import sys" >nul 2>&1
if not errorlevel 1 (
    set "PYEXE=py"
    set "PYARGS=-3"
    goto :python_ok
)

python -c "import sys" >nul 2>&1
if not errorlevel 1 (
    set "PYEXE=python"
    goto :python_ok
)

python3 -c "import sys" >nul 2>&1
if not errorlevel 1 (
    set "PYEXE=python3"
    goto :python_ok
)

for /d %%d in ("%LOCALAPPDATA%\Programs\Python\Python3*") do if exist "%%~d\python.exe" set "PYEXE=%%~d\python.exe"
if defined PYEXE goto :python_ok
for /d %%d in ("%ProgramFiles%\Python3*") do if exist "%%~d\python.exe" set "PYEXE=%%~d\python.exe"
if defined PYEXE goto :python_ok
for /d %%d in ("C:\Python3*") do if exist "%%~d\python.exe" set "PYEXE=%%~d\python.exe"
if defined PYEXE goto :python_ok

echo [ERROR] No se encontro Python 3 en este equipo.
echo         Instalalo desde https://www.python.org/downloads/
echo         y marca la opcion "Add python.exe to PATH".
pause
exit /b 1

:python_ok

rem ---------------------------------------------------------------------------
rem 2) Localizar DOSBox
rem ---------------------------------------------------------------------------
set "DOSBOXPATH=%ProgramFiles(x86)%\DOSBox-0.74-3\DOSBox.exe"
if exist "%DOSBOXPATH%" goto :dosbox_ok

set "DOSBOXPATH=%ProgramFiles%\DOSBox-0.74-3\DOSBox.exe"
if exist "%DOSBOXPATH%" goto :dosbox_ok

set "DOSBOXPATH="
for %%f in ("%ProgramFiles(x86)%\DOSBox*\DOSBox.exe") do set "DOSBOXPATH=%%~f"
if defined DOSBOXPATH goto :dosbox_ok
for %%f in ("%ProgramFiles%\DOSBox*\DOSBox.exe") do set "DOSBOXPATH=%%~f"
if defined DOSBOXPATH goto :dosbox_ok
for %%f in ("%LOCALAPPDATA%\DOSBox*\DOSBox.exe") do set "DOSBOXPATH=%%~f"
if defined DOSBOXPATH goto :dosbox_ok

echo [ERROR] No se encontro DOSBox en este equipo.
echo         Instalalo desde https://www.dosbox.com/download.php?main=1
pause
exit /b 1

:dosbox_ok

rem ---------------------------------------------------------------------------
rem 3) Analizador, macros y configuracion de DOSBox
rem ---------------------------------------------------------------------------
echo ============================================================
echo   PROGRAMA FUENTE : entrada\%PROGRAMA%.txt
echo   SALIDAS         : salida\%PROGRAMA%.*
echo ============================================================
echo.
echo [1/3] Ejecutando el analizador...
"%PYEXE%" %PYARGS% src\analizador_lexico.py --entrada "entrada\%PROGRAMA%.txt"
if errorlevel 1 goto errorpython

echo [2/3] Preparando macros y configuracion de DOSBox...
if not exist "salida\macros" mkdir "salida\macros"
copy /y "macros\macros.lib" "salida\macros\macros.lib" >nul
if not exist "build" mkdir "build"

rem Cerrar DOSBox abiertos: si un .exe anterior sigue corriendo, TLINK no puede
rem sobrescribirlo y el ensamblado falla con mensajes poco claros.
taskkill /IM DOSBox.exe /F >nul 2>&1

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
    echo cls
    echo echo ============ Analizador PF2025 : %PROGRAMA% ============
    echo echo.
    echo echo Ensamblando %PROGRAMA%.asm con TASM...
    echo tasm %PROGRAMA%.asm
    echo echo.
    echo echo Enlazando con TLINK...
    echo tlink %PROGRAMA%
    echo echo.
    echo echo ============== Ejecutando %PROGRAMA%.exe ==============
    echo cls
    echo %PROGRAMA%.exe
    echo echo.
    echo echo ==========================================================
    echo echo Programa terminado. Presiona una tecla para cerrar DOSBox.
    echo pause ^> nul
    echo exit
) > "build\dosbox_build.conf"

echo [3/3] Abriendo DOSBox...
start "" "%DOSBOXPATH%" -noconsole -conf "%PROY%\build\dosbox_build.conf"
exit /b 0

:sin_fuente
echo [ERROR] No existe el archivo fuente: entrada\%PROGRAMA%.txt
echo.
echo Fuentes disponibles en entrada\:
dir /b entrada\*.txt
pause
exit /b 1

:nombre_largo
echo [ERROR] El nombre "%PROGRAMA%" tiene mas de 8 caracteres.
echo         TASM se ejecuta dentro de DOSBox (nombres 8.3), asi que el
echo         fuente debe llamarse, por ejemplo, calc.txt y no calculadora.txt
pause
exit /b 1

:errorpython
echo [ERROR] El analizador termino con error.
pause
exit /b 1
