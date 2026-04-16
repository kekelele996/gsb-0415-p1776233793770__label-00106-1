"""
元素类单元测试
测试基础元素、特殊元素和障碍物的功能
"""
import unittest
import sys
import os

# 添加父目录到路径以便导入模块
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from elements import (
    BasicElement, BombElement, RainbowElement, 
    RowClearElement, ColumnClearElement, ObstacleElement
)


class TestBasicElement(unittest.TestCase):
    """测试基础元素"""
    
    def test_basic_element_creation(self):
        """测试基础元素创建"""
        element = BasicElement('red', 0, 0)
        self.assertEqual(element.type, 'basic')
        self.assertEqual(element.color, 'red')
        self.assertEqual(element.x, 0)
        self.assertEqual(element.y, 0)
        self.assertFalse(element.is_frozen)
        self.assertFalse(element.is_obstacle)
    
    def test_basic_element_can_move(self):
        """测试基础元素可移动性"""
        element = BasicElement('blue', 1, 1)
        self.assertTrue(element.can_move())
        
        element.is_locked = True
        self.assertFalse(element.can_move())


class TestBombElement(unittest.TestCase):
    """测试炸弹元素"""
    
    def test_bomb_creation(self):
        """测试炸弹创建"""
        bomb = BombElement(2, 3)
        self.assertEqual(bomb.type, 'bomb')
        self.assertEqual(bomb.x, 2)
        self.assertEqual(bomb.y, 3)
    
    def test_bomb_explosion_range(self):
        """测试炸弹爆炸范围"""
        bomb = BombElement(5, 5)
        grid = [[None for _ in range(10)] for _ in range(10)]
        affected = bomb.explode(grid, (5, 5))
        
        # 炸弹应该影响3x3区域（9个格子）
        self.assertEqual(len(affected), 9)
        
        # 验证爆炸范围
        expected_positions = [
            (4, 4), (5, 4), (6, 4),
            (4, 5), (5, 5), (6, 5),
            (4, 6), (5, 6), (6, 6)
        ]
        for pos in expected_positions:
            self.assertIn(pos, affected)


class TestRainbowElement(unittest.TestCase):
    """测试彩虹元素"""
    
    def test_rainbow_creation(self):
        """测试彩虹元素创建"""
        rainbow = RainbowElement(3, 4)
        self.assertEqual(rainbow.type, 'rainbow')
        self.assertEqual(rainbow.color, 'rainbow')


class TestRowClearElement(unittest.TestCase):
    """测试横向消除器"""
    
    def test_row_clear_creation(self):
        """测试横向消除器创建"""
        row_clear = RowClearElement('green', 1, 2)
        self.assertEqual(row_clear.type, 'row_clear')
        self.assertEqual(row_clear.color, 'green')


class TestColumnClearElement(unittest.TestCase):
    """测试纵向消除器"""
    
    def test_column_clear_creation(self):
        """测试纵向消除器创建"""
        col_clear = ColumnClearElement('yellow', 4, 5)
        self.assertEqual(col_clear.type, 'column_clear')
        self.assertEqual(col_clear.color, 'yellow')


class TestObstacleElement(unittest.TestCase):
    """测试障碍物元素"""
    
    def test_stone_obstacle(self):
        """测试石头障碍物"""
        stone = ObstacleElement('stone', 2, 3, health=2)
        self.assertEqual(stone.obstacle_type, 'stone')
        self.assertTrue(stone.is_obstacle)
        self.assertEqual(stone.obstacle_health, 2)
        self.assertFalse(stone.can_move())
    
    def test_ice_obstacle(self):
        """测试冰块障碍物"""
        ice = ObstacleElement('ice', 1, 1, health=3)
        self.assertEqual(ice.obstacle_type, 'ice')
        self.assertEqual(ice.obstacle_health, 3)
    
    def test_chain_on_basic_element(self):
        """测试锁链叠加在普通元素上（锁链不再是独立 ObstacleElement）"""
        elem = BasicElement('green', 5, 5)
        elem.is_locked = True
        elem.chain_partner_pos = (5, 6)

        self.assertFalse(elem.can_move())
        self.assertFalse(elem.is_obstacle)  # 锁链元素本身仍是普通元素
        self.assertEqual(elem.chain_partner_pos, (5, 6))
    
    def test_obstacle_damage(self):
        """测试障碍物受伤机制"""
        obstacle = ObstacleElement('stone', 0, 0, health=3)
        
        # 第一次受伤
        destroyed = obstacle.take_damage()
        self.assertFalse(destroyed)
        self.assertEqual(obstacle.obstacle_health, 2)
        
        # 第二次受伤
        destroyed = obstacle.take_damage()
        self.assertFalse(destroyed)
        self.assertEqual(obstacle.obstacle_health, 1)
        
        # 第三次受伤，应该被摧毁
        destroyed = obstacle.take_damage()
        self.assertTrue(destroyed)
        self.assertEqual(obstacle.obstacle_health, 0)


if __name__ == '__main__':
    unittest.main()
