# -*- coding: utf-8 -*-
"""
游戏管理器模块
负责游戏状态、事件分发与流程控制
"""
import time
import random
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPointF

from config import SCREEN_WIDTH, SCREEN_HEIGHT, CELL_SIZE, ELEMENT_COLORS_RGB
from game_engine import GameEngine
from level_manager import LevelManager
from sound_manager import SoundManager
from data_manager import DataManager
from animation_manager import AnimationManager, SwapAnimation, FailedSwapAnimation, DropAnimation
from elements import BasicElement


class GameManager:
    """游戏管理器"""

    def __init__(self):
        self.level_manager = LevelManager()
        self.sound_manager = SoundManager()
        self.data_manager = DataManager()
        self.animation_manager = AnimationManager()
        self.state = 'menu'
        self.current_level = 1
        self.game_engine = None
        self.result_data = None
        self.selected_pos = None
        self.is_processing = False
        self.processing_step = None
        self.is_manual_match = False
        self.move_start_time = None
        self.time_limit = None
        self.menu_buttons = []
        self.level_buttons = []
        self.game_buttons = []
        self.result_buttons = []
        self.pause_buttons = []
        self.settings_buttons = []
        self.help_buttons = []
        self.show_fps = self.data_manager.get_setting('show_fps', False)
        self.fps = 60.0
        self.last_time = time.time()
        self.frame_count = 0
        self.sound_manager.play_music('assets/sounds/background_music.wav')

    def handle_click(self, x, y):
        """处理点击事件"""
        point = QPointF(x, y)
        if self.state == 'menu':
            for btn_id, rect in self.menu_buttons:
                if rect.contains(point):
                    self.sound_manager.play_sound('button')
                    if btn_id == 'start':
                        highest = self.data_manager.get_highest_level()
                        total = self.level_manager.get_total_levels()
                        start_level = 1 if highest > total else highest
                        self._start_game(start_level)
                    elif btn_id == 'select_level':
                        self.state = 'level_select'
                    elif btn_id == 'settings':
                        self.state = 'settings'
                    elif btn_id == 'help':
                        self.state = 'help'
                    elif btn_id == 'quit':
                        QApplication.quit()
                    return
        elif self.state == 'level_select':
            for btn_id, rect in self.level_buttons:
                if rect.contains(point):
                    self.sound_manager.play_sound('button')
                    if btn_id == 'back':
                        self.state = 'menu'
                    elif btn_id.startswith('level_'):
                        level_num = int(btn_id.split('_')[1])
                        self._start_game(level_num)
                    return
        elif self.state == 'game':
            if self.is_processing:
                return
            for btn_id, rect in self.game_buttons:
                if rect.contains(point):
                    self.sound_manager.play_sound('button')
                    if btn_id == 'pause':
                        self.state = 'pause'
                    elif btn_id == 'hint':
                        self._show_hint()
                    return
            grid_pos = self._get_grid_position(x, y)
            if grid_pos:
                self._handle_grid_click(grid_pos)
        elif self.state == 'result':
            for btn_id, rect in self.result_buttons:
                if rect.contains(point):
                    self.sound_manager.play_sound('button')
                    if btn_id == 'next_level':
                        total = self.level_manager.get_total_levels()
                        next_level = self.current_level + 1
                        if next_level <= total:
                            self._start_game(next_level)
                        else:
                            self.state = 'menu'
                    elif btn_id == 'retry':
                        self._start_game(self.current_level)
                    elif btn_id == 'menu':
                        self.state = 'menu'
                    return
        elif self.state == 'pause':
            for btn_id, rect in self.pause_buttons:
                if rect.contains(point):
                    self.sound_manager.play_sound('button')
                    if btn_id == 'resume':
                        self.state = 'game'
                        if self.time_limit:
                            self.move_start_time = time.time()
                    elif btn_id == 'restart':
                        self._start_game(self.current_level)
                    elif btn_id == 'menu':
                        self.state = 'menu'
                    elif btn_id == 'toggle_fps':
                        self.show_fps = not self.show_fps
                        self.data_manager.set_setting('show_fps', self.show_fps)
                    return
        elif self.state == 'settings':
            for btn_id, rect in self.settings_buttons:
                if rect.contains(point):
                    self.sound_manager.play_sound('button')
                    if btn_id == 'back':
                        self.state = 'menu'
                    elif btn_id == 'toggle_music':
                        self.sound_manager.toggle_music()
                        self.data_manager.set_setting('music_enabled', self.sound_manager.music_enabled)
                    elif btn_id == 'toggle_sfx':
                        self.sound_manager.toggle_sfx()
                        self.data_manager.set_setting('sfx_enabled', self.sound_manager.sfx_enabled)
                    elif btn_id == 'toggle_fps':
                        self.show_fps = not self.show_fps
                        self.data_manager.set_setting('show_fps', self.show_fps)
                    return
        elif self.state == 'help':
            for btn_id, rect in self.help_buttons:
                if rect.contains(point):
                    self.sound_manager.play_sound('button')
                    if btn_id == 'back':
                        self.state = 'menu'
                    return

    def _get_grid_position(self, mouse_x, mouse_y):
        """将鼠标位置转换为网格坐标"""
        if not self.game_engine:
            return None
        grid_width = self.game_engine.grid_cols * CELL_SIZE
        grid_height = self.game_engine.grid_rows * CELL_SIZE
        grid_x = (SCREEN_WIDTH - grid_width) // 2
        grid_y = (SCREEN_HEIGHT - grid_height) // 2 + 20
        if grid_x <= mouse_x < grid_x + grid_width and grid_y <= mouse_y < grid_y + grid_height:
            col = (mouse_x - grid_x) // CELL_SIZE
            row = (mouse_y - grid_y) // CELL_SIZE
            return (row, col)
        return None

    def _handle_grid_click(self, grid_pos):
        """处理网格点击"""
        if self.animation_manager.is_animating():
            return
        row, col = grid_pos
        element = self.game_engine.grid[row][col]
        if not element or not element.can_move():
            return
        if self.selected_pos is None:
            self.selected_pos = grid_pos
            self.game_engine.selected_element = grid_pos
            self.sound_manager.play_sound('button')
        else:
            if self.selected_pos == grid_pos:
                self.selected_pos = None
                self.game_engine.selected_element = None
            else:
                r1, c1 = self.selected_pos
                r2, c2 = grid_pos
                if abs(r1 - r2) + abs(c1 - c2) == 1:
                    elem1 = self.game_engine.grid[r1][c1]
                    elem2 = self.game_engine.grid[r2][c2]
                    if elem1 and elem2 and elem1.can_move() and elem2.can_move():
                        orig_pos1, orig_pos2 = (r1, c1), (r2, c2)
                        self.game_engine.grid[r1][c1], self.game_engine.grid[r2][c2] = elem2, elem1
                        matches = self.game_engine.find_matches()
                        if matches:
                            self.sound_manager.play_sound('swap')
                            swap_anim = SwapAnimation(elem1, elem2, orig_pos1, orig_pos2, CELL_SIZE)
                            self.animation_manager.add_animation(swap_anim)
                            elem1.x, elem1.y = c2, r2
                            elem2.x, elem2.y = c1, r1
                            self.is_processing = True
                            self.processing_step = None
                            self.is_manual_match = True
                            self.selected_pos = None
                            self.game_engine.selected_element = None
                            self.game_engine.hint_positions = []
                            if self.time_limit:
                                self.move_start_time = time.time()
                            self.game_engine.moves_left -= 1
                        else:
                            self.game_engine.grid[r1][c1], self.game_engine.grid[r2][c2] = elem1, elem2
                            swap_anim = FailedSwapAnimation(elem1, elem2, orig_pos1, orig_pos2, CELL_SIZE)
                            self.animation_manager.add_animation(swap_anim)
                            self.selected_pos = None
                            self.game_engine.selected_element = None
                else:
                    self.selected_pos = grid_pos
                    self.game_engine.selected_element = grid_pos

    def update(self, dt):
        """更新游戏状态"""
        self.frame_count += 1
        current_time = time.time()
        if current_time - self.last_time >= 1.0:
            self.fps = self.frame_count / (current_time - self.last_time)
            self.frame_count = 0
            self.last_time = current_time
        self.animation_manager.update(dt)
        if self.state == 'game' and self.game_engine:
            if self.animation_manager.is_animating():
                return
            if self.is_processing:
                self._process_game_step()
            if (self.time_limit and self.move_start_time and
                    not self.is_processing and not self.animation_manager.is_animating()):
                if time.time() - self.move_start_time >= self.time_limit:
                    result = self.game_engine.check_game_over(time_expired=True)
                    if result:
                        self._end_game(result)

    def _process_game_step(self):
        """处理游戏消除流程"""
        if self.processing_step is None:
            matches = self.game_engine.find_matches()
            if matches:
                self.sound_manager.play_sound('match')
                self.game_engine.remove_matches(matches, self.is_manual_match)
                self.is_manual_match = False
                for match in matches:
                    for row, col in match['positions']:
                        grid_width = self.game_engine.grid_cols * CELL_SIZE
                        grid_height = self.game_engine.grid_rows * CELL_SIZE
                        grid_x = (SCREEN_WIDTH - grid_width) // 2
                        grid_y = (SCREEN_HEIGHT - grid_height) // 2 + 20
                        screen_x = grid_x + col * CELL_SIZE + CELL_SIZE // 2
                        screen_y = grid_y + row * CELL_SIZE + CELL_SIZE // 2
                        color = ELEMENT_COLORS_RGB.get(match['color'], (255, 255, 255))
                        self.animation_manager.particle_system.emit_match(screen_x, screen_y, color)
                if self.game_engine.combo_count > 1:
                    center_x, center_y = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
                    self.animation_manager.particle_system.emit_combo(center_x, center_y, self.game_engine.combo_count)
                    self.animation_manager.add_combo_text(center_x, center_y - 50, self.game_engine.combo_count)
                self.processing_step = 'drop'
            elif self._has_empty_cells():
                # 有空格但没有匹配，继续填充
                self.processing_step = 'drop'
            else:
                # 无匹配且格子已满，放行玩家操作
                self.is_processing = False
                self.processing_step = None
                self.game_engine.combo_count = 0
                self.game_engine.newly_created_special = []
                if self.time_limit:
                    self.move_start_time = time.time()
                result = self.game_engine.check_game_over()
                if result:
                    self._end_game(result)
        elif self.processing_step == 'drop':
            if self._check_and_animate_drops():
                return
            self.processing_step = 'diag_fill'
        elif self.processing_step == 'diag_fill':
            if self._check_and_animate_diag_fills():
                self.processing_step = 'drop'
                return
            self.processing_step = 'new_elements'
        elif self.processing_step == 'new_elements':
            if self._check_and_animate_new_elements():
                self.processing_step = 'drop'
                return
            # 兜底：仍有空格（被障碍物四面围住）直接填入新元素
            if self._has_empty_cells():
                self._force_fill_empty_cells()
                self.processing_step = 'drop'
            else:
                self.processing_step = None

    def _check_and_animate_drops(self):
        """检查并创建下落动画"""
        has_drops = False
        for col in range(self.game_engine.grid_cols):
            for read_row in range(self.game_engine.grid_rows - 1, -1, -1):
                elem = self.game_engine.grid[read_row][col]
                if elem and elem.can_move():
                    target_row = read_row
                    for check_row in range(read_row + 1, self.game_engine.grid_rows):
                        check_elem = self.game_engine.grid[check_row][col]
                        if check_elem is None:
                            target_row = check_row
                        elif check_elem and not check_elem.can_move():
                            break
                        else:
                            break
                    if target_row != read_row:
                        write_row = read_row + 1
                        self.game_engine.grid[write_row][col] = elem
                        self.game_engine.grid[read_row][col] = None
                        elem.x, elem.y = col, write_row
                        elem.animation_offset_y = -CELL_SIZE
                        drop_anim = DropAnimation(elem, read_row, write_row, CELL_SIZE)
                        self.animation_manager.add_animation(drop_anim)
                        has_drops = True
        return has_drops

    def _check_and_animate_diag_fills(self):
        """斜向填充：从斜上方（row-1, col±1）把元素移入空格，防止震荡"""
        for row in range(self.game_engine.grid_rows - 1, -1, -1):
            for col in range(self.game_engine.grid_cols):
                if self.game_engine.grid[row][col] is not None:
                    continue
                if row == 0:
                    continue
                # 只从上一行的左右列取元素（斜上方），避免同行横移震荡
                directions = [-1, 1]
                random.shuffle(directions)
                for dc in directions:
                    src_col = col + dc
                    if not (0 <= src_col < self.game_engine.grid_cols):
                        continue
                    src_elem = self.game_engine.grid[row - 1][src_col]
                    if src_elem and src_elem.can_move():
                        self.game_engine.grid[row][col] = src_elem
                        self.game_engine.grid[row - 1][src_col] = None
                        src_elem.x, src_elem.y = col, row
                        src_elem.animation_offset_x = (src_col - col) * CELL_SIZE
                        src_elem.animation_offset_y = -CELL_SIZE
                        drop_anim = DropAnimation(src_elem, row - 1, row, CELL_SIZE)
                        drop_anim.start_x = src_col
                        drop_anim.end_x = col
                        self.animation_manager.add_animation(drop_anim)
                        return True  # 一次只填一格，回到 drop 继续重力
        return False

    def _check_and_animate_new_elements(self):
        """检查并生成新元素"""
        has_new_elements = False
        for col in range(self.game_engine.grid_cols):
            first_non_empty = -1
            for row in range(self.game_engine.grid_rows):
                if self.game_engine.grid[row][col] is not None:
                    first_non_empty = row
                    break
            if first_non_empty == -1:
                for row in range(self.game_engine.grid_rows):
                    color = self.game_engine._get_safe_color_for_new(row, col)
                    new_elem = BasicElement(color, col, row)
                    self.game_engine.grid[row][col] = new_elem
                    start_row = -(self.game_engine.grid_rows - row)
                    new_elem.animation_offset_y = (row - start_row) * -CELL_SIZE
                    drop_anim = DropAnimation(new_elem, start_row, row, CELL_SIZE)
                    self.animation_manager.add_animation(drop_anim)
                    has_new_elements = True
            elif first_non_empty > 0:
                for row in range(first_non_empty):
                    color = self.game_engine._get_safe_color_for_new(row, col)
                    new_elem = BasicElement(color, col, row)
                    self.game_engine.grid[row][col] = new_elem
                    start_row = -(first_non_empty - row)
                    new_elem.animation_offset_y = (row - start_row) * -CELL_SIZE
                    drop_anim = DropAnimation(new_elem, start_row, row, CELL_SIZE)
                    self.animation_manager.add_animation(drop_anim)
                    has_new_elements = True
        return has_new_elements

    def _has_empty_cells(self):
        """检查格子里是否有空格"""
        for row in range(self.game_engine.grid_rows):
            for col in range(self.game_engine.grid_cols):
                if self.game_engine.grid[row][col] is None:
                    return True
        return False

    def _force_fill_empty_cells(self):
        """兜底：把无法通过重力或斜填补到的空格直接填入新元素"""
        for row in range(self.game_engine.grid_rows):
            for col in range(self.game_engine.grid_cols):
                if self.game_engine.grid[row][col] is None:
                    color = self.game_engine._get_safe_color_for_new(row, col)
                    new_elem = BasicElement(color, col, row)
                    new_elem.animation_offset_y = -CELL_SIZE
                    self.game_engine.grid[row][col] = new_elem
                    drop_anim = DropAnimation(new_elem, row - 1, row, CELL_SIZE)
                    self.animation_manager.add_animation(drop_anim)

    def _start_game(self, level):
        """开始游戏"""
        total_levels = self.level_manager.get_total_levels()
        level = max(1, min(level, total_levels))
        self.current_level = level
        level_config = self.level_manager.get_level_config(level)
        if not level_config:
            return
        self.game_engine = GameEngine(level_config)
        self.game_engine.initialize_grid()
        self.selected_pos = None
        self.is_processing = False
        self.processing_step = None
        self.state = 'game'
        self.animation_manager.clear()
        self.time_limit = level_config.get('time_limit')
        self.move_start_time = time.time() if self.time_limit else None

    def _end_game(self, result_type):
        """结束游戏"""
        score = self.game_engine.score
        target_score = self.game_engine.target_score
        stars = 0
        if result_type == 'win':
            if score >= target_score * 2:
                stars = 3
            elif score >= target_score * 1.5:
                stars = 2
            else:
                stars = 1
            self.data_manager.set_level_score(self.current_level, score)
            self.data_manager.set_level_stars(self.current_level, stars)
            self.data_manager.set_highest_level(min(self.current_level + 1, self.level_manager.get_total_levels()))
            self.sound_manager.play_sound('win')
        else:
            self.sound_manager.play_sound('lose')
        # 记录所有游戏结果到历史（包括胜利和失败）
        self.data_manager.add_level_history(self.current_level, score, result_type, stars)
        self.result_data = {'type': result_type, 'score': score, 'target_score': target_score,
                           'level': self.current_level, 'stars': stars}
        self.state = 'result'

    def _show_hint(self):
        """显示提示"""
        if not self.game_engine:
            return
        for row in range(self.game_engine.grid_rows):
            for col in range(self.game_engine.grid_cols):
                if col < self.game_engine.grid_cols - 1:
                    if self.game_engine._would_create_match(row, col, row, col + 1):
                        self.game_engine.hint_positions = [(row, col), (row, col + 1)]
                        return
                if row < self.game_engine.grid_rows - 1:
                    if self.game_engine._would_create_match(row, col, row + 1, col):
                        self.game_engine.hint_positions = [(row, col), (row + 1, col)]
                        return
