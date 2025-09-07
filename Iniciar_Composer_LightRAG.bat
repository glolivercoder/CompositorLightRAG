@echo off
chcp 65001 > nul
setlocal EnableDelayedExpansion

echo Iniciando Compositor LightRAG...
echo ================================

:: Ativar ambiente virtual
call .venv\Scripts\activate.bat

:: Criar diretório de logs se não existir
if not exist "logs" mkdir logs
set LOG_FILE=logs\_Composer_LightRAG.log

:: Criar diretórios necessários se não existirem
if not exist "rag_storage" mkdir rag_storage
if not exist "embeddings" mkdir embeddings
if not exist "temp_docs" mkdir temp_docs

:: Liberar portas se necessário
powershell -Command "Get-NetTCPConnection -LocalPort 8000,8501 -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }"
timeout /t 2 /nobreak > nul

:: Verificar e instalar o LightRAG se necessário
echo Verificando instalação do LightRAG...
call .venv\Scripts\activate.bat && python -c "import lightrag_hku" 2>nul
if errorlevel 1 (
    echo Instalando LightRAG...
    call .venv\Scripts\activate.bat && pip install --no-cache-dir git+https://github.com/HKUDS/LightRAG.git
)

:: Iniciar servidores
echo [%date% %time%] Iniciando serviços...
echo ================================

:: Iniciar backend (FastAPI)
start "Backend - FastAPI" cmd /k "call .venv\Scripts\activate.bat && python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000"

:: Aguardar backend iniciar
timeout /t 3 /nobreak > nul

:: Iniciar frontend (Streamlit)
start "Frontend - Streamlit" cmd /k "call .venv\Scripts\activate.bat && python -m streamlit run src/streamlit_app.py --server.port 8501"

:: Aguardar frontend iniciar
timeout /t 3 /nobreak > nul

:: Iniciar LightRAG GUI
start "LightRAG GUI" cmd /k "call .venv\Scripts\activate.bat && python -m lightrag_hku.gui"

echo Compositor LightRAG iniciado!
echo - Backend: http://localhost:8000
echo - Frontend: http://localhost:8501
echo - LightRAG GUI: Interface gráfica nativa
echo.
echo Logs disponíveis em: %LOG_FILE%
echo ================================
pause
