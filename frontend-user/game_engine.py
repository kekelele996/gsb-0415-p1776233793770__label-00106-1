"""
游戏核心引擎
负责游戏逻辑：匹配检测、元素消除、下落填充、分数计算
"""
import random
from elements import (BasicElement, BombElement, RainbowElement, 
                     RowClearElement, ColumnClearElement, ObstacleElement)
from config import SCORE_BASE, COMBO_MULTIPLIER


class GameEngine:
    """游戏引擎核心类"""
    
    def __init__(self, level_config):
        self.level_config = level_config
        self.grid_rows, self.grid_cols = level_config['grid_size']
        self.grid = []
        self.score = 0
        self.moves_left = level_config['max_moves']
        self.target_score = level_config['target_score']
        self.combo_count = 0
        self.available_colors = self._get_available_colors()
        self.selected_element = None
        self.is_animating = False
        self.hint_positions = []  # 提示位置
        self.newly_created_special = []  # 新创建的特殊元素位置
        
    def _get_available_colors(self):
        """获取可用颜色列表"""
        all_colors = ['red', 'blue', 'green', 'yellow', 'purple', 'orange']
        return all_colors[:self.level_config['colors']]
    
    def initialize_grid(self):
        """初始化游戏网格"""
        self.grid = [[None for _ in range(self.grid_cols)] for _ in range(self.grid_rows)]
        
        # 先放置障碍物
        self._place_obstacles()
        
        # 填充基础元素
        for row in range(self.grid_rows):
            for col in range(self.grid_cols):
                if self.grid[row][col] is None:
                    # 确保初始状态没有匹配
                    color = self._get_safe_color(row, col)
                    self.grid[row][col] = BasicElement(color, col, row)
        
        return self.grid
    
    def _place_obstacles(self):
        """放置障碍物"""
        obstacles = self.level_config.get('obstacles', [])
        if not obstacles:
            return
        
        available_positions = [(r, c) for r in range(self.grid_rows) 
                              for c in range(self.grid_cols)]
        random.shuffle(available_positions)
        available_set = set(available_positions)
        used = set()
        pos_index = 0
        
        for obstacle_type in obstacles:
            if obstacle_type == 'chain':
                # 锁链覆盖在已有元素上，成对放置在相邻格子
                placed = False
                for idx in range(len(available_positions)):
                    r1, c1 = available_positions[idx]
                    if (r1, c1) in used:
                        continue
                    for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                        r2, c2 = r1 + dr, c1 + dc
                        if (r2, c2) in available_set and (r2, c2) not in used:
                            # 在已有元素上加锁（如果格子已有元素则锁它，否则先生成一个）
                            for (r, c), (pr, pc) in [((r1, c1), (r2, c2)), ((r2, c2), (r1, c1))]:
                                if self.grid[r][c] is None:
                                    color = self._get_safe_color(r, c)
                                    self.grid[r][c] = BasicElement(color, c, r)
                                elem = self.grid[r][c]
                                elem.is_locked = True
                                elem.chain_partner_pos = (pr, pc)
                            used.add((r1, c1))
                            used.add((r2, c2))
                            placed = True
                            break
                    if placed:
                        break

                if not placed:
                    # 降级：找任意空闲位置锁住单个元素
                    for idx in range(len(available_positions)):
                        r, c = available_positions[idx]
                        if (r, c) not in used:
                            if self.grid[r][c] is None:
                                color = self._get_safe_color(r, c)
                                self.grid[r][c] = BasicElement(color, c, r)
                            self.grid[r][c].is_locked = True
                            used.add((r, c))
                            break
            else:
                # stone / ice：依次取空闲位置
                while pos_index < len(available_positions):
                    r, c = available_positions[pos_index]
                    pos_index += 1
                    if (r, c) not in used:
                        health = 3 if obstacle_type == 'stone' else 2
                        self.grid[r][c] = ObstacleElement(obstacle_type, c, r, health)
                        used.add((r, c))
                        break
    
    def _get_safe_color(self, row, col):
        """获取一个不会立即形成匹配的颜色"""
        forbidden_colors = set()
        
        # 检查左侧两个
        if col >= 2:
            if (self.grid[row][col-1] and self.grid[row][col-2] and
                self.grid[row][col-1].color == self.grid[row][col-2].color and
                self.grid[row][col-1].type == 'basic'):
                forbidden_colors.add(self.grid[row][col-1].color)
        
        # 检查上方两个
        if row >= 2:
            if (self.grid[row-1][col] and self.grid[row-2][col] and
                self.grid[row-1][col].color == self.grid[row-2][col].color and
                self.grid[row-1][col].type == 'basic'):
                forbidden_colors.add(self.grid[row-1][col].color)
        
        available = [c for c in self.available_colors if c not in forbidden_colors]
        return random.choice(available) if available else random.choice(self.available_colors)
    
    def _get_safe_color_for_new(self, row, col):
        """为新生成的元素获取安全颜色（更严格的检查）"""
        forbidden_colors = set()
        
        # 检查左侧两个
        if col >= 2:
            elem1 = self.grid[row][col-1]
            elem2 = self.grid[row][col-2]
            if (elem1 and elem2 and 
                elem1.type == 'basic' and elem2.type == 'basic' and
                elem1.color == elem2.color):
                forbidden_colors.add(elem1.color)
        
        # 检查左侧一个和右侧一个
        if col >= 1 and col < self.grid_cols - 1:
            elem_left = self.grid[row][col-1]
            elem_right = self.grid[row][col+1]
            if (elem_left and elem_right and 
                elem_left.type == 'basic' and elem_right.type == 'basic' and
                elem_left.color == elem_right.color):
                forbidden_colors.add(elem_left.color)
        
        # 检查右侧两个
        if col <= self.grid_cols - 3:
            elem1 = self.grid[row][col+1]
            elem2 = self.grid[row][col+2]
            if (elem1 and elem2 and 
                elem1.type == 'basic' and elem2.type == 'basic' and
                elem1.color == elem2.color):
                forbidden_colors.add(elem1.color)
        
        # 检查上方两个
        if row >= 2:
            elem1 = self.grid[row-1][col]
            elem2 = self.grid[row-2][col]
            if (elem1 and elem2 and 
                elem1.type == 'basic' and elem2.type == 'basic' and
                elem1.color == elem2.color):
                forbidden_colors.add(elem1.color)
        
        # 检查上方一个和下方一个
        if row >= 1 and row < self.grid_rows - 1:
            elem_up = self.grid[row-1][col]
            elem_down = self.grid[row+1][col]
            if (elem_up and elem_down and 
                elem_up.type == 'basic' and elem_down.type == 'basic' and
                elem_up.color == elem_down.color):
                forbidden_colors.add(elem_up.color)
        
        # 检查下方两个
        if row <= self.grid_rows - 3:
            elem1 = self.grid[row+1][col]
            elem2 = self.grid[row+2][col]
            if (elem1 and elem2 and 
                elem1.type == 'basic' and elem2.type == 'basic' and
                elem1.color == elem2.color):
                forbidden_colors.add(elem1.color)
        
        available = [c for c in self.available_colors if c not in forbidden_colors]
        
        if not available:
            # 如果所有颜色都被禁止，随机选择一个
            return random.choice(self.available_colors)
        
        return random.choice(available)
    
    def swap_elements(self, pos1, pos2):
        """交换两个元素"""
        r1, c1 = pos1
        r2, c2 = pos2
        
        # 检查是否相邻
        if abs(r1 - r2) + abs(c1 - c2) != 1:
            return False
        
        # 检查是否可以移动
        elem1 = self.grid[r1][c1]
        elem2 = self.grid[r2][c2]
        
        if not elem1 or not elem2:
            return False
        
        if not elem1.can_move() or not elem2.can_move():
            return False
        
        # 交换
        self.grid[r1][c1], self.grid[r2][c2] = self.grid[r2][c2], self.grid[r1][c1]
        elem1.x, elem1.y = c2, r2
        elem2.x, elem2.y = c1, r1
        
        # 检查是否形成匹配
        matches = self.find_matches()
        
        if not matches:
            # 没有匹配，交换回来
            self.grid[r1][c1], self.grid[r2][c2] = self.grid[r2][c2], self.grid[r1][c1]
            elem1.x, elem1.y = c1, r1
            elem2.x, elem2.y = c2, r2
            return False
        
        self.moves_left -= 1
        return True
    
    def find_matches(self):
        """查找所有匹配项"""
        matches = []
        visited = set()
        
        # 将新创建的特殊元素加入visited，防止它们被匹配
        for pos in self.newly_created_special:
            visited.add(pos)
        
        # 先检查T型和L型匹配（优先级最高，因为会生成彩虹元素）
        tl_matches = self._find_tl_matches()
        if tl_matches:
            matches.extend(tl_matches)
            for match in tl_matches:
                for pos in match['positions']:
                    visited.add(pos)
        
        # 检查彩虹元素
        rainbow_matches = self._find_rainbow_matches()
        if rainbow_matches:
            matches.extend(rainbow_matches)
            for match in rainbow_matches:
                for pos in match['positions']:
                    visited.add(pos)
        
        # 检查特殊元素（炸弹、横竖消除器）
        special_matches = self._find_special_element_matches()
        if special_matches:
            matches.extend(special_matches)
            for match in special_matches:
                for pos in match['positions']:
                    visited.add(pos)
        
        # 横向匹配
        for row in range(self.grid_rows):
            col = 0
            while col < self.grid_cols:
                elem = self.grid[row][col]
                if not elem or elem.type not in ['basic', 'rainbow', 'bomb', 'row_clear', 'column_clear']:
                    col += 1
                    continue
                
                # 如果已经被访问过，跳过
                if (row, col) in visited:
                    col += 1
                    continue
                
                # 如果是特殊元素（非basic），也可以参与匹配
                # 彩虹元素可匹配任意颜色（当作万能牌）
                if elem.type == 'basic':
                    color = elem.color
                elif elem.type == 'rainbow':
                    color = None  # 彩虹作为万能牌，颜色由同链其他元素决定
                    has_special = True
                else:
                    # 炸弹、横竖消除器可以匹配任意颜色
                    color = None
                
                match_length = 1
                match_positions = [(row, col)]
                has_special = elem.type != 'basic' if elem.type != 'rainbow' else True
                
                while col + match_length < self.grid_cols:
                    next_elem = self.grid[row][col + match_length]
                    if next_elem and (row, col + match_length) not in visited:
                        # 特殊元素可以匹配任意颜色；彩虹可匹配任意颜色
                        if next_elem.type in ['bomb', 'row_clear', 'column_clear']:
                            has_special = True
                            match_positions.append((row, col + match_length))
                            match_length += 1
                        elif next_elem.type == 'rainbow':
                            has_special = True
                            match_positions.append((row, col + match_length))
                            match_length += 1
                        elif next_elem.type == 'basic':
                            if color is None:
                                # 如果起始是特殊元素，记录第一个基础元素的颜色
                                color = next_elem.color
                                match_positions.append((row, col + match_length))
                                match_length += 1
                            elif next_elem.color == color:
                                match_positions.append((row, col + match_length))
                                match_length += 1
                            else:
                                break
                        else:
                            break
                    else:
                        break
                
                if match_length >= 3 or (match_length >= 2 and has_special):
                    matches.append({
                        'positions': match_positions,
                        'color': color if color else 'mixed',
                        'length': match_length,
                        'direction': 'horizontal',
                        'has_special': has_special
                    })
                    for pos in match_positions:
                        visited.add(pos)
                
                col += match_length if match_length >= 2 else 1
        
        # 纵向匹配
        for col in range(self.grid_cols):
            row = 0
            while row < self.grid_rows:
                elem = self.grid[row][col]
                if not elem or elem.type not in ['basic', 'rainbow', 'bomb', 'row_clear', 'column_clear']:
                    row += 1
                    continue
                
                # 如果已经被访问过，跳过
                if (row, col) in visited:
                    row += 1
                    continue
                
                # 如果是特殊元素（非basic），也可以参与匹配
                # 彩虹元素可匹配任意颜色（当作万能牌）
                if elem.type == 'basic':
                    color = elem.color
                elif elem.type == 'rainbow':
                    color = None
                    has_special = True
                else:
                    # 炸弹、横竖消除器可以匹配任意颜色
                    color = None
                
                match_length = 1
                match_positions = [(row, col)]
                has_special = elem.type != 'basic' if elem.type != 'rainbow' else True
                
                while row + match_length < self.grid_rows:
                    next_elem = self.grid[row + match_length][col]
                    if next_elem and (row + match_length, col) not in visited:
                        # 特殊元素可以匹配任意颜色；彩虹可匹配任意颜色
                        if next_elem.type in ['bomb', 'row_clear', 'column_clear']:
                            has_special = True
                            match_positions.append((row + match_length, col))
                            match_length += 1
                        elif next_elem.type == 'rainbow':
                            has_special = True
                            match_positions.append((row + match_length, col))
                            match_length += 1
                        elif next_elem.type == 'basic':
                            if color is None:
                                # 如果起始是特殊元素，记录第一个基础元素的颜色
                                color = next_elem.color
                                match_positions.append((row + match_length, col))
                                match_length += 1
                            elif next_elem.color == color:
                                match_positions.append((row + match_length, col))
                                match_length += 1
                            else:
                                break
                        else:
                            break
                    else:
                        break
                
                if match_length >= 3 or (match_length >= 2 and has_special):
                    matches.append({
                        'positions': match_positions,
                        'color': color if color else 'mixed',
                        'length': match_length,
                        'direction': 'vertical',
                        'has_special': has_special
                    })
                    for pos in match_positions:
                        visited.add(pos)
                
                row += match_length if match_length >= 2 else 1
        
        return matches
    
    def _find_special_element_matches(self):
        """查找特殊元素的直接匹配（被交换到匹配位置）"""
        matches = []
        
        # 先检查特殊元素组合（两个特殊元素相邻）
        combination_match = self._find_special_combinations()
        if combination_match:
            return [combination_match]
        
        # 查找所有炸弹、横竖消除器
        for row in range(self.grid_rows):
            for col in range(self.grid_cols):
                # 跳过新创建的特殊元素
                if (row, col) in self.newly_created_special:
                    continue
                
                elem = self.grid[row][col]
                if elem and elem.type in ['bomb', 'row_clear', 'column_clear']:
                    # 检查是否与相邻元素形成匹配
                    # 检查横向
                    if col >= 1 and col < self.grid_cols - 1:
                        left = self.grid[row][col - 1]
                        right = self.grid[row][col + 1]
                        if (left and right and 
                            left.type == 'basic' and right.type == 'basic' and
                            left.color == right.color):
                            # 形成匹配
                            positions = [(row, col - 1), (row, col), (row, col + 1)]
                            matches.append({
                                'positions': positions,
                                'color': left.color,
                                'length': 3,
                                'direction': 'horizontal',
                                'has_special': True,
                                'special_type': elem.type
                            })
                            return matches
                    
                    # 检查纵向
                    if row >= 1 and row < self.grid_rows - 1:
                        up = self.grid[row - 1][col]
                        down = self.grid[row + 1][col]
                        if (up and down and 
                            up.type == 'basic' and down.type == 'basic' and
                            up.color == down.color):
                            # 形成匹配
                            positions = [(row - 1, col), (row, col), (row + 1, col)]
                            matches.append({
                                'positions': positions,
                                'color': up.color,
                                'length': 3,
                                'direction': 'vertical',
                                'has_special': True,
                                'special_type': elem.type
                            })
                            return matches
        
        return matches
    
    def _find_special_combinations(self):
        """查找特殊元素组合（两个特殊元素相邻）"""
        # 检查所有相邻的特殊元素对
        for row in range(self.grid_rows):
            for col in range(self.grid_cols):
                # 跳过新创建的特殊元素
                if (row, col) in self.newly_created_special:
                    continue
                
                elem = self.grid[row][col]
                if not elem or elem.type not in ['bomb', 'row_clear', 'column_clear']:
                    continue
                
                # 检查右侧
                if col < self.grid_cols - 1:
                    right = self.grid[row][col + 1]
                    if right and right.type in ['bomb', 'row_clear', 'column_clear']:
                        if (row, col + 1) not in self.newly_created_special:
                            return self._create_combination_match(elem, right, (row, col), (row, col + 1))
                
                # 检查下方
                if row < self.grid_rows - 1:
                    down = self.grid[row + 1][col]
                    if down and down.type in ['bomb', 'row_clear', 'column_clear']:
                        if (row + 1, col) not in self.newly_created_special:
                            return self._create_combination_match(elem, down, (row, col), (row + 1, col))
        
        return None
    
    def _create_combination_match(self, elem1, elem2, pos1, pos2):
        """创建特殊元素组合匹配"""
        type1 = elem1.type
        type2 = elem2.type
        
        # 炸弹 + 炸弹 = 5×5 大爆炸
        if type1 == 'bomb' and type2 == 'bomb':
            print(f"[特殊组合] 炸弹+炸弹 = 5×5大爆炸")
            return {
                'positions': [pos1, pos2],
                'color': 'mixed',
                'length': 2,
                'direction': 'combination',
                'has_special': True,
                'special_type': 'bomb_bomb',
                'combination_center': pos1
            }
        
        # 横消除 + 竖消除 = 十字消除
        elif (type1 == 'row_clear' and type2 == 'column_clear') or \
             (type1 == 'column_clear' and type2 == 'row_clear'):
            print(f"[特殊组合] 横消除+竖消除 = 十字消除")
            return {
                'positions': [pos1, pos2],
                'color': 'mixed',
                'length': 2,
                'direction': 'combination',
                'has_special': True,
                'special_type': 'cross_clear',
                'combination_center': pos1
            }
        
        # 炸弹 + 横消除 = 整行爆炸（3行）
        elif (type1 == 'bomb' and type2 == 'row_clear') or \
             (type1 == 'row_clear' and type2 == 'bomb'):
            print(f"[特殊组合] 炸弹+横消除 = 3行爆炸")
            return {
                'positions': [pos1, pos2],
                'color': 'mixed',
                'length': 2,
                'direction': 'combination',
                'has_special': True,
                'special_type': 'bomb_row',
                'combination_center': pos1
            }
        
        # 炸弹 + 竖消除 = 整列爆炸（3列）
        elif (type1 == 'bomb' and type2 == 'column_clear') or \
             (type1 == 'column_clear' and type2 == 'bomb'):
            print(f"[特殊组合] 炸弹+竖消除 = 3列爆炸")
            return {
                'positions': [pos1, pos2],
                'color': 'mixed',
                'length': 2,
                'direction': 'combination',
                'has_special': True,
                'special_type': 'bomb_column',
                'combination_center': pos1
            }
        
        # 横消除 + 横消除 = 双行消除
        elif type1 == 'row_clear' and type2 == 'row_clear':
            print(f"[特殊组合] 横消除+横消除 = 双行消除")
            return {
                'positions': [pos1, pos2],
                'color': 'mixed',
                'length': 2,
                'direction': 'combination',
                'has_special': True,
                'special_type': 'double_row',
                'combination_center': pos1
            }
        
        # 竖消除 + 竖消除 = 双列消除
        elif type1 == 'column_clear' and type2 == 'column_clear':
            print(f"[特殊组合] 竖消除+竖消除 = 双列消除")
            return {
                'positions': [pos1, pos2],
                'color': 'mixed',
                'length': 2,
                'direction': 'combination',
                'has_special': True,
                'special_type': 'double_column',
                'combination_center': pos1
            }
        
        return None
    
    def _find_tl_matches(self):
        """查找T型和L型匹配"""
        matches = []
        
        # 先检查2×2方块匹配（生成炸弹）
        square_match = self._find_square_matches()
        if square_match:
            return [square_match]
        
        # 遍历每个位置，检查是否为T型或L型的中心点
        for row in range(self.grid_rows):
            for col in range(self.grid_cols):
                elem = self.grid[row][col]
                if not elem or elem.type != 'basic':
                    continue
                
                color = elem.color
                
                # T型匹配检测（4种方向）
                # T型上（┴）：中心点上方有2个，左右各1个
                if row >= 2 and col >= 1 and col < self.grid_cols - 1:
                    if (self.grid[row-1][col] and self.grid[row-1][col].type == 'basic' and self.grid[row-1][col].color == color and
                        self.grid[row-2][col] and self.grid[row-2][col].type == 'basic' and self.grid[row-2][col].color == color and
                        self.grid[row][col-1] and self.grid[row][col-1].type == 'basic' and self.grid[row][col-1].color == color and
                        self.grid[row][col+1] and self.grid[row][col+1].type == 'basic' and self.grid[row][col+1].color == color):
                        positions = [(row-2, col), (row-1, col), (row, col), (row, col-1), (row, col+1)]
                        matches.append({
                            'positions': positions,
                            'color': color,
                            'length': 5,
                            'direction': 't_shape',
                            'shape_type': 'T'
                        })
                        return matches
                
                # T型下（┬）：中心点下方有2个，左右各1个
                if row <= self.grid_rows - 3 and col >= 1 and col < self.grid_cols - 1:
                    if (self.grid[row+1][col] and self.grid[row+1][col].type == 'basic' and self.grid[row+1][col].color == color and
                        self.grid[row+2][col] and self.grid[row+2][col].type == 'basic' and self.grid[row+2][col].color == color and
                        self.grid[row][col-1] and self.grid[row][col-1].type == 'basic' and self.grid[row][col-1].color == color and
                        self.grid[row][col+1] and self.grid[row][col+1].type == 'basic' and self.grid[row][col+1].color == color):
                        positions = [(row, col), (row+1, col), (row+2, col), (row, col-1), (row, col+1)]
                        matches.append({
                            'positions': positions,
                            'color': color,
                            'length': 5,
                            'direction': 't_shape',
                            'shape_type': 'T'
                        })
                        return matches
                
                # T型左（├）：中心点左方有2个，上下各1个
                if col >= 2 and row >= 1 and row < self.grid_rows - 1:
                    if (self.grid[row][col-1] and self.grid[row][col-1].type == 'basic' and self.grid[row][col-1].color == color and
                        self.grid[row][col-2] and self.grid[row][col-2].type == 'basic' and self.grid[row][col-2].color == color and
                        self.grid[row-1][col] and self.grid[row-1][col].type == 'basic' and self.grid[row-1][col].color == color and
                        self.grid[row+1][col] and self.grid[row+1][col].type == 'basic' and self.grid[row+1][col].color == color):
                        positions = [(row, col-2), (row, col-1), (row, col), (row-1, col), (row+1, col)]
                        matches.append({
                            'positions': positions,
                            'color': color,
                            'length': 5,
                            'direction': 't_shape',
                            'shape_type': 'T'
                        })
                        return matches
                
                # T型右（┤）：中心点右方有2个，上下各1个
                if col <= self.grid_cols - 3 and row >= 1 and row < self.grid_rows - 1:
                    if (self.grid[row][col+1] and self.grid[row][col+1].type == 'basic' and self.grid[row][col+1].color == color and
                        self.grid[row][col+2] and self.grid[row][col+2].type == 'basic' and self.grid[row][col+2].color == color and
                        self.grid[row-1][col] and self.grid[row-1][col].type == 'basic' and self.grid[row-1][col].color == color and
                        self.grid[row+1][col] and self.grid[row+1][col].type == 'basic' and self.grid[row+1][col].color == color):
                        positions = [(row, col), (row, col+1), (row, col+2), (row-1, col), (row+1, col)]
                        matches.append({
                            'positions': positions,
                            'color': color,
                            'length': 5,
                            'direction': 't_shape',
                            'shape_type': 'T'
                        })
                        return matches
                
                # L型匹配检测（4种方向）
                # L型右上（└）
                if row >= 2 and col <= self.grid_cols - 3:
                    if (self.grid[row-1][col] and self.grid[row-1][col].type == 'basic' and self.grid[row-1][col].color == color and
                        self.grid[row-2][col] and self.grid[row-2][col].type == 'basic' and self.grid[row-2][col].color == color and
                        self.grid[row][col+1] and self.grid[row][col+1].type == 'basic' and self.grid[row][col+1].color == color and
                        self.grid[row][col+2] and self.grid[row][col+2].type == 'basic' and self.grid[row][col+2].color == color):
                        positions = [(row-2, col), (row-1, col), (row, col), (row, col+1), (row, col+2)]
                        matches.append({
                            'positions': positions,
                            'color': color,
                            'length': 5,
                            'direction': 'l_shape',
                            'shape_type': 'L'
                        })
                        return matches
                
                # L型左上（┘）
                if row >= 2 and col >= 2:
                    if (self.grid[row-1][col] and self.grid[row-1][col].type == 'basic' and self.grid[row-1][col].color == color and
                        self.grid[row-2][col] and self.grid[row-2][col].type == 'basic' and self.grid[row-2][col].color == color and
                        self.grid[row][col-1] and self.grid[row][col-1].type == 'basic' and self.grid[row][col-1].color == color and
                        self.grid[row][col-2] and self.grid[row][col-2].type == 'basic' and self.grid[row][col-2].color == color):
                        positions = [(row-2, col), (row-1, col), (row, col), (row, col-1), (row, col-2)]
                        matches.append({
                            'positions': positions,
                            'color': color,
                            'length': 5,
                            'direction': 'l_shape',
                            'shape_type': 'L'
                        })
                        return matches
                
                # L型右下（┌）
                if row <= self.grid_rows - 3 and col <= self.grid_cols - 3:
                    if (self.grid[row+1][col] and self.grid[row+1][col].type == 'basic' and self.grid[row+1][col].color == color and
                        self.grid[row+2][col] and self.grid[row+2][col].type == 'basic' and self.grid[row+2][col].color == color and
                        self.grid[row][col+1] and self.grid[row][col+1].type == 'basic' and self.grid[row][col+1].color == color and
                        self.grid[row][col+2] and self.grid[row][col+2].type == 'basic' and self.grid[row][col+2].color == color):
                        positions = [(row, col), (row+1, col), (row+2, col), (row, col+1), (row, col+2)]
                        matches.append({
                            'positions': positions,
                            'color': color,
                            'length': 5,
                            'direction': 'l_shape',
                            'shape_type': 'L'
                        })
                        return matches
                
                # L型左下（┐）
                if row <= self.grid_rows - 3 and col >= 2:
                    if (self.grid[row+1][col] and self.grid[row+1][col].type == 'basic' and self.grid[row+1][col].color == color and
                        self.grid[row+2][col] and self.grid[row+2][col].type == 'basic' and self.grid[row+2][col].color == color and
                        self.grid[row][col-1] and self.grid[row][col-1].type == 'basic' and self.grid[row][col-1].color == color and
                        self.grid[row][col-2] and self.grid[row][col-2].type == 'basic' and self.grid[row][col-2].color == color):
                        positions = [(row, col), (row+1, col), (row+2, col), (row, col-1), (row, col-2)]
                        matches.append({
                            'positions': positions,
                            'color': color,
                            'length': 5,
                            'direction': 'l_shape',
                            'shape_type': 'L'
                        })
                        return matches
        
        return matches
    
    def _find_square_matches(self):
        """查找2×2方块匹配（生成炸弹）"""
        # 遍历每个可能的2×2方块左上角位置
        for row in range(self.grid_rows - 1):
            for col in range(self.grid_cols - 1):
                elem = self.grid[row][col]
                if not elem or elem.type != 'basic':
                    continue
                
                color = elem.color
                
                # 检查右、下、右下是否都是相同颜色的基础元素
                right = self.grid[row][col + 1]
                down = self.grid[row + 1][col]
                diag = self.grid[row + 1][col + 1]
                
                if (right and right.type == 'basic' and right.color == color and
                    down and down.type == 'basic' and down.color == color and
                    diag and diag.type == 'basic' and diag.color == color):
                    # 找到2×2方块
                    positions = [(row, col), (row, col + 1), (row + 1, col), (row + 1, col + 1)]
                    print(f"[2×2方块匹配] 在 ({row}, {col}) 找到方块，将生成炸弹")
                    return {
                        'positions': positions,
                        'color': color,
                        'length': 4,
                        'direction': 'square',
                        'shape_type': 'Square'
                    }
        
        return None
    
    def _find_rainbow_matches(self):
        """查找包含彩虹元素的特殊匹配"""
        matches = []
        
        # 查找所有彩虹元素
        for row in range(self.grid_rows):
            for col in range(self.grid_cols):
                # 跳过新创建的特殊元素
                if (row, col) in self.newly_created_special:
                    continue
                
                elem = self.grid[row][col]
                if elem and elem.type == 'rainbow':
                    # 检查四个方向是否有相邻的基础元素
                    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
                    for dr, dc in directions:
                        nr, nc = row + dr, col + dc
                        if 0 <= nr < self.grid_rows and 0 <= nc < self.grid_cols:
                            neighbor = self.grid[nr][nc]
                            if neighbor and neighbor.type == 'basic':
                                # 彩虹元素与相邻元素匹配，消除所有该颜色的元素
                                target_color = neighbor.color
                                positions = [(row, col)]  # 彩虹元素本身
                                
                                # 找到所有相同颜色的元素
                                for r in range(self.grid_rows):
                                    for c in range(self.grid_cols):
                                        e = self.grid[r][c]
                                        if e and e.type == 'basic' and e.color == target_color:
                                            positions.append((r, c))
                                
                                if len(positions) > 1:
                                    matches.append({
                                        'positions': positions,
                                        'color': target_color,
                                        'length': len(positions),
                                        'direction': 'rainbow',
                                        'has_rainbow': True
                                    })
                                    return matches  # 只处理第一个彩虹匹配
        
        return matches
    
    def remove_matches(self, matches, is_manual=False):
        """移除匹配的元素并计算分数
        
        Args:
            matches: 匹配列表
            is_manual: 是否为手动匹配（True=玩家交换触发，False=连击自动触发）
        """
        if not matches:
            self.combo_count = 0
            return 0
        
        self.combo_count += 1
        total_score = 0
        special_elements_to_create = []
        additional_removes = []  # 特殊元素激活导致的额外消除
        
        for match in matches:
            positions = match['positions']
            length = match['length']
            color = match['color']
            direction = match['direction']
            
            # 只有手动匹配时才激活特殊元素
            if is_manual:
                # 检查是否为特殊元素组合
                if match.get('direction') == 'combination':
                    special_type = match.get('special_type')
                    center_row, center_col = match.get('combination_center')
                    
                    if special_type == 'bomb_bomb':
                        # 炸弹+炸弹：5×5大爆炸
                        print(f"[组合激活] 炸弹+炸弹 5×5爆炸 at ({center_row}, {center_col})")
                        for dr in range(-2, 3):
                            for dc in range(-2, 3):
                                nr, nc = center_row + dr, center_col + dc
                                if 0 <= nr < self.grid_rows and 0 <= nc < self.grid_cols:
                                    if (nr, nc) not in additional_removes:
                                        additional_removes.append((nr, nc))
                    
                    elif special_type == 'cross_clear':
                        # 横消除+竖消除：十字消除
                        print(f"[组合激活] 十字消除 at ({center_row}, {center_col})")
                        # 消除整行
                        for c in range(self.grid_cols):
                            if (center_row, c) not in additional_removes:
                                additional_removes.append((center_row, c))
                        # 消除整列
                        for r in range(self.grid_rows):
                            if (r, center_col) not in additional_removes:
                                additional_removes.append((r, center_col))
                    
                    elif special_type == 'bomb_row':
                        # 炸弹+横消除：3行爆炸
                        print(f"[组合激活] 3行爆炸 at ({center_row}, {center_col})")
                        for dr in range(-1, 2):
                            nr = center_row + dr
                            if 0 <= nr < self.grid_rows:
                                for c in range(self.grid_cols):
                                    if (nr, c) not in additional_removes:
                                        additional_removes.append((nr, c))
                    
                    elif special_type == 'bomb_column':
                        # 炸弹+竖消除：3列爆炸
                        print(f"[组合激活] 3列爆炸 at ({center_row}, {center_col})")
                        for dc in range(-1, 2):
                            nc = center_col + dc
                            if 0 <= nc < self.grid_cols:
                                for r in range(self.grid_rows):
                                    if (r, nc) not in additional_removes:
                                        additional_removes.append((r, nc))
                    
                    elif special_type == 'double_row':
                        # 横消除+横消除：双行消除
                        print(f"[组合激活] 双行消除 at ({center_row}, {center_col})")
                        for dr in [-1, 0]:
                            nr = center_row + dr
                            if 0 <= nr < self.grid_rows:
                                for c in range(self.grid_cols):
                                    if (nr, c) not in additional_removes:
                                        additional_removes.append((nr, c))
                    
                    elif special_type == 'double_column':
                        # 竖消除+竖消除：双列消除
                        print(f"[组合激活] 双列消除 at ({center_row}, {center_col})")
                        for dc in [-1, 0]:
                            nc = center_col + dc
                            if 0 <= nc < self.grid_cols:
                                for r in range(self.grid_rows):
                                    if (r, nc) not in additional_removes:
                                        additional_removes.append((r, nc))
                
                # 检查匹配中是否包含特殊元素，如果有则激活
                else:
                    for row, col in positions:
                        elem = self.grid[row][col]
                        if elem:
                            if elem.type == 'bomb':
                                # 炸弹：消除周围3×3区域
                                print(f"[炸弹激活] 位置 ({row}, {col})")
                                for dr in range(-1, 2):
                                    for dc in range(-1, 2):
                                        nr, nc = row + dr, col + dc
                                        if 0 <= nr < self.grid_rows and 0 <= nc < self.grid_cols:
                                            if (nr, nc) not in additional_removes:
                                                additional_removes.append((nr, nc))
                            
                            elif elem.type == 'row_clear':
                                # 横向消除：消除整行
                                print(f"[横向消除激活] 行 {row}")
                                for c in range(self.grid_cols):
                                    if (row, c) not in additional_removes:
                                        additional_removes.append((row, c))
                            
                            elif elem.type == 'column_clear':
                                # 纵向消除：消除整列
                                print(f"[纵向消除激活] 列 {col}")
                                for r in range(self.grid_rows):
                                    if (r, col) not in additional_removes:
                                        additional_removes.append((r, col))
            
            # 计算分数
            base_score = SCORE_BASE.get(f'{min(length, 5)}_match', 100)
            combo_bonus = COMBO_MULTIPLIER if self.combo_count > 1 else 1.0
            match_bonus = 1.0 + (length - 3) * 0.2
            score = int(base_score * combo_bonus * match_bonus)
            total_score += score
            
            # 检查是否生成特殊元素（手动和连击都可以生成）
            # 但只有基础元素匹配才生成（排除特殊元素匹配和彩虹匹配）
            if not match.get('has_special', False) and not match.get('has_rainbow', False) and color != 'mixed':
                # 2×2方块匹配生成炸弹
                if direction == 'square':
                    special_elements_to_create.append(('bomb', positions[0], color))
                    print(f"[生成特殊元素] 2×2方块匹配生成炸弹 at {positions[0]}")
                # T型或L型匹配生成彩虹元素
                elif direction in ['t_shape', 'l_shape']:
                    special_elements_to_create.append(('rainbow', positions[0], None))
                    print(f"[生成特殊元素] {match.get('shape_type', 'T/L')}型匹配生成彩虹元素 at {positions[0]}")
                elif length == 4:
                    # 4连生成横竖消除器
                    if direction == 'horizontal':
                        special_elements_to_create.append(('row_clear', positions[0], color))
                        print(f"[生成特殊元素] 横向消除器 at {positions[0]}")
                    else:
                        special_elements_to_create.append(('column_clear', positions[0], color))
                        print(f"[生成特殊元素] 纵向消除器 at {positions[0]}")
                elif length >= 5:
                    # 5连或更多生成彩虹元素
                    special_elements_to_create.append(('rainbow', positions[0], None))
                    print(f"[生成特殊元素] {length}连匹配生成彩虹元素 at {positions[0]}")
        
        # 合并所有要移除的位置
        all_removes = set()
        for match in matches:
            for pos in match['positions']:
                all_removes.add(pos)
        for pos in additional_removes:
            all_removes.add(pos)
        
        # 从移除列表中排除即将生成特殊元素的位置
        special_positions = set()
        for special_type, pos, color in special_elements_to_create:
            special_positions.add(pos)
            if pos in all_removes:
                all_removes.remove(pos)
        
        # 移除元素
        for row, col in all_removes:
            elem = self.grid[row][col]
            if elem:
                # 锁链元素被消除：解除配对元素的锁链
                if elem.is_locked and elem.chain_partner_pos:
                    pr, pc = elem.chain_partner_pos
                    if 0 <= pr < self.grid_rows and 0 <= pc < self.grid_cols:
                        partner = self.grid[pr][pc]
                        if partner:
                            partner.is_locked = False
                            partner.chain_partner_pos = None
                self.grid[row][col] = None
                # 检查相邻障碍物
                self._damage_adjacent_obstacles(row, col)
        
        # 直接创建特殊元素（不需要从上方下落）
        # 但需要考虑下落：如果生成位置下方有空格，应该在最终位置生成
        created_special_elements = []  # 记录新创建的特殊元素
        
        for special_type, pos, color in special_elements_to_create:
            row, col = pos
            
            # 找到该列的最终下落位置
            final_row = row
            for check_row in range(row + 1, self.grid_rows):
                check_elem = self.grid[check_row][col]
                if check_elem is None:
                    # 下方有空格，继续向下
                    final_row = check_row
                elif check_elem and not check_elem.can_move():
                    # 遇到障碍物，停止
                    break
                else:
                    # 遇到其他元素，停止
                    break
            
            # 清除原位置和最终位置的元素
            if self.grid[row][col]:
                self.grid[row][col] = None
            if final_row != row and self.grid[final_row][col]:
                self.grid[final_row][col] = None
            
            # 在最终位置创建特殊元素
            if special_type == 'bomb':
                new_elem = BombElement(col, final_row)
                self.grid[final_row][col] = new_elem
                created_special_elements.append((final_row, col))
                print(f"[生成特殊元素] 炸弹 at ({final_row}, {col})")
            elif special_type == 'row_clear':
                new_elem = RowClearElement(color, col, final_row)
                self.grid[final_row][col] = new_elem
                created_special_elements.append((final_row, col))
                print(f"[生成特殊元素] 横向消除器 at ({final_row}, {col})")
            elif special_type == 'column_clear':
                new_elem = ColumnClearElement(color, col, final_row)
                self.grid[final_row][col] = new_elem
                created_special_elements.append((final_row, col))
                print(f"[生成特殊元素] 纵向消除器 at ({final_row}, {col})")
            elif special_type == 'rainbow':
                new_elem = RainbowElement(col, final_row)
                self.grid[final_row][col] = new_elem
                created_special_elements.append((final_row, col))
                print(f"[生成特殊元素] 彩虹元素 at ({final_row}, {col})")
        
        # 标记新创建的特殊元素，防止它们在本轮被匹配
        self.newly_created_special = created_special_elements
        
        self.score += total_score
        return total_score
    
    def _damage_adjacent_obstacles(self, row, col):
        """对相邻障碍物造成伤害"""
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        
        for dr, dc in directions:
            nr, nc = row + dr, col + dc
            if 0 <= nr < self.grid_rows and 0 <= nc < self.grid_cols:
                elem = self.grid[nr][nc]
                if elem and elem.is_obstacle:
                    destroyed = elem.take_damage()
                    if destroyed:
                        self.grid[nr][nc] = None
    
    def drop_elements(self):
        """元素下落填充"""
        moved = False
        
        for col in range(self.grid_cols):
            # 从下往上扫描
            write_row = self.grid_rows - 1
            
            for read_row in range(self.grid_rows - 1, -1, -1):
                elem = self.grid[read_row][col]
                
                if elem and elem.can_move():
                    if write_row != read_row:
                        self.grid[write_row][col] = elem
                        self.grid[read_row][col] = None
                        elem.y = write_row
                        moved = True
                    write_row -= 1
                elif elem and not elem.can_move():
                    write_row = read_row - 1
        
        return moved
    
    def generate_new_elements(self):
        """生成新元素"""
        for col in range(self.grid_cols):
            # 从上往下检查空位
            for row in range(self.grid_rows):
                if self.grid[row][col] is None:
                    color = random.choice(self.available_colors)
                    new_elem = BasicElement(color, col, row)
                    # 设置初始偏移，让元素从顶部掉下来
                    new_elem.animation_offset_y = -(row + 1) * 60  # 从屏幕上方开始
                    self.grid[row][col] = new_elem
    
    def activate_special_element(self, row, col):
        """激活特殊元素"""
        elem = self.grid[row][col]
        if not elem:
            return []
        
        affected = []
        
        if elem.type == 'bomb':
            # 炸弹：消除周围3x3
            for dr in range(-1, 2):
                for dc in range(-1, 2):
                    nr, nc = row + dr, col + dc
                    if 0 <= nr < self.grid_rows and 0 <= nc < self.grid_cols:
                        affected.append((nr, nc))
        
        elif elem.type == 'row_clear':
            # 横向消除整行
            affected = [(row, c) for c in range(self.grid_cols)]
        
        elif elem.type == 'column_clear':
            # 纵向消除整列
            affected = [(r, col) for r in range(self.grid_rows)]
        
        elif elem.type == 'rainbow':
            # 彩虹：消除所有相同颜色（需要与另一个元素组合）
            pass
        
        # 清除受影响的位置
        for r, c in affected:
            if self.grid[r][c] and self.grid[r][c].can_move():
                self.grid[r][c] = None
        
        return affected
    
    def check_game_over(self, time_expired=False):
        """检查游戏是否结束
        
        Args:
            time_expired: 是否时间耗尽（由main.py传入）
        """
        if self.score >= self.target_score:
            return 'win'
        
        if self.moves_left <= 0:
            return 'lose'
        
        # 检查时间限制
        if time_expired:
            return 'lose'
        
        return None
    
    def has_possible_moves(self):
        """检查是否还有可能的移动"""
        for row in range(self.grid_rows):
            for col in range(self.grid_cols):
                # 尝试与右侧交换
                if col < self.grid_cols - 1:
                    if self._would_create_match(row, col, row, col + 1):
                        return True
                
                # 尝试与下方交换
                if row < self.grid_rows - 1:
                    if self._would_create_match(row, col, row + 1, col):
                        return True
        
        return False
    
    def _would_create_match(self, r1, c1, r2, c2):
        """检查交换是否会产生匹配"""
        elem1 = self.grid[r1][c1]
        elem2 = self.grid[r2][c2]
        
        if not elem1 or not elem2:
            return False
        
        if not elem1.can_move() or not elem2.can_move():
            return False
        
        # 临时交换
        self.grid[r1][c1], self.grid[r2][c2] = elem2, elem1
        
        # 检查匹配
        has_match = len(self.find_matches()) > 0
        
        # 交换回来
        self.grid[r1][c1], self.grid[r2][c2] = elem1, elem2
        
        return has_match
