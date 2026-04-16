# -*- coding: utf-8 -*-
"""
UI 管理模块
负责界面渲染与事件处理
PyQt5 版本
"""
import time
from PyQt5.QtWidgets import QWidget
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush, QFont
from PyQt5.QtCore import Qt, QRectF, QPointF

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, CELL_SIZE,
    COLORS, FONT_TITLE, FONT_NORMAL, FONT_SUBTITLE, FONT_SMALL,
    BUTTON_WIDTH, BUTTON_HEIGHT, BUTTON_RADIUS, CARD_RADIUS,
    get_font_family
)


class UIManager(QWidget):
    """
    UI 管理器
    负责游戏界面的渲染与点击事件处理
    对应需求文档中的 UIManager 类
    """

    def __init__(self, game_manager):
        super().__init__()
        self.game_manager = game_manager
        self.setMinimumSize(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.setMouseTracking(True)

    def paintEvent(self, event):
        """绘制游戏界面"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        painter.fillRect(self.rect(), COLORS['background'])

        state = self.game_manager.state
        if state == 'menu':
            self.render_menu(painter)
        elif state == 'level_select':
            self._draw_level_select(painter)
        elif state == 'game':
            self.render_game(painter)
        elif state == 'result':
            self.render_result(painter)
        elif state == 'pause':
            self.render_game(painter)
            self._draw_pause_overlay(painter)
        elif state == 'settings':
            self._draw_settings(painter)
        elif state == 'help':
            self._draw_help(painter)

        if self.game_manager.show_fps:
            self._draw_fps(painter)

    def render_menu(self, painter):
        """渲染主菜单"""
        font = QFont(get_font_family(), FONT_TITLE)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QPen(COLORS['primary']))
        painter.drawText(QRectF(0, 100, SCREEN_WIDTH, 80), Qt.AlignCenter, "消消乐")

        font.setPointSize(FONT_NORMAL)
        font.setBold(False)
        painter.setFont(font)
        painter.setPen(QPen(COLORS['text_light']))
        painter.drawText(QRectF(0, 170, SCREEN_WIDTH, 40), Qt.AlignCenter, "Match-3 Puzzle Game")

        buttons = [
            ('start', '开始游戏', COLORS['primary'], 300),
            ('select_level', '选择关卡', COLORS['success'], 380),
            ('settings', '游戏设置', COLORS['warning'], 460),
            ('quit', '退出游戏', COLORS['danger'], 540)
        ]
        self.game_manager.menu_buttons = []
        for btn_id, text, color, y in buttons:
            rect = self._draw_button(painter, text, SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2, y,
                                    BUTTON_WIDTH, BUTTON_HEIGHT, color)
            self.game_manager.menu_buttons.append((btn_id, rect))

        help_rect = QRectF(SCREEN_WIDTH - 70, 20, 50, 50)
        painter.setBrush(QBrush(COLORS['info']))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(help_rect)
        font.setPointSize(FONT_SUBTITLE)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QPen(QColor(255, 255, 255)))
        painter.drawText(help_rect, Qt.AlignCenter, "?")
        self.game_manager.menu_buttons.append(('help', help_rect))

        highest = self.game_manager.data_manager.get_highest_level()
        font.setPointSize(FONT_SMALL)
        font.setBold(False)
        painter.setFont(font)
        painter.setPen(QPen(COLORS['text_light']))
        painter.drawText(QRectF(0, SCREEN_HEIGHT - 60, SCREEN_WIDTH, 30),
                        Qt.AlignCenter, f"已解锁关卡: {highest}")

    def render_game(self, painter):
        """渲染游戏界面"""
        if not self.game_manager.game_engine:
            return

        engine = self.game_manager.game_engine
        level_config = self.game_manager.level_manager.get_level_config(self.game_manager.current_level)

        header_rect = QRectF(50, 20, SCREEN_WIDTH - 100, 60)
        painter.setBrush(QBrush(COLORS['card_bg']))
        painter.setPen(QPen(COLORS['border'], 2))
        painter.drawRoundedRect(header_rect, CARD_RADIUS, CARD_RADIUS)

        font = QFont(get_font_family(), FONT_NORMAL)
        painter.setFont(font)
        painter.setPen(QPen(COLORS['text_dark']))
        painter.drawText(QPointF(70, 55), f"关卡 {level_config['level']}")
        painter.setPen(QPen(COLORS['primary']))
        painter.drawText(QPointF(250, 55), f"分数: {engine.score}/{engine.target_score}")
        moves_color = COLORS['danger'] if engine.moves_left <= 5 else COLORS['text_dark']
        painter.setPen(QPen(moves_color))
        painter.drawText(QPointF(550, 55), f"步数: {engine.moves_left}")

        if self.game_manager.time_limit and self.game_manager.move_start_time:
            if not self.game_manager.is_processing and not self.game_manager.animation_manager.is_animating():
                elapsed = time.time() - self.game_manager.move_start_time
                time_left = max(0, int(self.game_manager.time_limit - elapsed))
                time_color = COLORS['danger'] if time_left <= 3 else COLORS['warning']
                painter.setPen(QPen(time_color))
                painter.drawText(QPointF(750, 55), f"时间: {time_left}s")

        # 教学提示（关卡1-2）：明确的新手引导界面
        if level_config.get('is_tutorial') and level_config.get('tutorial_tips'):
            tip_index = int(time.time() // 5) % len(level_config['tutorial_tips'])
            tip_text = level_config['tutorial_tips'][tip_index]
            tip_h = 52
            tip_rect = QRectF(40, 88, SCREEN_WIDTH - 80, tip_h)
            painter.setBrush(QBrush(QColor(255, 248, 220)))
            painter.setPen(QPen(COLORS['warning'], 3))
            painter.drawRoundedRect(tip_rect, 12, 12)
            title_rect = QRectF(40, 88, SCREEN_WIDTH - 80, 24)
            font.setPointSize(FONT_SMALL)
            font.setBold(True)
            painter.setFont(font)
            painter.setPen(QPen(COLORS['primary']))
            painter.drawText(title_rect, Qt.AlignCenter, "💡 新手引导")
            content_rect = QRectF(50, 112, SCREEN_WIDTH - 100, 24)
            font.setBold(False)
            painter.setFont(font)
            painter.setPen(QPen(COLORS['text_dark']))
            painter.drawText(content_rect, Qt.AlignCenter, tip_text)

        grid = engine.grid
        rows = engine.grid_rows
        cols = engine.grid_cols
        grid_width = cols * CELL_SIZE
        grid_height = rows * CELL_SIZE
        grid_x = (SCREEN_WIDTH - grid_width) // 2
        grid_y = (SCREEN_HEIGHT - grid_height) // 2 + 20

        grid_rect = QRectF(grid_x - 10, grid_y - 10, grid_width + 20, grid_height + 20)
        painter.setBrush(QBrush(COLORS['card_bg']))
        painter.setPen(QPen(COLORS['border'], 2))
        painter.drawRoundedRect(grid_rect, CARD_RADIUS, CARD_RADIUS)

        painter.setPen(QPen(COLORS['border'], 1))
        for row in range(rows + 1):
            y = grid_y + row * CELL_SIZE
            painter.drawLine(QPointF(grid_x, y), QPointF(grid_x + grid_width, y))
        for col in range(cols + 1):
            x = grid_x + col * CELL_SIZE
            painter.drawLine(QPointF(x, grid_y), QPointF(x, grid_y + grid_height))

        for row in range(rows):
            for col in range(cols):
                element = grid[row][col]
                if element:
                    screen_x = grid_x + col * CELL_SIZE
                    screen_y = grid_y + row * CELL_SIZE
                    element.draw(painter, screen_x, screen_y)

        painter.setRenderHint(QPainter.Antialiasing)
        for row in range(rows):
            for col in range(cols):
                element = grid[row][col]
                if (element and element.is_locked and element.chain_partner_pos):
                    pr, pc = element.chain_partner_pos
                    if (pr, pc) > (row, col):
                        x1 = grid_x + col * CELL_SIZE + CELL_SIZE // 2
                        y1 = grid_y + row * CELL_SIZE + CELL_SIZE // 2
                        x2 = grid_x + pc * CELL_SIZE + CELL_SIZE // 2
                        y2 = grid_y + pr * CELL_SIZE + CELL_SIZE // 2
                        pen = QPen(QColor(180, 140, 60), 5)
                        pen.setCapStyle(Qt.RoundCap)
                        painter.setPen(pen)
                        painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))
                        painter.setBrush(QBrush(QColor(210, 170, 80)))
                        painter.setPen(Qt.NoPen)
                        painter.drawEllipse(QPointF(x1, y1), 5, 5)
                        painter.drawEllipse(QPointF(x2, y2), 5, 5)

        if engine.selected_element:
            row, col = engine.selected_element
            select_rect = QRectF(grid_x + col * CELL_SIZE, grid_y + row * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(COLORS['primary'], 3))
            painter.drawRect(select_rect)

        if hasattr(engine, 'hint_positions') and engine.hint_positions:
            if int(time.time() * 3) % 2 == 0:
                for row, col in engine.hint_positions:
                    hint_rect = QRectF(grid_x + col * CELL_SIZE, grid_y + row * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                    painter.setBrush(Qt.NoBrush)
                    painter.setPen(QPen(COLORS['warning'], 4))
                    painter.drawRect(hint_rect)

        self.game_manager.animation_manager.draw(painter)

        self.game_manager.game_buttons = []
        pause_rect = self._draw_button(painter, '暂停', 50, SCREEN_HEIGHT - 80, 100, 50, COLORS['warning'])
        self.game_manager.game_buttons.append(('pause', pause_rect))
        hint_rect = self._draw_button(painter, '提示', 170, SCREEN_HEIGHT - 80, 100, 50, COLORS['success'])
        self.game_manager.game_buttons.append(('hint', hint_rect))

    def render_result(self, painter):
        """渲染结算界面"""
        painter.fillRect(self.rect(), QColor(0, 0, 0, 150))
        result = self.game_manager.result_data
        if not result:
            return

        card_width = 550
        card_height = 580
        card_x = (SCREEN_WIDTH - card_width) // 2
        card_y = (SCREEN_HEIGHT - card_height) // 2
        card_rect = QRectF(card_x, card_y, card_width, card_height)
        painter.setBrush(QBrush(COLORS['card_bg']))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(card_rect, CARD_RADIUS, CARD_RADIUS)

        is_win = result['type'] == 'win'
        total_levels = self.game_manager.level_manager.get_total_levels()
        is_final = result['level'] >= total_levels
        if is_win:
            title = '全部通关！' if is_final else '恭喜过关！'
            title_color = COLORS['success']
        else:
            title = '挑战失败'
            title_color = COLORS['danger']

        font = QFont(get_font_family(), FONT_TITLE)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QPen(title_color))
        painter.drawText(QRectF(card_x, card_y + 40, card_width, 60), Qt.AlignCenter, title)

        font.setPointSize(FONT_NORMAL)
        font.setBold(False)
        painter.setFont(font)
        painter.setPen(QPen(COLORS['text_light']))
        painter.drawText(QRectF(card_x, card_y + 130, card_width, 30), Qt.AlignCenter,
                        f"得分: {result['score']}")
        painter.drawText(QRectF(card_x, card_y + 170, card_width, 30), Qt.AlignCenter,
                        f"目标: {result['target_score']}")

        if is_win and result.get('stars', 0) > 0:
            star_y = card_y + 240
            stars = result['stars']
            star_spacing = 60
            start_star_x = SCREEN_WIDTH // 2 - star_spacing
            font.setPointSize(FONT_SUBTITLE)
            painter.setFont(font)
            for i in range(3):
                star_x = start_star_x + i * star_spacing
                if i < stars:
                    painter.setPen(QPen(COLORS['warning']))
                    painter.drawText(QRectF(star_x - 15, star_y - 15, 30, 30), Qt.AlignCenter, "★")
                else:
                    painter.setPen(QPen(COLORS['text_light']))
                    painter.drawText(QRectF(star_x - 15, star_y - 15, 30, 30), Qt.AlignCenter, "☆")

        history_y = card_y + 300
        font.setPointSize(FONT_SMALL)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QPen(COLORS['primary']))
        painter.drawText(QRectF(card_x, history_y, card_width, 25), Qt.AlignCenter, "最近得分记录")

        history_y += 30
        level_history = self.game_manager.data_manager.get_level_history(result['level'], limit=5)
        font.setBold(False)
        font.setPointSize(FONT_SMALL)
        painter.setFont(font)

        if level_history:
            for i, record in enumerate(level_history):
                record_y = history_y + i * 25
                score_text = f"{record['score']}分"
                if record['result'] == 'win':
                    stars_text = "★" * record['stars'] + "☆" * (3 - record['stars'])
                    text = f"  {score_text}  {stars_text}"
                else:
                    text = f"  {score_text}  (未通关)"

                if i == 0:
                    painter.setPen(QPen(COLORS['success']))
                    text = "本次 →" + text
                else:
                    painter.setPen(QPen(COLORS['text_light']))
                    text = f"  {i}次前" + text

                painter.drawText(QRectF(card_x + 50, record_y, card_width - 100, 25), Qt.AlignLeft, text)
        else:
            painter.setPen(QPen(COLORS['text_light']))
            painter.drawText(QRectF(card_x, history_y, card_width, 25), Qt.AlignCenter, "暂无历史记录")

        self.game_manager.result_buttons = []
        button_y = card_y + 480
        button_width = 130
        button_spacing = 20

        if is_win:
            if is_final:
                total_width = button_width * 2 + button_spacing
                start_x = (SCREEN_WIDTH - total_width) // 2
                retry_rect = self._draw_button(painter, '重玩', start_x, button_y, button_width, 45, COLORS['primary'])
                self.game_manager.result_buttons.append(('retry', retry_rect))
                menu_rect = self._draw_button(painter, '返回菜单', start_x + button_width + button_spacing,
                                             button_y, button_width, 45, COLORS['text_light'])
                self.game_manager.result_buttons.append(('menu', menu_rect))
            else:
                total_width = button_width * 3 + button_spacing * 2
                start_x = (SCREEN_WIDTH - total_width) // 2
                next_rect = self._draw_button(painter, '下一关', start_x, button_y, button_width, 45, COLORS['success'])
                self.game_manager.result_buttons.append(('next_level', next_rect))
                retry_rect = self._draw_button(painter, '重试', start_x + button_width + button_spacing,
                                              button_y, button_width, 45, COLORS['primary'])
                self.game_manager.result_buttons.append(('retry', retry_rect))
                menu_rect = self._draw_button(painter, '返回菜单', start_x + (button_width + button_spacing) * 2,
                                             button_y, button_width, 45, COLORS['text_light'])
                self.game_manager.result_buttons.append(('menu', menu_rect))
        else:
            total_width = button_width * 2 + button_spacing
            start_x = (SCREEN_WIDTH - total_width) // 2
            retry_rect = self._draw_button(painter, '重试', start_x, button_y, button_width, 45, COLORS['primary'])
            self.game_manager.result_buttons.append(('retry', retry_rect))
            menu_rect = self._draw_button(painter, '返回菜单', start_x + button_width + button_spacing,
                                         button_y, button_width, 45, COLORS['text_light'])
            self.game_manager.result_buttons.append(('menu', menu_rect))

    def handle_click(self, x, y):
        """处理点击事件"""
        self.game_manager.handle_click(x, y)

    def show_animation(self, anim_type, pos):
        """
        显示动画效果
        Args:
            anim_type: 动画类型
            pos: 位置 (x, y)
        注：具体动画由 AnimationManager 在游戏逻辑中触发，此接口预留扩展
        """
        pass

    def _draw_level_select(self, painter):
        """绘制关卡选择"""
        font = QFont(get_font_family(), FONT_SUBTITLE)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QPen(COLORS['primary']))
        painter.drawText(QRectF(0, 50, SCREEN_WIDTH, 50), Qt.AlignCenter, "选择关卡")

        total_levels = self.game_manager.level_manager.get_total_levels()
        highest = self.game_manager.data_manager.get_highest_level()
        cols = 5
        btn_size = 80
        spacing = 20
        vertical_spacing = 60
        start_x = (SCREEN_WIDTH - (cols * btn_size + (cols - 1) * spacing)) // 2
        start_y = 150
        self.game_manager.level_buttons = []

        for i in range(total_levels):
            row = i // cols
            col = i % cols
            x = start_x + col * (btn_size + spacing)
            y = start_y + row * (btn_size + vertical_spacing)
            level_num = i + 1
            is_unlocked = level_num <= highest
            color = COLORS['primary'] if is_unlocked else COLORS['border']
            rect = QRectF(x, y, btn_size, btn_size)
            painter.setBrush(QBrush(color))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(rect, BUTTON_RADIUS, BUTTON_RADIUS)
            font.setPointSize(FONT_NORMAL)
            painter.setFont(font)
            painter.setPen(QPen(QColor(255, 255, 255)))
            painter.drawText(rect, Qt.AlignCenter, str(level_num))
            if is_unlocked:
                score = self.game_manager.data_manager.get_level_score(level_num)
                stars = self.game_manager.data_manager.get_level_stars(level_num)
                if score > 0:
                    font.setPointSize(FONT_SMALL)
                    painter.setFont(font)
                    painter.setPen(QPen(COLORS['text_light']))
                    painter.drawText(QRectF(x, y + btn_size + 5, btn_size, 20),
                                   Qt.AlignCenter, f"{score}分")
                if stars > 0:
                    star_text = "★" * stars
                    font.setPointSize(FONT_SMALL)
                    painter.setFont(font)
                    painter.setPen(QPen(COLORS['warning']))
                    painter.drawText(QRectF(x, y + btn_size + 22, btn_size, 18),
                                   Qt.AlignCenter, star_text)
                self.game_manager.level_buttons.append((f'level_{level_num}', rect))

        back_rect = self._draw_button(painter, '返回', 50, SCREEN_HEIGHT - 80, 120, 50, COLORS['text_light'])
        self.game_manager.level_buttons.append(('back', back_rect))

    def _draw_pause_overlay(self, painter):
        """绘制暂停界面"""
        painter.fillRect(self.rect(), QColor(0, 0, 0, 150))
        card_width = 400
        card_height = 400
        card_x = (SCREEN_WIDTH - card_width) // 2
        card_y = (SCREEN_HEIGHT - card_height) // 2
        card_rect = QRectF(card_x, card_y, card_width, card_height)
        painter.setBrush(QBrush(COLORS['card_bg']))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(card_rect, CARD_RADIUS, CARD_RADIUS)
        font = QFont(get_font_family(), FONT_TITLE)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QPen(COLORS['primary']))
        painter.drawText(QRectF(card_x, card_y + 40, card_width, 60), Qt.AlignCenter, "暂停")
        self.game_manager.pause_buttons = []
        button_y = card_y + 130
        button_spacing = 65
        resume_rect = self._draw_button(painter, '继续游戏', SCREEN_WIDTH // 2 - 100, button_y, 200, 50, COLORS['success'])
        self.game_manager.pause_buttons.append(('resume', resume_rect))
        restart_rect = self._draw_button(painter, '重新开始', SCREEN_WIDTH // 2 - 100, button_y + button_spacing, 200, 50, COLORS['warning'])
        self.game_manager.pause_buttons.append(('restart', restart_rect))
        menu_rect = self._draw_button(painter, '返回菜单', SCREEN_WIDTH // 2 - 100, button_y + button_spacing * 2, 200, 50, COLORS['danger'])
        self.game_manager.pause_buttons.append(('menu', menu_rect))
        fps_text = 'FPS: 开启' if self.game_manager.show_fps else 'FPS: 关闭'
        fps_color = COLORS['success'] if self.game_manager.show_fps else COLORS['text_light']
        fps_rect = self._draw_button(painter, fps_text, SCREEN_WIDTH // 2 - 100, button_y + button_spacing * 3, 200, 50, fps_color)
        self.game_manager.pause_buttons.append(('toggle_fps', fps_rect))

    def _draw_settings(self, painter):
        """绘制设置界面"""
        card_width = 600
        card_height = 450
        card_x = (SCREEN_WIDTH - card_width) // 2
        card_y = (SCREEN_HEIGHT - card_height) // 2
        card_rect = QRectF(card_x, card_y, card_width, card_height)
        painter.setBrush(QBrush(COLORS['card_bg']))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(card_rect, CARD_RADIUS, CARD_RADIUS)
        font = QFont(get_font_family(), FONT_SUBTITLE)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QPen(COLORS['primary']))
        painter.drawText(QRectF(card_x, card_y + 30, card_width, 50), Qt.AlignCenter, "游戏设置")
        font.setPointSize(FONT_NORMAL)
        font.setBold(False)
        painter.setFont(font)
        sm = self.game_manager.sound_manager
        painter.setPen(QPen(COLORS['text_dark']))
        painter.drawText(QPointF(card_x + 50, card_y + 130), "背景音乐:")
        slider_x = card_x + 200
        slider_width = 300
        slider_rect = QRectF(slider_x, card_y + 115, slider_width, 20)
        painter.setBrush(QBrush(COLORS['border']))
        painter.drawRoundedRect(slider_rect, 10, 10)
        volume_width = int(slider_width * sm.music_volume)
        volume_rect = QRectF(slider_x, card_y + 115, volume_width, 20)
        painter.setBrush(QBrush(COLORS['primary']))
        painter.drawRoundedRect(volume_rect, 10, 10)
        painter.setPen(QPen(COLORS['text_dark']))
        painter.drawText(QPointF(slider_x + slider_width + 20, card_y + 130), f"{int(sm.music_volume * 100)}%")
        painter.drawText(QPointF(card_x + 50, card_y + 200), "音效音量:")
        slider_rect = QRectF(slider_x, card_y + 185, slider_width, 20)
        painter.setBrush(QBrush(COLORS['border']))
        painter.drawRoundedRect(slider_rect, 10, 10)
        volume_width = int(slider_width * sm.sfx_volume)
        volume_rect = QRectF(slider_x, card_y + 185, volume_width, 20)
        painter.setBrush(QBrush(COLORS['success']))
        painter.drawRoundedRect(volume_rect, 10, 10)
        painter.setPen(QPen(COLORS['text_dark']))
        painter.drawText(QPointF(slider_x + slider_width + 20, card_y + 200), f"{int(sm.sfx_volume * 100)}%")
        self.game_manager.settings_buttons = []
        toggle_y = card_y + 260
        music_text = '音乐: 开启' if sm.music_enabled else '音乐: 关闭'
        music_color = COLORS['success'] if sm.music_enabled else COLORS['danger']
        music_rect = self._draw_button(painter, music_text, card_x + 50, toggle_y, 150, 50, music_color)
        self.game_manager.settings_buttons.append(('toggle_music', music_rect))
        sfx_text = '音效: 开启' if sm.sfx_enabled else '音效: 关闭'
        sfx_color = COLORS['success'] if sm.sfx_enabled else COLORS['danger']
        sfx_rect = self._draw_button(painter, sfx_text, card_x + 225, toggle_y, 150, 50, sfx_color)
        self.game_manager.settings_buttons.append(('toggle_sfx', sfx_rect))
        fps_text = 'FPS: 开启' if self.game_manager.show_fps else 'FPS: 关闭'
        fps_color = COLORS['success'] if self.game_manager.show_fps else COLORS['danger']
        fps_rect = self._draw_button(painter, fps_text, card_x + 400, toggle_y, 150, 50, fps_color)
        self.game_manager.settings_buttons.append(('toggle_fps', fps_rect))
        back_rect = self._draw_button(painter, '返回', SCREEN_WIDTH // 2 - 100, card_y + 360, 200, 50, COLORS['primary'])
        self.game_manager.settings_buttons.append(('back', back_rect))

    def _draw_help(self, painter):
        """绘制帮助界面"""
        font = QFont(get_font_family(), FONT_SUBTITLE)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QPen(COLORS['primary']))
        painter.drawText(QRectF(0, 40, SCREEN_WIDTH, 50), Qt.AlignCenter, "游戏帮助")
        help_content = [
            ('基础玩法', '交换相邻元素，使三个或更多相同颜色连成一线'),
            ('', ''),
            ('特殊元素', ''),
            ('炸弹', '2×2方块匹配生成，消除周围3×3区域'),
            ('彩虹', '匹配5个或T/L型生成，消除所有同色元素'),
            ('横向消除', '匹配4个横向元素生成，消除整行'),
            ('纵向消除', '匹配4个纵向元素生成，消除整列'),
            ('', ''),
            ('障碍物', ''),
            ('石头', '不可移动，需相邻匹配3次消除'),
            ('冰块', '阻挡元素，需相邻匹配2次消除'),
        ]
        y = 120
        for title, desc in help_content:
            if not title and not desc:
                y += 20
                continue
            if not desc:
                font.setPointSize(FONT_NORMAL)
                font.setBold(True)
                painter.setFont(font)
                painter.setPen(QPen(COLORS['primary']))
                painter.drawText(QPointF(100, y), title)
                y += 40
            else:
                font.setPointSize(FONT_SMALL)
                font.setBold(False)
                painter.setFont(font)
                painter.setPen(QPen(COLORS['text']))
                painter.drawText(QPointF(120, y), title)
                painter.setPen(QPen(COLORS['text_light']))
                painter.drawText(QPointF(280, y), desc)
                y += 35
        self.game_manager.help_buttons = []
        back_rect = self._draw_button(painter, '返回', SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2,
                                      SCREEN_HEIGHT - 100, BUTTON_WIDTH, BUTTON_HEIGHT, COLORS['secondary'])
        self.game_manager.help_buttons.append(('back', back_rect))

    def _draw_button(self, painter, text, x, y, width, height, color):
        """绘制按钮并返回区域"""
        rect = QRectF(x, y, width, height)
        shadow_rect = QRectF(x + 3, y + 3, width, height)
        painter.setBrush(QBrush(QColor(0, 0, 0, 50)))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(shadow_rect, BUTTON_RADIUS, BUTTON_RADIUS)
        painter.setBrush(QBrush(color))
        painter.drawRoundedRect(rect, BUTTON_RADIUS, BUTTON_RADIUS)
        font = QFont(get_font_family(), FONT_NORMAL)
        painter.setFont(font)
        painter.setPen(QPen(QColor(255, 255, 255)))
        painter.drawText(rect, Qt.AlignCenter, text)
        return rect

    def _draw_fps(self, painter):
        """绘制FPS"""
        fps = self.game_manager.fps
        bg_rect = QRectF(5, 5, 80, 25)
        painter.setBrush(QBrush(QColor(0, 0, 0, 128)))
        painter.setPen(Qt.NoPen)
        painter.drawRect(bg_rect)
        font = QFont("Arial", 12)
        painter.setFont(font)
        painter.setPen(QPen(QColor(255, 255, 0)))
        painter.drawText(QPointF(10, 22), f"FPS: {fps:.1f}")

    def mousePressEvent(self, event):
        """处理鼠标点击"""
        if event.button() == Qt.LeftButton:
            x = int(event.pos().x())
            y = int(event.pos().y())
            self.handle_click(x, y)
