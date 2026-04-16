"""
关卡管理系统
负责加载、管理和配置所有游戏关卡
"""
import json
import os


class LevelManager:
    """关卡管理器"""
    
    def __init__(self):
        self.current_level = 1
        self.levels = self.load_levels()
        
    def load_levels(self):
        """加载所有关卡配置"""
        # 优先从JSON文件加载
        json_path = os.path.join(os.path.dirname(__file__), 'levels', 'levels_config.json')
        if os.path.exists(json_path):
            try:
                with open(json_path, 'r', encoding='utf-8') as f:
                    levels = json.load(f)
                    # 转换grid_size从list到tuple（JSON不支持tuple）
                    for level in levels:
                        if 'grid_size' in level and isinstance(level['grid_size'], list):
                            level['grid_size'] = tuple(level['grid_size'])
                    print(f"✓ 从 {json_path} 加载了 {len(levels)} 个关卡配置")
                    return levels
            except Exception as e:
                print(f"⚠ 加载关卡配置文件失败: {e}，使用默认配置")
        
        # 如果JSON文件不存在或加载失败，使用默认硬编码配置
        return self._get_default_levels()
    
    def _get_default_levels(self):
        """获取默认关卡配置（作为后备方案）"""
        levels = []
        
        # 关卡1-2：新手引导 + 教学提示（展示基本操作和匹配规则）
        levels.append({
            'level': 1,
            'grid_size': (6, 6),
            'colors': 3,
            'target_score': 500,
            'max_moves': 20,
            'obstacles': [],
            'special_elements': [],
            'time_limit': None,
            'is_tutorial': True,
            'tutorial_tips': [
                '基本操作：点击一个元素选中，再点击相邻元素完成交换',
                '相邻是指上下左右四个方向，斜向不能交换',
                '尝试交换能形成三连的元素吧！'
            ],
            'description': '新手引导 - 学习基本操作'
        })
        
        levels.append({
            'level': 2,
            'grid_size': (6, 6),
            'colors': 3,
            'target_score': 800,
            'max_moves': 18,
            'obstacles': [],
            'special_elements': [],
            'time_limit': None,
            'is_tutorial': True,
            'tutorial_tips': [
                '匹配规则：三个或更多相同颜色横向或纵向连成一线即可消除',
                '消除后会获得分数，上方元素会下落填补空位',
                '无效交换不会消耗步数，可放心尝试'
            ],
            'description': '新手引导 - 熟悉匹配规则'
        })
        
        # 关卡3-4：基础难度
        levels.append({
            'level': 3,
            'grid_size': (7, 7),
            'colors': 4,
            'target_score': 1200,
            'max_moves': 15,
            'obstacles': [],
            'special_elements': [],
            'time_limit': None,
            'description': '基础难度 - 引入连击系统'
        })
        
        levels.append({
            'level': 4,
            'grid_size': (7, 7),
            'colors': 4,
            'target_score': 1500,
            'max_moves': 15,
            'obstacles': [],
            'special_elements': [],
            'time_limit': None,
            'description': '基础难度 - 提升连击技巧'
        })
        
        # 关卡5-6：中等难度
        levels.append({
            'level': 5,
            'grid_size': (8, 8),
            'colors': 5,
            'target_score': 1800,
            'max_moves': 18,
            'obstacles': ['stone'] * 3,
            'special_elements': ['bomb', 'rainbow'],
            'time_limit': None,
            'description': '中等难度 - 炸弹和彩虹元素'
        })
        
        levels.append({
            'level': 6,
            'grid_size': (8, 8),
            'colors': 5,
            'target_score': 2200,
            'max_moves': 16,
            'obstacles': ['stone'] * 5,
            'special_elements': ['bomb', 'rainbow'],
            'time_limit': None,
            'description': '中等难度 - 增加障碍物'
        })
        
        # 关卡7-8：困难难度
        levels.append({
            'level': 7,
            'grid_size': (9, 9),
            'colors': 6,
            'target_score': 2600,
            'max_moves': 20,
            'obstacles': ['stone'] * 6 + ['ice'] * 3,
            'special_elements': ['bomb', 'rainbow', 'row_clear', 'column_clear'],
            'time_limit': None,
            'description': '困难难度 - 横竖消除器'
        })
        
        levels.append({
            'level': 8,
            'grid_size': (9, 9),
            'colors': 6,
            'target_score': 3000,
            'max_moves': 18,
            'obstacles': ['stone'] * 8 + ['ice'] * 4,
            'special_elements': ['bomb', 'rainbow', 'row_clear', 'column_clear'],
            'time_limit': None,
            'description': '困难难度 - 复杂障碍组合'
        })
        
        # 关卡9-10：专家难度（包含锁链元素）
        levels.append({
            'level': 9,
            'grid_size': (10, 10),
            'colors': 6,
            'target_score': 3500,
            'max_moves': 22,
            'obstacles': ['stone'] * 8 + ['ice'] * 5 + ['chain'] * 4,
            'special_elements': ['bomb', 'rainbow', 'row_clear', 'column_clear'],
            'time_limit': 10,
            'description': '专家难度 - 锁链与时间压力'
        })
        
        levels.append({
            'level': 10,
            'grid_size': (10, 10),
            'colors': 6,
            'target_score': 4000,
            'max_moves': 20,
            'obstacles': ['stone'] * 10 + ['ice'] * 6 + ['chain'] * 6,
            'special_elements': ['bomb', 'rainbow', 'row_clear', 'column_clear'],
            'time_limit': 10,
            'description': '专家难度 - 终极挑战（锁链迷阵）'
        })
        
        # 关卡11
        levels.append({
            'level': 11,
            'grid_size': (7, 7),
            'colors': 4,
            'target_score': 1000,
            'max_moves': 25,
            'obstacles': [],
            'special_elements': ['bomb'],
            'time_limit': None,
            'description': '进阶练习'
        })
        
        # 关卡12
        levels.append({
            'level': 12,
            'grid_size': (6, 6),
            'colors': 3,
            'target_score': 300,
            'max_moves': 30,
            'obstacles': [],
            'special_elements': [],
            'time_limit': None,
            'description': '轻松练习'
        })
        
        return levels
    
    def get_level_config(self, level):
        """获取指定关卡配置"""
        if 1 <= level <= len(self.levels):
            return self.levels[level - 1]
        return None
    
    def get_grid_size(self, level):
        """获取网格大小"""
        config = self.get_level_config(level)
        return config['grid_size'] if config else (6, 6)
    
    def get_target_score(self, level):
        """获取目标分数"""
        config = self.get_level_config(level)
        return config['target_score'] if config else 500
    
    def get_max_moves(self, level):
        """获取最大步数"""
        config = self.get_level_config(level)
        return config['max_moves'] if config else 20
    
    def get_color_count(self, level):
        """获取颜色数量"""
        config = self.get_level_config(level)
        return config['colors'] if config else 3
    
    def get_obstacles(self, level):
        """获取障碍物列表"""
        config = self.get_level_config(level)
        return config['obstacles'] if config else []
    
    def get_special_elements(self, level):
        """获取特殊元素列表"""
        config = self.get_level_config(level)
        return config['special_elements'] if config else []
    
    def get_time_limit(self, level):
        """获取时间限制"""
        config = self.get_level_config(level)
        return config.get('time_limit', None)
    
    def get_total_levels(self):
        """获取总关卡数"""
        return len(self.levels)
    
    def save_levels_to_json(self, filepath='levels/levels_config.json'):
        """保存关卡配置到JSON文件"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.levels, f, indent=2, ensure_ascii=False)
    
    def load_levels_from_json(self, filepath='levels/levels_config.json'):
        """从JSON文件加载关卡配置"""
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                self.levels = json.load(f)
                return True
        return False
