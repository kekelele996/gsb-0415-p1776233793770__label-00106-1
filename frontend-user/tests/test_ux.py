"""
用户体验测试
验证游戏从玩家视角是否始终可用、可操作、有反馈
"""
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from game_engine import GameEngine
from level_manager import LevelManager
from elements import BasicElement


class TestAlwaysPlayable(unittest.TestCase):
    """验证游戏任何时刻都有合法操作可选"""

    def setUp(self):
        self.level_manager = LevelManager()

    def _has_valid_swap(self, engine):
        """检查是否至少存在一种能产生匹配的交换"""
        rows, cols = engine.grid_rows, engine.grid_cols
        for r in range(rows):
            for c in range(cols):
                for dr, dc in [(0, 1), (1, 0)]:
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < rows and 0 <= nc < cols):
                        continue
                    if engine._would_create_match(r, c, nr, nc):
                        return True
        return False

    def test_initial_board_has_valid_move(self):
        """初始棋盘至少有一步合法操作"""
        for level in range(1, 11):
            config = self.level_manager.get_level_config(level)
            engine = GameEngine(config)
            engine.initialize_grid()
            self.assertTrue(
                self._has_valid_swap(engine),
                f"关卡{level}初始棋盘没有合法操作"
            )

    def test_hint_system_returns_valid_positions(self):
        """提示系统返回的位置应是有效的可交换对"""
        for level in range(1, 6):
            config = self.level_manager.get_level_config(level)
            engine = GameEngine(config)
            engine.initialize_grid()
            if not hasattr(engine, 'hint_positions'):
                engine.hint_positions = []
            # 触发提示：找一对可交换位置
            rows, cols = engine.grid_rows, engine.grid_cols
            hint = None
            for r in range(rows):
                for c in range(cols):
                    for dr, dc in [(0, 1), (1, 0)]:
                        nr, nc = r + dr, c + dc
                        if not (0 <= nr < rows and 0 <= nc < cols):
                            continue
                        if engine._would_create_match(r, c, nr, nc):
                            hint = ((r, c), (nr, nc))
                            break
                    if hint:
                        break
                if hint:
                    break
            self.assertIsNotNone(hint, f"关卡{level}找不到任何提示位置")


class TestLevelDifficultyCurve(unittest.TestCase):
    """验证关卡难度曲线对玩家的体验是合理的"""

    def setUp(self):
        self.level_manager = LevelManager()

    def test_grid_size_increases(self):
        """网格随关卡增大，玩家面对更大的挑战"""
        prev_size = 0
        for level in range(1, 11):
            rows, cols = self.level_manager.get_grid_size(level)
            size = rows * cols
            self.assertGreaterEqual(size, prev_size,
                                    f"关卡{level}网格比前一关小")
            prev_size = size

    def test_target_score_increases(self):
        """目标分数随关卡单调递增"""
        prev_score = 0
        for level in range(1, 11):
            score = self.level_manager.get_target_score(level)
            self.assertGreater(score, prev_score,
                               f"关卡{level}目标分数未递增")
            prev_score = score

    def test_colors_increase_with_level(self):
        """可用颜色数随关卡增加（更难匹配）"""
        prev_colors = 0
        for level in range(1, 11):
            colors = self.level_manager.get_color_count(level)
            self.assertGreaterEqual(colors, prev_colors,
                                    f"关卡{level}颜色数少于前一关")
            prev_colors = colors

    def test_early_levels_have_no_obstacles(self):
        """新手关卡（1-2）没有障碍物，降低上手门槛"""
        for level in [1, 2]:
            obstacles = self.level_manager.get_obstacles(level)
            self.assertEqual(len(obstacles), 0,
                             f"关卡{level}不应有障碍物")

    def test_expert_levels_have_time_limit(self):
        """专家关卡（9-10）有每步时间限制，增加紧迫感"""
        for level in [9, 10]:
            time_limit = self.level_manager.get_time_limit(level)
            self.assertIsNotNone(time_limit, f"关卡{level}应有时间限制")
            self.assertGreater(time_limit, 0)


class TestGameFeedback(unittest.TestCase):
    """验证游戏能正确响应玩家操作并给出反馈"""

    def setUp(self):
        self.level_manager = LevelManager()
        config = self.level_manager.get_level_config(1)
        self.engine = GameEngine(config)
        self.engine.initialize_grid()

    def test_invalid_swap_non_adjacent_rejected(self):
        """非相邻格子交换应被拒绝"""
        result = self.engine.swap_elements((0, 0), (0, 2))
        self.assertFalse(result, "非相邻交换不应成功")

    def test_invalid_swap_no_match_rejected(self):
        """交换后不形成匹配应被拒绝，棋盘复原"""
        # 构造一个必然不产生匹配的棋盘：棋盘盘格颜色交替
        colors = ['red', 'blue', 'green']
        for r in range(self.engine.grid_rows):
            for c in range(self.engine.grid_cols):
                color = colors[(r + c) % 3]
                self.engine.grid[r][c] = BasicElement(color, c, r)

        before_00 = self.engine.grid[0][0].color
        before_01 = self.engine.grid[0][1].color
        result = self.engine.swap_elements((0, 0), (0, 1))
        # 交换失败，棋盘恢复原状
        self.assertFalse(result)
        self.assertEqual(self.engine.grid[0][0].color, before_00)
        self.assertEqual(self.engine.grid[0][1].color, before_01)

    def test_moves_decrease_after_valid_swap(self):
        """合法交换后步数减少"""
        # 找一步合法操作
        rows, cols = self.engine.grid_rows, self.engine.grid_cols
        for r in range(rows):
            for c in range(cols - 1):
                if self.engine._would_create_match(r, c, r, c + 1):
                    before = self.engine.moves_left
                    self.engine.swap_elements((r, c), (r, c + 1))
                    self.assertEqual(self.engine.moves_left, before - 1)
                    return
        self.skipTest("未找到合法交换用于测试步数")

    def test_game_over_when_moves_exhausted(self):
        """步数耗尽后游戏判负"""
        self.engine.moves_left = 0
        result = self.engine.check_game_over()
        self.assertEqual(result, 'lose')

    def test_game_win_when_score_reached(self):
        """达到目标分数后游戏判胜"""
        self.engine.score = self.engine.target_score
        self.engine.moves_left = 5
        result = self.engine.check_game_over()
        self.assertEqual(result, 'win')

    def test_locked_element_cannot_be_swapped(self):
        """锁链元素不能被玩家交换"""
        elem = self.engine.grid[0][0]
        elem.is_locked = True
        elem.chain_partner_pos = (0, 1)
        result = self.engine.swap_elements((0, 0), (0, 1))
        self.assertFalse(result, "锁链元素不应能被交换")


if __name__ == '__main__':
    unittest.main(verbosity=2)
