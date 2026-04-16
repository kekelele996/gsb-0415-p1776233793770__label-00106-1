#!/bin/bash
# -*- coding: utf-8 -*-
set -e
cd "$(dirname "$0")"

# =====================================================
# 消消乐游戏 - 一键启动脚本 (Linux/macOS)
# PyQt5 版本
# =====================================================

APP_NAME="消消乐 Match-3 Game"
REQUIRED_PYTHON_VERSION="3.8"
TARGET_PYTHON_VERSION="3.11"
VENV_DIR=".venv"

echo "============================================"
echo "  $APP_NAME - 一键启动脚本"
echo "  版本管理 + 自动环境配置"
echo "============================================"
echo ""

# =====================================================
# 工具函数
# =====================================================

command_exists() {
    command -v "$1" >/dev/null 2>&1
}

version_gte() {
    local v1=$(echo "$1" | sed 's/^v//' | sed 's/[^0-9.]//g')
    local v2=$(echo "$2" | sed 's/^v//' | sed 's/[^0-9.]//g')
    
    if [[ "$(printf '%s\n%s' "$v2" "$v1" | sort -V | head -n1)" == "$v2" ]]; then
        return 0
    else
        return 1
    fi
}

print_ok() { echo "  ✓ $1"; }
print_fail() { echo "  ✗ $1"; }
print_info() { echo "  → $1"; }
print_warn() { echo "  ⚠️  $1"; }

# =====================================================
# Step 0: 安装 Homebrew（仅 macOS）
# =====================================================
install_homebrew() {
    if [[ "$OSTYPE" != "darwin"* ]]; then
        return 0
    fi
    
    echo "[0/4] 检测包管理器 Homebrew..."
    
    if command_exists brew; then
        print_ok "Homebrew 已安装"
        return 0
    fi
    
    print_fail "Homebrew 未安装"
    print_info "正在安装 Homebrew（macOS 包管理器）..."
    
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    
    if [[ -f "/opt/homebrew/bin/brew" ]]; then
        eval "$(/opt/homebrew/bin/brew shellenv)"
        echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
    elif [[ -f "/usr/local/bin/brew" ]]; then
        eval "$(/usr/local/bin/brew shellenv)"
    fi
    
    print_ok "Homebrew 安装完成"
}

# =====================================================
# Step 1: 检测/安装 Python
# =====================================================
install_python() {
    echo "[1/4] 检测 Python 环境..."
    
    local python_cmd=""
    local current_version=""
    
    # 检测 python3 或 python
    if command_exists python3; then
        python_cmd="python3"
    elif command_exists python; then
        python_cmd="python"
    fi
    
    if [[ -n "$python_cmd" ]]; then
        current_version=$($python_cmd --version 2>&1 | awk '{print $2}')
        if version_gte "$current_version" "$REQUIRED_PYTHON_VERSION"; then
            print_ok "Python $current_version 已安装（满足 >= $REQUIRED_PYTHON_VERSION）"
            export PYTHON_CMD="$python_cmd"
            return 0
        else
            print_warn "Python $current_version 版本过低（需要 >= $REQUIRED_PYTHON_VERSION）"
        fi
    else
        print_fail "Python 未安装"
    fi
    
    print_info "正在安装 Python $TARGET_PYTHON_VERSION..."
    
    if [[ "$OSTYPE" == "darwin"* ]]; then
        install_homebrew
        brew install python@$TARGET_PYTHON_VERSION
        brew link --overwrite python@$TARGET_PYTHON_VERSION 2>/dev/null || true
        export PYTHON_CMD="python$TARGET_PYTHON_VERSION"
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        if command_exists apt-get; then
            sudo apt-get update
            sudo apt-get install -y python${TARGET_PYTHON_VERSION} python${TARGET_PYTHON_VERSION}-pip python${TARGET_PYTHON_VERSION}-venv
            export PYTHON_CMD="python${TARGET_PYTHON_VERSION}"
        elif command_exists yum; then
            sudo yum install -y python${TARGET_PYTHON_VERSION//./}
            export PYTHON_CMD="python${TARGET_PYTHON_VERSION}"
        elif command_exists pacman; then
            sudo pacman -S --noconfirm python python-pip
            export PYTHON_CMD="python"
        else
            print_fail "无法自动安装 Python，请手动安装: https://www.python.org/downloads/"
            exit 1
        fi
    fi
    
    print_ok "Python 安装完成"
}

# =====================================================
# Step 2: 创建/激活虚拟环境
# =====================================================
setup_venv() {
    echo "[2/4] 配置 Python 虚拟环境..."
    
    cd frontend-user
    
    if [[ ! -d "$VENV_DIR" ]]; then
        print_info "创建虚拟环境: $VENV_DIR"
        $PYTHON_CMD -m venv "$VENV_DIR"
        print_ok "虚拟环境创建完成"
    else
        print_ok "虚拟环境已存在: $VENV_DIR"
    fi
    
    # 激活虚拟环境
    print_info "激活虚拟环境..."
    if [[ -f "$VENV_DIR/bin/activate" ]]; then
        source "$VENV_DIR/bin/activate"
        print_ok "虚拟环境已激活"
    else
        print_fail "无法激活虚拟环境"
        exit 1
    fi
}

# =====================================================
# Step 3: 安装依赖
# =====================================================
install_dependencies() {
    echo "[3/4] 安装项目依赖..."
    
    # 升级 pip
    pip install --upgrade pip -q
    
    # 检查是否需要重新安装
    if [[ -f ".requirements.hash" ]]; then
        local current_hash=$(md5sum requirements.txt 2>/dev/null || md5 -q requirements.txt 2>/dev/null)
        local saved_hash=$(cat ".requirements.hash")
        if [[ "$current_hash" == "$saved_hash" ]]; then
            print_ok "依赖已安装且为最新"
            return 0
        fi
    fi
    
    print_info "安装 PyQt5 及相关依赖..."
    pip install -r requirements.txt -q
    
    # 保存 hash
    md5sum requirements.txt 2>/dev/null > ".requirements.hash" || \
    md5 -q requirements.txt 2>/dev/null > ".requirements.hash"
    
    print_ok "依赖安装完成"
}

# =====================================================
# Step 4: 启动游戏
# =====================================================
start_game() {
    echo "[4/4] 启动游戏..."
    echo ""
    echo "🎮 正在启动 $APP_NAME..."
    echo ""
    
    python main.py
}

# =====================================================
# 主流程
# =====================================================
main() {
    install_python
    setup_venv
    install_dependencies
    start_game
}

main
