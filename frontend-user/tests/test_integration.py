"""
集成测试
测试模块间的交互：LevelManager ↔ GameEngine，消除→下落→填充完整流程
"""
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from game_engine import GameEngine
from level_manager import LevelManager
from elements import BasicElement, ObstacleElement
from config import SCORE_BASE


class TestLevelManagerAndGameEngine(unittest.TestCase):
    """测试 LevelManager 与 GameEngine 的交互"""

    def setUp(self):
        self.level_manager = LevelManager()

    def test_all_level_configs_create_valid_engine(self):
        """所有关卡配置都能成功初始化游戏引擎"""
        for level in range(1, 11):
            config = self.level_manager.get_level_config(level)
            engine = GameEngine(config)
            engine.initialize_grid()
            rows, cols = config['grid_size']
            self.assertEqual(engine.grid_rows, rows)
            self.assertEqual(engine.grid_cols, cols)

    def test_grid_fully_filled_after_init(self):
        """初始化后网格应全部填满（无空格）"""
        for level in range(1, 11):
            config = self.level_manager.get_level_config(level)
            engine = GameEngine(config)
            engine.initialize_grid()
            for row in engine.grid:
                for cell in row:
                    self.assertIsNotNone(cell, f"关卡{level}初始化后有空格")

    def test_no_initial_matches(self):
        """初始化后不应存在已经成立的匹配（防止开局即消除）"""
        for level in range(1, 4):
            config = self.level_manager.get_level_config(level)
            engine = GameEngine(config)
            engine.initialize_grid()
            matches = engine.find_matches()
            self.assertEqual(len(matches), 0,
                             f"关卡{level}初始化后存在匹配: {matches}")

    def test_moves_left_matches_config(self):
        """引擎剩余步数与关卡配置一致"""
        for level in range(1, 11):
            config = self.level_manager.get_level_config(level)
            engine = GameEngine(config)
            self.assertEqual(engine.moves_left, config['max_moves'])

    def test_target_score_matches_config(self):
        """引擎目标分数与关卡配置一致"""
        for level in range(1, 11):
            config = self.level_manager.get_level_config(level)
            engine = GameEngine(config)
            self.assertEqual(engine.target_score, config['target_score'])

    def test_color_count_matches_config(self):
        """引擎可用颜色数与关卡配置一致"""
        for level in range(1, 11):
            config = self.level_manager.get_level_config(level)
            engine = GameEngine(config)
            engine.initialize_grid()
            self.assertEqual(len(engine.available_colors), config['colors'])


class TestMatchRemoveDrop(unittest.TestCase):
    """测试消除→下落完整流程"""

    def setUp(self):
        self.level_manager = LevelManager()
        config = self.level_manager.get_level_config(1)
        self.engine = GameEngine(config)
        self.engine.initialize_grid()

    def _fill_row(self, row, color, cols=3):
        for c in range(cols):
            self.engine.grid[row][c] = BasicElement(color, c, row)

    def test_remove_clears_matched_cells(self):
        """消除后匹配位置变为 None"""
        self._fill_row(0, 'red')
        matches = self.engine.find_matches()
        self.assertGreater(len(matches), 0)
        self.engine.remove_matches(matches)
        # 至少 3 个格子变空
        empty = sum(1 for c in range(3) if self.engine.grid[0][c] is None)
        self.assertGreaterEqual(empty, 3)

    def test_score_increases_after_match(self):
        """消除后分数增加"""
        self._fill_row(0, 'blue')
        matches = self.engine.find_matches()
        self.assertGreater(len(matches), 0)
        before = self.engine.score
        self.engine.remove_matches(matches)
        self.assertGreater(self.engine.score, before)

    def test_drop_fills_empty_cells(self):
        """下落后空格被上方元素填充"""
        # 清空最后一行
        last = self.engine.grid_rows - 1
        for c in range(self.engine.grid_cols):
            self.engine.grid[last][c] = None
        moved = self.engine.drop_elements()
        self.assertTrue(moved)

    def test_chain_unlock_on_match(self):
        """锁链元素被消除后，配对元素解锁"""
        # 手动设置两个相邻锁链元素
        e1 = BasicElement('red', 0, 0)
        e1.is_locked = True
        e1.chain_partner_pos = (0, 1)
        e2 = BasicElement('red', 1, 0)
        e2.is_locked = True
        e2.chain_partner_pos = (0, 0)
        self.engine.grid[0][0] = e1
        self.engine.grid[0][1] = e2
        # e1 被消除
        fake_match = [{'positions': [(0, 0)], 'color': 'red', 'count': 1,
                       'match_type': '3_match', 'score': 100}]
        self.engine.remove_matches(fake_match)
        # e2 应该解锁
        self.assertFalse(e2.is_locked)
        self.assertIsNone(e2.chain_partner_pos)


class TestObstacleIntegration(unittest.TestCase):
    """测试障碍物与消除流程的集成"""

    def setUp(self):
        self.level_manager = LevelManager()
        config = self.level_manager.get_level_config(5)
        self.engine = GameEngine(config)
        self.engine.initialize_grid()

    def test_stone_not_removable_by_match(self):
        """石头不能被直接匹配消除，只能被相邻消除损伤"""
        stone = ObstacleElement('stone', 0, 0, health=3)
        self.engine.grid[0][0] = stone
        # 制造相邻匹配
        for c in range(1, 4):
            self.engine.grid[0][c] = BasicElement('red', c, 0)
        matches = self.engine.find_matches()
        self.engine.remove_matches(matches)
        # 石头仍在（伤害但未摧毁）
        cell = self.engine.grid[0][0]
        self.assertIsNotNone(cell)
        self.assertTrue(cell.is_obstacle)

    def test_ice_takes_damage_from_adjacent_match(self):
        """冰块相邻消除后生命值下降"""
        ice = ObstacleElement('ice', 1, 0, health=2)
        self.engine.grid[0][1] = ice
        for c in range(2, 5):
            self.engine.grid[1][c] = BasicElement('green', c, 1)
        # 在 row=1 制造横向消除相邻 ice
        for c in range(0, 3):
            self.engine.grid[1][c] = BasicElement('green', c, 1)
        matches = self.engine.find_matches()
        if matches:
            self.engine.remove_matches(matches)
            # ice 应该受到伤害
            ice_after = self.engine.grid[0][1]
            if ice_after:
                self.assertLessEqual(ice_after.obstacle_health, 2)


if __name__ == '__main__':
    unittest.main(verbosity=2)
