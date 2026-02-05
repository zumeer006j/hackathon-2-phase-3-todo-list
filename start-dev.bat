@echo off
REM Development startup script for Windows

echo.
echo Starting Todo AI Chatbot (Phase III) Development Environment
echo.

REM Check prerequisites
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Error: Python not found. Install Python 3.11+
    exit /b 1
)

where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Error: Node.js not found. Install Node.js 18+
    exit /b 1
)

REM Backend setup
echo Setting up backend...
cd backend

if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
)

call venv\Scripts\activate.bat

if not exist ".env" (
    echo Warning: No .env file found. Copying from .env.example...
    copy .env.example .env
    echo Please edit backend\.env with your DATABASE_URL, OPENAI_API_KEY, and JWT_SECRET
    pause
    exit /b 1
)

echo Installing Python dependencies...
pip install -q -r requirements.txt

echo Running database migrations...
alembic upgrade head

echo Backend ready!
echo.

echo Starting backend server...
start "Backend Server" cmd /k "uvicorn src.main:app --reload --host 0.0.0.0 --port 8000"

cd ..

REM Frontend setup
echo Setting up frontend...
cd frontend

if not exist "node_modules" (
    echo Installing Node.js dependencies...
    call npm install
)

if not exist ".env.local" (
    echo Creating .env.local...
    copy .env.local.example .env.local
)

echo Frontend ready!
echo.

echo Starting frontend server...
start "Frontend Server" cmd /k "npm run dev"

cd ..

echo.
echo Development environment started!
echo.
echo Services:
echo    Backend:  http://localhost:8000
echo    API Docs: http://localhost:8000/docs
echo    Frontend: http://localhost:3000
echo    Chat UI:  http://localhost:3000/chat
echo.
echo Press any key to exit...
pause >nul
