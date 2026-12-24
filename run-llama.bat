@echo off
setlocal
set "MODEL=%~dp0book-reader\models\qwen\qwen2.5-coder-1.5b-instruct-q4_k_m.gguf"
netstat -ano | findstr ":8080" | findstr "LISTENING" >nul
if not errorlevel 1 (
    echo llama-server already running on :8080
    exit /b 0
)
if not exist "%MODEL%" (
    echo Qwen model not found: %MODEL%
    exit /b 1
)
echo Starting llama-server with Qwen on :8080 ...
start "llama-server" llama-server.exe -m "%MODEL%" --port 8080 -t 3
