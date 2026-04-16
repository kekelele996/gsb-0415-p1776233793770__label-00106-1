# -*- coding: utf-8 -*-
"""
游戏配置文件
包含所有游戏常量、颜色定义、动画参数等
PyQt5 版本
"""
from PyQt5.QtGui import QColor, QFontDatabase
from PyQt5.QtCore import Qt
import sys
import os

# 项目内置字体路径（霞鹜文楷，SIL OFL 开源协议）
_BUNDLED_FONT_PATH = os.path.join(
    os.path.dirname(__file__), "assets", "fonts", "LXGWWenKai-Light.ttf"
)
_BUNDLED_FONT_FAMILY = "LXGW WenKai Light"
_CACHED_FONT_FAMILY = None


def get_font_family():
    """优先使用项目内置霞鹜文楷字体，不可用时回退到系统字体"""
    global _CACHED_FONT_FAMILY
    if _CACHED_FONT_FAMILY:
        return _CACHED_FONT_FAMILY

    if os.path.exists(_BUNDLED_FONT_PATH):
        font_id = QFontDatabase.addApplicationFont(_BUNDLED_FONT_PATH)
        if font_id != -1:
            _CACHED_FONT_FAMILY = _BUNDLED_FONT_FAMILY
            return _CACHED_FONT_FAMILY

    # 回退到系统中文字体
    if sys.platform == "darwin":
        _CACHED_FONT_FAMILY = "PingFang SC"
    elif sys.platform == "win32":
        _CACHED_FONT_FAMILY = "Microsoft YaHei"
    else:
        _CACHED_FONT_FAMILY = "Arial"
    return _CACHED_FONT_FAMILY

# 屏幕设置
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 800
FPS = 60

# 颜色定义 (QColor 格式)
COLORS = {
    'background': QColor(245, 247, 250),
    'card_bg': QColor(255, 255, 255),
    'primary': QColor(74, 144, 226),
    'secondary': QColor(108, 117, 125),
    'success': QColor(80, 200, 120),
    'warning': QColor(245, 166, 35),
    'danger': QColor(231, 76, 60),
    'info': QColor(23, 162, 184),
    'text': QColor(52, 58, 64),
    'text_dark': QColor(44, 62, 80),
    'text_light': QColor(149, 165, 166),
    'border': QColor(189, 195, 199)
}

# 颜色定义 (RGB 元组格式，用于兼容)
COLORS_RGB = {
    'background': (245, 247, 250),
    'card_bg': (255, 255, 255),
    'primary': (74, 144, 226),
    'secondary': (108, 117, 125),
    'success': (80, 200, 120),
    'warning': (245, 166, 35),
    'danger': (231, 76, 60),
    'info': (23, 162, 184),
    'text': (52, 58, 64),
    'text_dark': (44, 62, 80),
    'text_light': (149, 165, 166),
    'border': (189, 195, 199)
}

# 元素颜色 (QColor 格式)
ELEMENT_COLORS = {
    'red': QColor(231, 76, 60),
    'blue': QColor(52, 152, 219),
    'green': QColor(46, 204, 113),
    'yellow': QColor(241, 196, 15),
    'purple': QColor(155, 89, 182),
    'orange': QColor(230, 126, 34)
}

# 元素颜色 (RGB 元组格式)
ELEMENT_COLORS_RGB = {
    'red': (231, 76, 60),
    'blue': (52, 152, 219),
    'green': (46, 204, 113),
    'yellow': (241, 196, 15),
    'purple': (155, 89, 182),
    'orange': (230, 126, 34)
}

# 游戏区域设置
GAME_AREA_X = 250
GAME_AREA_Y = 100
CELL_SIZE = 60
CELL_PADDING = 4

# 动画时长（毫秒）
ANIMATION_SWAP = 500      # 交换动画 0.5秒
ANIMATION_REMOVE = 400    # 消除动画 0.4秒
ANIMATION_DROP = 200      # 下落动画 0.2秒/格
ANIMATION_EXPLODE = 400
ANIMATION_TRANSITION = 500

# 音效音量
MUSIC_VOLUME = 0.5
SFX_VOLUME = 0.7

# 分数计算
SCORE_BASE = {
    '3_match': 100,
    '4_match': 200,
    '5_match': 500,
    'bomb': 150,
    'rainbow': 300,
    'row_clear': 400,
    'column_clear': 400
}

COMBO_MULTIPLIER = 1.5

# 特殊元素生成条件
SPECIAL_ELEMENT_RULES = {
    'bomb': 4,          # 匹配4个生成炸弹
    'rainbow': 5,       # 匹配5个生成彩虹
    'row_clear': 4,     # 4个水平排列
    'column_clear': 4   # 4个垂直排列
}

# UI设置
BUTTON_WIDTH = 200
BUTTON_HEIGHT = 50
BUTTON_RADIUS = 8
CARD_RADIUS = 12

# 字体大小
FONT_TITLE = 48
FONT_SUBTITLE = 32
FONT_NORMAL = 24
FONT_SMALL = 18

# 时间限制（秒）
TIME_LIMIT_PER_MOVE = 10  # 关卡9-10使用

# 字体配置：始终通过 get_font_family() 获取当前平台的可用字体
FONT_FAMILY = None
