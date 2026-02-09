@echo off
REM Ejemplo de uso del GitHub Account Manager en Windows

echo === GitHub Account Manager - Ejemplo de Uso ===
echo.

REM Iniciar el script en modo interactivo
echo 1. Iniciando el script en modo interactivo...
python github_account_manager.py
echo.

echo === Ejemplo completado ===
echo.
echo Para usar en tus repositorios:
echo   cd tu-repositorio
echo   python github_account_manager.py
echo   Selecciona la opción 6 para detección y cambio automático
echo.
echo Opciones principales:
echo   1 - Agregar cuenta con detección automática
echo   2 - Agregar cuenta manualmente
echo   3 - Listar cuentas configuradas
echo   4 - Detectar cuenta del repositorio actual
echo   5 - Cambiar cuenta manualmente
echo   6 - Detección y cambio automático
echo   7 - Limpiar asociación del repositorio
echo   8 - Ver configuración actual de git
echo   9 - Ayuda
echo   10 - Salir
echo.

pause
