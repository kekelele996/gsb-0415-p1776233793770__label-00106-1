"""
性能测试
测试游戏在不同场景下的性能表现
"""
import unittest
import sys
import os
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from game_engine import GameEngine
from level_manager import LevelManager
from elements import BasicElement


class TestPerformance(unittest.TestCase):
    """性能测试"""
    
    def setUp(self):
        """测试前准备"""
        self.level_manager = LevelManager()
    
    def test_grid_initialization_performance(self):
        """测试网格初始化性能"""
        start_time = time.time()
        
        for level in range(1, 11):
            level_config = self.level_manager.get_level_config(level)
            engine = GameEngine(level_config)
            engine.initialize_grid()
        
        end_time = time.time()
        elapsed = end_time - start_time
        
        # 所有关卡初始化应在1秒内完成
        self.assertLess(elapsed, 1.0, 
                       f"网格初始化耗时 {elapsed:.3f}秒，超过1秒限制")
    
    def test_match_detection_performance(self):
        """测试匹配检测性能"""
        level_config = self.level_manager.get_level_config(10)
        engine = GameEngine(level_config)
        engine.initialize_grid()
        
        start_time = time.time()
        
        # 执行100次匹配检测
        for _ in range(100):
            engine.find_matches()
        
        end_time = time.time()
        elapsed = end_time - start_time
        
        # 100次匹配检测应在0.5秒内完成
        self.assertLess(elapsed, 0.5,
                       f"100次匹配检测耗时 {elapsed:.3f}秒，超过0.5秒限制")
    
    def test_large_grid_performance(self):
        """测试大网格性能"""
        level_config = self.level_manager.get_level_config(10)
        engine = GameEngine(level_config)
        engine.initialize_grid()
        grid = engine.grid
        
        start_time = time.time()
        
        # 模拟100次网格操作
        for _ in range(100):
            # 遍历整个网格
            for row in grid:
                for cell in row:
                    if cell and hasattr(cell, 'color'):
                        _ = cell.color
        
        end_time = time.time()
        elapsed = end_time - start_time
        
        # 100次网格遍历应在0.1秒内完成
        self.assertLess(elapsed, 0.1,
                       f"100次网格遍历耗时 {elapsed:.3f}秒，超过0.1秒限制")
    
    def test_obstacle_processing_performance(self):
        """测试障碍物处理性能"""
        level_config = self.level_manager.get_level_config(10)
        engine = GameEngine(level_config)
        engine.initialize_grid()
        
        start_time = time.time()
        
        # 模拟50次障碍物检查
        for _ in range(50):
            obstacle_count = 0
            for row in engine.grid:
                for cell in row:
                    if cell and cell.is_obstacle:
                        obstacle_count += 1
        
        end_time = time.time()
        elapsed = end_time - start_time
        
        # 50次障碍物检查应在0.05秒内完成
        self.assertLess(elapsed, 0.05,
                       f"50次障碍物检查耗时 {elapsed:.3f}秒，超过0.05秒限制")
    
    def test_memory_usage(self):
        """测试内存使用"""
        import tracemalloc
        
        tracemalloc.start()
        
        # 初始化所有关卡
        for level in range(1, 11):
            level_config = self.level_manager.get_level_config(level)
            engine = GameEngine(level_config)
            engine.initialize_grid()
        
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        # 峰值内存使用应小于50MB
        peak_mb = peak / 1024 / 1024
        self.assertLess(peak_mb, 50,
                       f"峰值内存使用 {peak_mb:.2f}MB，超过50MB限制")


class TestStressTest(unittest.TestCase):
    """压力测试"""
    
    def setUp(self):
        """测试前准备"""
        self.level_manager = LevelManager()
    
    def test_continuous_gameplay_simulation(self):
        """测试连续游戏模拟"""
        level_config = self.level_manager.get_level_config(5)
        engine = GameEngine(level_config)
        engine.initialize_grid()
        
        start_time = time.time()
        
        # 模拟100步游戏操作
        for _ in range(100):
            engine.find_matches()
            engine.moves_left -= 1
        
        end_time = time.time()
        elapsed = end_time - start_time
        
        # 100步操作应在2秒内完成
        self.assertLess(elapsed, 2.0,
                       f"100步游戏操作耗时 {elapsed:.3f}秒，超过2秒限制")
    
    def test_rapid_level_switching(self):
        """测试快速关卡切换"""
        start_time = time.time()
        
        # 快速切换50次关卡
        for i in range(50):
            level = (i % 10) + 1
            level_config = self.level_manager.get_level_config(level)
            engine = GameEngine(level_config)
            engine.initialize_grid()
        
        end_time = time.time()
        elapsed = end_time - start_time
        
        # 50次关卡切换应在1秒内完成
        self.assertLess(elapsed, 1.0,
                       f"50次关卡切换耗时 {elapsed:.3f}秒，超过1秒限制")


if __name__ == '__main__':
    # 运行性能测试时显示详细信息
    unittest.main(verbosity=2)
