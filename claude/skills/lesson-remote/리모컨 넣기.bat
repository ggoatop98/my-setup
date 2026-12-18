@echo off
chcp 65001 >nul
title 리모컨 넣기
rem HTML 파일을 이 파일 위에 끌어다 놓으면, 폰 리모컨 한 줄을 넣은 사본 "(리모컨).html" 을 같은 폴더에 만든다. 원본은 그대로 둔다.
if "%~1"=="" (
  echo.
  echo   HTML 파일을 이 파일 위에 끌어다 놓으세요.
  echo.
  pause
  exit /b
)
python "%~dp0scripts\add_remote.py" --copy %*
echo.
pause
