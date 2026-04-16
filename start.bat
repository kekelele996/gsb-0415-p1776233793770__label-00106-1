@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion
cd /d "%~dp0"

:: =====================================================
:: 消消乐游戏 - 一键启动脚本 (Windows)
:: PyQt5 版本
:: =====================================================

set APP_NAME=消消乐 Match-3 Game
set REQUIRED_PYTHON_MAJOR=3
set REQUIRED_PYTHON_MINOR=8
set TARGET_PYTHON_VERSION=3.11.0
set VENV_DIR=.venv

echo ============================================
echo   %APP_NAME% - 一键启动脚本
echo   版本管理 + 自动环境配置
echo ============================================
echo.

:: =====================================================
:: Step 0: 检测包管理器
:: =====================================================
echo [0/4] 检测包管理器...
set PKG_MANAGER=none

where winget >nul 2>&1
if %errorlevel% equ 0 (
    set PKG_MANAGER=winget
    echo   ✓ 检测到 winget 包管理器
    goto :check_python
)

where choco >nul 2>&1
if %errorlevel% equ 0 (
    set PKG_MANAGER=choco
    echo   ✓ 检测到 Chocolatey 包管理器
    goto :check_python
)

echo   ⚠ 未检测到包管理器，将尝试直接下载安装
set PKG_MANAGER=direct
goto :check_python

:: =====================================================
:: Step 1: 检测/安装 Python
:: =====================================================
:check_python
echo.
echo [1/4] 检测 Python 环境...

where python >nul 2>&1
if %errorlevel% neq 0 (
    echo   ✗ Python 未安装
    goto :install_python
)

:: 获取版本
for /f "tokens=2" %%v in ('python --version 2^>^&1') do set PY_VERSION=%%v
for /f "tokens=1,2 delims=." %%a in ("%PY_VERSION%") do (
    set PY_MAJOR=%%a
    set PY_MINOR=%%b
)

:: 版本比较
if %PY_MAJOR% LSS %REQUIRED_PYTHON_MAJOR% (
    echo   ⚠ Python %PY_VERSION% 版本过低（需要 ^>= 3.8）
    goto :install_python
)
if %PY_MAJOR% EQU %REQUIRED_PYTHON_MAJOR% (
    if %PY_MINOR% LSS %REQUIRED_PYTHON_MINOR% (
        echo   ⚠ Python %PY_VERSION% 版本过低（需要 ^>= 3.8）
        goto :install_python
    )
)

echo   ✓ Python %PY_VERSION% 已安装
goto :setup_venv

:install_python
echo   → 正在安装 Python %TARGET_PYTHON_VERSION%...

if "%PKG_MANAGER%"=="winget" (
    winget install Python.Python.3.11 --silent --accept-source-agreements --accept-package-agreements
) else if "%PKG_MANAGER%"=="choco" (
    choco install python --version=%TARGET_PYTHON_VERSION% -y
) else (
    echo   → 正在打开 Python 下载页面...
    start https://www.python.org/downloads/
    echo   请安装 Python 3.11+ 后重新运行此脚本
    pause
    exit /b 1
)

call refreshenv 2>nul

:: =====================================================
:: Step 2: 创建/激活虚拟环境
:: =====================================================
:setup_venv
echo.
echo [2/4] 配置 Python 虚拟环境...

cd frontend-user

if not exist "%VENV_DIR%" (
    echo   → 创建虚拟环境: %VENV_DIR%
    python -m venv "%VENV_DIR%"
    if %errorlevel% neq 0 (
        echo   ❌ 虚拟环境创建失败
        pause
        exit /b 1
    )
    echo   ✓ 虚拟环境创建完成
) else (
    echo   ✓ 虚拟环境已存在: %VENV_DIR%
)

:: 激活虚拟环境
echo   → 激活虚拟环境...
if exist "%VENV_DIR%\Scripts\activate.bat" (
    call "%VENV_DIR%\Scripts\activate.bat"
    echo   ✓ 虚拟环境已激活
) else (
    echo   ❌ 无法找到激活脚本
    pause
    exit /b 1
)

:: =====================================================
:: Step 3: 安装依赖
:: =====================================================
echo.
echo [3/4] 安装项目依赖...

:: 升级 pip
pip install --upgrade pip -q

:: 检查是否需要重新安装
set NEEDS_INSTALL=1
if exist "%VENV_DIR%\.requirements.installed" (
    for %%A in (requirements.txt) do set REQ_TIME=%%~tA
    for %%B in ("%VENV_DIR%\.requirements.installed") do set INST_TIME=%%~tB
    if "!REQ_TIME!" LEQ "!INST_TIME!" (
        echo   ✓ 依赖已安装且为最新
        set NEEDS_INSTALL=0
    )
)

if "!NEEDS_INSTALL!"=="1" (
    echo   → 安装 PyQt5 及相关依赖...
    pip install -r requirements.txt -q
    if %errorlevel% neq 0 (
        echo   ❌ 依赖安装失败
        pause
        exit /b 1
    )
    echo installed > "%VENV_DIR%\.requirements.installed"
    echo   ✓ 依赖安装完成
)

:: =====================================================
:: Step 4: 启动游戏
:: =====================================================
echo.
echo [4/4] 启动游戏...
echo.
echo 🎮 正在启动 %APP_NAME%...
echo.

python main.py

if %errorlevel% neq 0 (
    echo.
    echo ❌ 游戏启动失败
    pause
    exit /b 1
)

exit /b 0
