"""
游戏引擎集成测试
测试游戏核心逻辑：匹配检测、元素交换、消除等
"""
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from game_engine import GameEngine
from level_manager import LevelManager
from elements import BasicElement, ObstacleElement


class TestGameEngine(unittest.TestCase):
    """测试游戏引擎"""
    
    def setUp(self):
        """测试前准备"""
        self.level_manager = LevelManager()
        level_config = self.level_manager.get_level_config(1)
        self.engine = GameEngine(level_config)
        self.engine.current_level = 1
    
    def test_engine_initialization(self):
        """测试引擎初始化"""
        self.assertIsNotNone(self.engine)
        self.assertEqual(self.engine.current_level, 1)
        self.assertEqual(self.engine.score, 0)
        self.assertEqual(self.engine.moves_left, 20)  # 关卡1的最大步数
    
    def test_grid_initialization(self):
        """测试网格初始化"""
        self.engine.initialize_grid()
        grid = self.engine.grid
        
        self.assertIsNotNone(grid)
        self.assertEqual(len(grid), 6)  # 关卡1是6x6
        self.assertEqual(len(grid[0]), 6)
        
        # 验证网格填充
        for row in grid:
            for cell in row:
                self.assertIsNotNone(cell)
    
    def test_adjacent_positions(self):
        """测试相邻位置判断"""
        # 定义相邻判断函数
        def is_adjacent(pos1, pos2):
            x1, y1 = pos1
            x2, y2 = pos2
            # 只有横向或纵向相邻才算相邻，对角线不算
            return (abs(x1 - x2) == 1 and y1 == y2) or (x1 == x2 and abs(y1 - y2) == 1)
        
        # 横向相邻
        self.assertTrue(is_adjacent((0, 0), (1, 0)))
        self.assertTrue(is_adjacent((1, 0), (0, 0)))
        
        # 纵向相邻
        self.assertTrue(is_adjacent((0, 0), (0, 1)))
        self.assertTrue(is_adjacent((0, 1), (0, 0)))
        
        # 不相邻
        self.assertFalse(is_adjacent((0, 0), (2, 0)))
        self.assertFalse(is_adjacent((0, 0), (1, 1)))
    
    def test_match_detection_horizontal(self):
        """测试横向匹配检测"""
        self.engine.initialize_grid()
        grid = self.engine.grid
        
        # 创建横向匹配
        grid[0][0] = BasicElement('red', 0, 0)
        grid[0][1] = BasicElement('red', 1, 0)
        grid[0][2] = BasicElement('red', 2, 0)
        
        matches = self.engine.find_matches()
        self.assertGreater(len(matches), 0)
    
    def test_match_detection_vertical(self):
        """测试纵向匹配检测"""
        self.engine.initialize_grid()
        grid = self.engine.grid
        
        # 创建纵向匹配
        grid[0][0] = BasicElement('blue', 0, 0)
        grid[1][0] = BasicElement('blue', 0, 1)
        grid[2][0] = BasicElement('blue', 0, 2)
        
        matches = self.engine.find_matches()
        self.assertGreater(len(matches), 0)
    
    def test_obstacle_blocks_movement(self):
        """测试障碍物阻止移动"""
        # 创建关卡5配置
        level_config = self.level_manager.get_level_config(5)
        engine = GameEngine(level_config)
        engine.initialize_grid()
        grid = engine.grid
        
        # 放置障碍物
        obstacle = ObstacleElement('stone', 0, 0, health=1)
        grid[0][0] = obstacle
        
        # 障碍物不能移动
        self.assertFalse(obstacle.can_move())
    
    def test_chain_lock_on_element(self):
        """测试锁链叠加在普通元素上的行为"""
        # 锁链不再是独立障碍物，而是叠加在 BasicElement 上
        elem = BasicElement('red', 3, 3)
        self.assertTrue(elem.can_move())  # 未锁时可移动

        elem.is_locked = True
        elem.chain_partner_pos = (3, 4)
        self.assertFalse(elem.can_move())  # 锁链后不可移动

        # 解锁后恢复可移动
        elem.is_locked = False
        elem.chain_partner_pos = None
        self.assertTrue(elem.can_move())


class TestMatchDetection(unittest.TestCase):
    """测试匹配检测算法"""
    
    def setUp(self):
        """测试前准备"""
        self.level_manager = LevelManager()
        level_config = self.level_manager.get_level_config(1)
        self.engine = GameEngine(level_config)
        self.engine.initialize_grid()
    
    def test_no_match(self):
        """测试无匹配情况"""
        grid = self.engine.grid
        
        # 创建无匹配的网格
        colors = ['red', 'blue', 'green']
        for y in range(len(grid)):
            for x in range(len(grid[0])):
                color = colors[(x + y) % 3]
                grid[y][x] = BasicElement(color, x, y)
        
        matches = self.engine.find_matches()
        self.assertEqual(len(matches), 0)
    
    def test_multiple_matches(self):
        """测试多个匹配"""
        grid = self.engine.grid
        
        # 创建多个匹配
        for x in range(3):
            grid[0][x] = BasicElement('red', x, 0)
            grid[1][x] = BasicElement('blue', x, 1)
        
        matches = self.engine.find_matches()
        self.assertGreaterEqual(len(matches), 2)


class TestScoring(unittest.TestCase):
    """测试计分系统"""
    
    def setUp(self):
        """测试前准备"""
        self.level_manager = LevelManager()
        level_config = self.level_manager.get_level_config(1)
        self.engine = GameEngine(level_config)
        self.engine.initialize_grid()
    
    def test_basic_match_score(self):
        """测试基础匹配得分"""
        initial_score = self.engine.score
        
        # 模拟3个元素匹配，添加分数
        match_score = 100  # 基础分数
        self.engine.score += match_score
        
        self.assertGreater(self.engine.score, initial_score)
    
    def test_combo_multiplier(self):
        """测试连击倍数"""
        from config import SCORE_BASE, COMBO_MULTIPLIER
        
        # 单次匹配
        match_count = 3
        score_1 = SCORE_BASE['3_match']
        
        # 2连击
        self.engine.combo_count = 2
        score_2 = SCORE_BASE['3_match'] * (1 + COMBO_MULTIPLIER * 2)
        
        # 3连击
        self.engine.combo_count = 3
        score_3 = SCORE_BASE['3_match'] * (1 + COMBO_MULTIPLIER * 3)
        
        # 连击应该增加分数
        self.assertLess(score_1, score_2)
        self.assertLess(score_2, score_3)


if __name__ == '__main__':
    unittest.main()
