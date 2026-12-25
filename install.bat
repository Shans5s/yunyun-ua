@echo off
chcp 65001 >nul
title Yunyun Syndrome UA
cd /d "%~dp0"

if not exist "Patches\strings.json" (
  echo Не знайдено папку Patches. Спочатку повністю розпакуйте архів.
  goto end
)

py -3 --version >nul 2>&1
if errorlevel 1 (
  echo Потрібен Python 3.10 або новіший: https://www.python.org/downloads/
  echo Встановіть його та запустіть цей файл ще раз.
  goto end
)

echo Закрийте гру перед встановленням.
pause

py -3 -m pip install --disable-pip-version-check UnityPy pillow psutil
if errorlevel 1 (
  echo Не вдалося встановити бібліотеки. Перевірте інтернет.
  goto end
)

py -3 yunyun_patcher.py
if errorlevel 1 (
  echo.
  echo Сталася помилка. Зробіть знімок цього вікна та створіть Issue:
  echo https://github.com/shans5s/yunyun-ua/issues
  goto end
)

echo.
echo Готово! Запустіть гру та виберіть англійську мову.

:end
echo.
pause
