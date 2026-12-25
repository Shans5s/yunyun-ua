@echo off
chcp 65001 >nul
title Yunyun Syndrome UA
cd /d "%~dp0"

if not exist "Patches\strings.json" (
  echo Не знайдено папку Patches. Спочатку повністю розпакуйте архів.
  goto end
)

if exist "yunyun_patcher.exe" goto ready

py -3 --version >nul 2>&1
if errorlevel 1 (
  echo Тут немає yunyun_patcher.exe. Завантажте готовий архів yunyun-ua.zip:
  echo https://github.com/shans5s/yunyun-ua/releases/latest
  goto end
)

:ready
echo Перед встановленням:
echo   1. Закрийте гру.
echo   2. Відкрийте Steam і дочекайтеся, поки він завантажиться.
echo.
echo Наприкінці гра сама відкриється з ПОРОЖНІМ СИНІМ ЕКРАНОМ і закриється.
echo Так і має бути, не чіпайте її вікно.
echo.
pause

if exist "yunyun_patcher.exe" (
  yunyun_patcher.exe
  goto check
)

py -3 -m pip install --disable-pip-version-check UnityPy pillow psutil
if errorlevel 1 (
  echo Не вдалося встановити бібліотеки. Перевірте інтернет.
  goto end
)
py -3 yunyun_patcher.py

:check
if errorlevel 1 (
  echo.
  echo Сталася помилка. Зробіть знімок цього вікна та створіть Issue:
  echo https://github.com/shans5s/yunyun-ua/issues
  goto end
)

echo.
echo Якщо вище є рядок "catalog.bin saved.", переклад встановлено.
echo Запустіть гру та виберіть англійську мову.
echo.
echo Якщо там "No CRC mismatches captured", гра не встигла відкритися:
echo закрийте її та запустіть цей файл ще раз.

:end
echo.
pause
