@echo off
chcp 65001 >nul
title SOHA Agent - Mini agente de IA con Gemini
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo [X] Python no esta instalado. Descargalo en https://www.python.org/downloads/
  pause
  exit /b 1
)

if not exist ".venv" (
  echo [i] Creando entorno virtual .venv ...
  python -m venv .venv
)

call ".venv\Scripts\activate.bat"
echo [i] Instalando dependencias ...
pip install -q -r requirements.txt

if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo [!] Se creo el archivo .env. Abrelo, pega tu GEMINI_API_KEY y vuelve a ejecutar.
  notepad .env
  pause
  exit /b 0
)

python main.py
pause
