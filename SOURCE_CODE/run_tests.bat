@echo off
setlocal
cd /d "%~dp0"

echo ==========================================
echo  SauceDemo Automated Test Runner
echo ==========================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found on PATH.
    echo Install Python 3.x from https://www.python.org/downloads/
    echo and tick "Add python.exe to PATH" during setup.
    echo.
    pause
    exit /b 1
)

python -c "import pytest, selenium, pytest_html" >nul 2>nul
if errorlevel 1 (
    echo Installing required packages from requirements.txt...
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Package installation failed. Check your internet connection.
        echo.
        pause
        exit /b 1
    )
)

if /i "%~1"=="headless" (
    set HEADLESS=true
    echo Mode: headless, no browser window
) else (
    set HEADLESS=false
    echo Mode: visible browser window
)
if defined CHROMEDRIVER echo Driver: %CHROMEDRIVER%

if not exist reports mkdir reports
if not exist screenshots mkdir screenshots

echo.
echo Running all 77 test cases. This takes about 6 to 8 minutes.
echo.
python -m pytest --html=reports/test_report.html --self-contained-html --junitxml=reports/test_results.xml
set RESULT=%ERRORLEVEL%

echo.
echo Report: reports\test_report.html
echo Note: 10 failures are expected. They are defect probes for the SauceDemo
echo problem_user, error_user and visual_user accounts, documented in the DOCUMENTATION folder.
echo.

if exist "reports\test_report.html" start "" "reports\test_report.html"
if "%~1"=="" pause
exit /b %RESULT%
