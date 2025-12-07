@echo off
echo Starting AI Companion System...

:: Start Django Backend in a new window
start "AI Backend" cmd /k "cd backend && python manage.py runserver"

:: Wait for server to start
timeout /t 5

:: Start Python Assistant in a new window
start "AI Assistant" cmd /k "python main.py"

echo System Started!
echo Open http://127.0.0.1:8000/ to view the interface.
pause
