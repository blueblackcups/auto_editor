@echo off
echo YouTube Highlighter - Auto Resume (CLI)
echo.
echo This will automatically continue from where the process failed.
echo Usage: resume_cli.bat [--force]
echo.
python resume_cli.py %*
pause
