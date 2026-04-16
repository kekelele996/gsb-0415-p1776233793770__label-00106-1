"""
关卡管理器单元测试
测试关卡配置加载和管理功能
"""
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from level_manager import LevelManager


class TestLevelManager(unittest.TestCase):
    """测试关卡管理器"""
    
    def setUp(self):
        """测试前准备"""
        self.manager = LevelManager()
    
    def test_load_levels(self):
        """测试关卡加载"""
        levels = self.manager.load_levels()
        self.assertIsNotNone(levels)
        self.assertEqual(len(levels), 10)
    
    def test_get_level_config(self):
        """测试获取关卡配置"""
        config = self.manager.get_level_config(1)
        self.assertIsNotNone(config)
        self.assertEqual(config['level'], 1)
        self.assertIn('grid_size', config)
        self.assertIn('target_score', config)
        self.assertIn('max_moves', config)
    
    def test_invalid_level(self):
        """测试无效关卡"""
        config = self.manager.get_level_config(999)
        self.assertIsNone(config)
    
    def test_grid_size_progression(self):
        """测试网格大小递增"""
        size_1 = self.manager.get_grid_size(1)
        size_5 = self.manager.get_grid_size(5)
        size_10 = self.manager.get_grid_size(10)
        
        self.assertEqual(size_1, (6, 6))
        self.assertEqual(size_5, (8, 8))
        self.assertEqual(size_10, (10, 10))
    
    def test_difficulty_progression(self):
        """测试难度递增"""
        # 测试颜色数量递增
        colors_1 = self.manager.get_color_count(1)
        colors_10 = self.manager.get_color_count(10)
        self.assertLess(colors_1, colors_10)
        
        # 测试目标分数递增
        score_1 = self.manager.get_target_score(1)
        score_10 = self.manager.get_target_score(10)
        self.assertLess(score_1, score_10)
    
    def test_obstacles_in_advanced_levels(self):
        """测试高级关卡包含障碍物"""
        # 关卡1-2不应有障碍物
        obstacles_1 = self.manager.get_obstacles(1)
        self.assertEqual(len(obstacles_1), 0)
        
        # 关卡5+应有障碍物
        obstacles_5 = self.manager.get_obstacles(5)
        self.assertGreater(len(obstacles_5), 0)
    
    def test_chain_obstacles_in_level_9_10(self):
        """测试关卡9-10包含锁链障碍物"""
        obstacles_9 = self.manager.get_obstacles(9)
        obstacles_10 = self.manager.get_obstacles(10)
        
        # 验证包含锁链
        self.assertIn('chain', obstacles_9)
        self.assertIn('chain', obstacles_10)
        
        # 验证锁链数量
        chain_count_9 = obstacles_9.count('chain')
        chain_count_10 = obstacles_10.count('chain')
        
        self.assertGreaterEqual(chain_count_9, 4)
        self.assertGreaterEqual(chain_count_10, 6)
    
    def test_special_elements_progression(self):
        """测试特殊元素递增"""
        # 关卡1-4不应有特殊元素
        special_1 = self.manager.get_special_elements(1)
        self.assertEqual(len(special_1), 0)
        
        # 关卡5+应有特殊元素
        special_5 = self.manager.get_special_elements(5)
        self.assertGreater(len(special_5), 0)
        
        # 关卡7+应有所有特殊元素
        special_7 = self.manager.get_special_elements(7)
        self.assertIn('bomb', special_7)
        self.assertIn('rainbow', special_7)
        self.assertIn('row_clear', special_7)
        self.assertIn('column_clear', special_7)
    
    def test_time_limit_in_expert_levels(self):
        """测试专家关卡有时间限制"""
        # 关卡1-8无时间限制
        time_1 = self.manager.get_time_limit(1)
        self.assertIsNone(time_1)
        
        # 关卡9-10有时间限制
        time_9 = self.manager.get_time_limit(9)
        time_10 = self.manager.get_time_limit(10)
        self.assertIsNotNone(time_9)
        self.assertIsNotNone(time_10)
        self.assertEqual(time_9, 10)
        self.assertEqual(time_10, 10)
    
    def test_total_levels(self):
        """测试总关卡数"""
        total = self.manager.get_total_levels()
        self.assertEqual(total, 10)


if __name__ == '__main__':
    unittest.main()
