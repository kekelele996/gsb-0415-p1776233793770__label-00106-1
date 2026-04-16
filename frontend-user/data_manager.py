"""
数据持久化管理
负责保存和加载游戏进度、设置等数据
"""
import json
import os


class DataManager:
    """数据管理器"""
    
    def __init__(self, save_file='game_data.json'):
        self.save_file = save_file
        self.data = self._load_data()
    
    def _load_data(self):
        """加载数据"""
        if os.path.exists(self.save_file):
            try:
                with open(self.save_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        
        # 默认数据
        return {
            'player_data': {
                'highest_level': 1,
                'level_scores': {},
                'level_stars': {},  # 添加星级数据
                'level_history': {},  # 关卡历史得分记录
                'settings': {
                    'music_volume': 0.5,
                    'sfx_volume': 0.7,
                    'music_enabled': True,
                    'sfx_enabled': True,
                    'show_fps': False  # FPS显示开关
                }
            }
        }
    
    def save_data(self):
        """
        保存数据到文件
        
        Returns:
            bool: 保存成功返回True，失败返回False
        """
        try:
            with open(self.save_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            return True
        except:
            return False
    
    def get_highest_level(self):
        """
        获取玩家已解锁的最高关卡
        
        Returns:
            int: 最高关卡编号
        """
        return self.data['player_data'].get('highest_level', 1)
    
    def set_highest_level(self, level):
        """
        设置玩家已解锁的最高关卡
        
        Args:
            level (int): 关卡编号
        
        Returns:
            None
        """
        current = self.get_highest_level()
        if level > current:
            self.data['player_data']['highest_level'] = level
            self.save_data()
    
    def get_level_score(self, level):
        """
        获取关卡的历史最高分数
        
        Args:
            level (int): 关卡编号
        
        Returns:
            int: 关卡最高分数，未玩过返回0
        """
        level_scores = self.data['player_data'].get('level_scores', {})
        return level_scores.get(str(level), 0)
    
    def set_level_score(self, level, score):
        """
        设置关卡分数（仅当分数高于当前记录时更新）
        
        Args:
            level (int): 关卡编号
            score (int): 本次得分
        
        Returns:
            None
        """
        level_scores = self.data['player_data'].get('level_scores', {})
        current_score = level_scores.get(str(level), 0)
        
        if score > current_score:
            level_scores[str(level)] = score
            self.data['player_data']['level_scores'] = level_scores
            self.save_data()
    
    def get_level_stars(self, level):
        """
        获取关卡获得的星级
        
        Args:
            level (int): 关卡编号
        
        Returns:
            int: 获得的星级（0-3），未通关返回0
        """
        level_stars = self.data['player_data'].get('level_stars', {})
        return level_stars.get(str(level), 0)
    
    def set_level_stars(self, level, stars):
        """
        设置关卡星级（仅当星级高于当前记录时更新）
        
        Args:
            level (int): 关卡编号
            stars (int): 获得的星级（0-3）
        
        Returns:
            None
        """
        if 'level_stars' not in self.data['player_data']:
            self.data['player_data']['level_stars'] = {}
        
        level_stars = self.data['player_data']['level_stars']
        current_stars = level_stars.get(str(level), 0)
        
        if stars > current_stars:
            level_stars[str(level)] = stars
            self.save_data()
    
    def get_setting(self, key, default=None):
        """
        获取游戏设置项的值
        
        Args:
            key (str): 设置项的键名
            default (Any): 默认值，设置项不存在时返回
        
        Returns:
            Any: 设置项的值，不存在时返回default
        """
        settings = self.data['player_data'].get('settings', {})
        return settings.get(key, default)
    
    def set_setting(self, key, value):
        """
        设置游戏配置项的值
        
        Args:
            key (str): 设置项的键名
            value (Any): 要设置的值
        
        Returns:
            None
        """
        if 'settings' not in self.data['player_data']:
            self.data['player_data']['settings'] = {}
        
        self.data['player_data']['settings'][key] = value
        self.save_data()
    
    def add_level_history(self, level, score, stars, result_type):
        """
        添加关卡历史得分记录
        
        Args:
            level (int): 关卡编号
            score (int): 得分
            stars (int): 获得的星级
            result_type (str): 结果类型 ('win' 或 'lose')
        
        Returns:
            bool: 是否保存成功
        """
        if 'level_history' not in self.data['player_data']:
            self.data['player_data']['level_history'] = {}
        
        level_key = str(level)
        if level_key not in self.data['player_data']['level_history']:
            self.data['player_data']['level_history'][level_key] = []
        
        history_record = {
            'score': score,
            'stars': stars,
            'result': result_type,
            'timestamp': int(__import__('time').time())
        }
        
        self.data['player_data']['level_history'][level_key].append(history_record)
        # 只保留最近10条记录
        if len(self.data['player_data']['level_history'][level_key]) > 10:
            self.data['player_data']['level_history'][level_key] = \
                self.data['player_data']['level_history'][level_key][-10:]
        
        return self.save_data()
    
    def get_level_history(self, level, limit=5):
        """
        获取关卡历史得分记录
        
        Args:
            level (int): 关卡编号
            limit (int): 返回的记录数量，默认5条
        
        Returns:
            list: 历史记录列表，按时间倒序排列（最新的在前）
        """
        level_history = self.data['player_data'].get('level_history', {})
        records = level_history.get(str(level), [])
        # 返回倒序，最新的在前
        return records[::-1][:limit]
    
    def reset_progress(self):
        """
        重置所有游戏进度（关卡、分数、历史记录等）
        
        Returns:
            None
        """
        self.data['player_data']['highest_level'] = 1
        self.data['player_data']['level_scores'] = {}
        self.data['player_data']['level_stars'] = {}
        self.data['player_data']['level_history'] = {}
        self.save_data()
