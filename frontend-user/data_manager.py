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
                'level_history': {},  # 按关卡存储的游戏历史记录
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
        """保存数据"""
        try:
            with open(self.save_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            return True
        except:
            return False
    
    def get_highest_level(self):
        """获取最高关卡"""
        return self.data['player_data'].get('highest_level', 1)
    
    def set_highest_level(self, level):
        """设置最高关卡"""
        current = self.get_highest_level()
        if level > current:
            self.data['player_data']['highest_level'] = level
            self.save_data()
    
    def get_level_score(self, level):
        """获取关卡最高分"""
        level_scores = self.data['player_data'].get('level_scores', {})
        return level_scores.get(str(level), 0)
    
    def set_level_score(self, level, score):
        """设置关卡分数"""
        level_scores = self.data['player_data'].get('level_scores', {})
        current_score = level_scores.get(str(level), 0)
        
        if score > current_score:
            level_scores[str(level)] = score
            self.data['player_data']['level_scores'] = level_scores
            self.save_data()
    
    def get_level_stars(self, level):
        """获取关卡星级"""
        level_stars = self.data['player_data'].get('level_stars', {})
        return level_stars.get(str(level), 0)
    
    def set_level_stars(self, level, stars):
        """设置关卡星级"""
        if 'level_stars' not in self.data['player_data']:
            self.data['player_data']['level_stars'] = {}
        
        level_stars = self.data['player_data']['level_stars']
        current_stars = level_stars.get(str(level), 0)
        
        if stars > current_stars:
            level_stars[str(level)] = stars
            self.save_data()
    
    def get_setting(self, key, default=None):
        """获取设置"""
        settings = self.data['player_data'].get('settings', {})
        return settings.get(key, default)
    
    def set_setting(self, key, value):
        """设置配置"""
        if 'settings' not in self.data['player_data']:
            self.data['player_data']['settings'] = {}
        
        self.data['player_data']['settings'][key] = value
        self.save_data()
    
    def add_level_history(self, level, score, result_type, stars=0):
        """
        添加单关卡游戏历史记录
        
        Args:
            level: 关卡号 (int)
            score: 本局得分 (int)
            result_type: 结果类型，'win' 表示胜利，'lose' 表示失败 (str)
            stars: 获得星级，胜利时为1-3，失败时为0 (int)
        
        Returns:
            None
        
        说明:
            每关最多保留最近20条记录，按时间戳倒序排列
        """
        import time
        if 'level_history' not in self.data['player_data']:
            self.data['player_data']['level_history'] = {}
        
        level_key = str(level)
        if level_key not in self.data['player_data']['level_history']:
            self.data['player_data']['level_history'][level_key] = []
        
        history_entry = {
            'score': score,
            'result': result_type,
            'stars': stars,
            'timestamp': int(time.time())
        }
        self.data['player_data']['level_history'][level_key].append(history_entry)
        
        # 每关只保留最近20条记录
        if len(self.data['player_data']['level_history'][level_key]) > 20:
            self.data['player_data']['level_history'][level_key] = self.data['player_data']['level_history'][level_key][-20:]
        
        self.save_data()
    
    def get_level_history(self, level, limit=None):
        """
        获取指定关卡的游戏历史记录
        
        Args:
            level: 关卡号 (int)
            limit: 返回最近N条记录，None表示返回全部 (int, optional)
        
        Returns:
            list: 历史记录列表，每条记录包含：
                - score: 得分 (int)
                - result: 结果类型 'win'|'lose' (str)
                - stars: 星级 (int)
                - timestamp: Unix时间戳 (int)
            列表按时间正序排列，最新记录在最后
        """
        if 'level_history' not in self.data['player_data']:
            return []
        
        level_key = str(level)
        history = self.data['player_data']['level_history'].get(level_key, [])
        if limit:
            return history[-limit:]
        return history
    
    def get_all_level_history(self):
        """
        获取所有关卡的游戏历史记录
        
        Returns:
            dict: 以关卡号为key，历史记录列表为value的字典
        """
        return self.data['player_data'].get('level_history', {})
    
    def reset_progress(self):
        """重置进度"""
        self.data['player_data']['highest_level'] = 1
        self.data['player_data']['level_scores'] = {}
        self.data['player_data']['level_stars'] = {}
        self.data['player_data']['level_history'] = {}
        self.save_data()
