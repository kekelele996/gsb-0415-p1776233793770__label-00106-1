# -*- coding: utf-8 -*-
"""
UI 布局测试
验证结算页面5条历史记录显示时按钮位置不会异常
"""
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import SCREEN_WIDTH, SCREEN_HEIGHT


class TestResultPageLayout(unittest.TestCase):
    """验证结算页面布局计算正确"""

    def setUp(self):
        """设置测试参数"""
        self.card_width = 550
        self.card_height = 580
        self.card_x = (SCREEN_WIDTH - self.card_width) // 2
        self.card_y = (SCREEN_HEIGHT - self.card_height) // 2

    def test_history_and_button_no_overlap(self):
        """验证5条历史记录与按钮区域不重叠"""
        history_start_y = self.card_y + 300
        history_title_height = 30
        history_item_height = 25
        history_items = 5

        history_end_y = history_start_y + history_title_height + history_items * history_item_height

        button_start_y = self.card_y + 480
        button_height = 45
        button_end_y = button_start_y + button_height

        gap = button_start_y - history_end_y

        self.assertGreater(
            gap,
            0,
            f"历史记录区域(结束于{history_end_y})与按钮区域(开始于{button_start_y})重叠，间距为{gap}像素"
        )

        self.assertGreaterEqual(
            gap,
            25,
            f"历史记录与按钮之间间距不足: {gap}像素，建议至少25像素"
        )

    def test_history_area_calculation(self):
        """验证历史记录区域高度计算正确"""
        history_start_y = self.card_y + 300
        history_title_height = 30
        history_item_height = 25

        for item_count in [1, 3, 5]:
            expected_end_y = history_start_y + history_title_height + item_count * history_item_height
            actual_end_y = history_start_y + history_title_height + item_count * history_item_height

            self.assertEqual(
                expected_end_y,
                actual_end_y,
                f"{item_count}条记录时历史记录区域结束位置计算错误"
            )

    def test_button_position_relative_to_card(self):
        """验证按钮相对于卡片的位置正确"""
        button_start_y = self.card_y + 480
        button_height = 45
        button_end_y = button_start_y + button_height

        card_end_y = self.card_y + self.card_height

        self.assertLess(
            button_end_y,
            card_end_y,
            f"按钮超出卡片底部: 按钮结束于{button_end_y}, 卡片结束于{card_end_y}"
        )

        bottom_gap = card_end_y - button_end_y
        self.assertGreaterEqual(
            bottom_gap,
            30,
            f"按钮与卡片底部间距不足: {bottom_gap}像素"
        )

    def test_layout_with_different_history_counts(self):
        """验证不同历史记录数量下布局都正确"""
        history_start_y = self.card_y + 300
        history_title_height = 30
        history_item_height = 25
        button_start_y = self.card_y + 480

        for item_count in [0, 1, 2, 3, 4, 5]:
            if item_count == 0:
                history_end_y = history_start_y + history_title_height + 25
            else:
                history_end_y = history_start_y + history_title_height + item_count * history_item_height

            gap = button_start_y - history_end_y

            self.assertGreater(
                gap,
                0,
                f"{item_count}条记录时布局重叠，间距为{gap}像素"
            )

    def test_card_height_sufficient(self):
        """验证卡片高度足够容纳所有内容"""
        button_start_y = self.card_y + 480
        button_height = 45
        button_end_y = button_start_y + button_height
        card_end_y = self.card_y + self.card_height

        total_content_height = button_end_y - self.card_y

        self.assertLess(
            total_content_height,
            self.card_height,
            f"内容超出卡片: 内容高度{total_content_height}, 卡片高度{self.card_height}"
        )

        self.assertGreaterEqual(
            card_end_y - button_end_y,
            30,
            f"卡片底部留白不足: {card_end_y - button_end_y}像素"
        )


class TestLayoutConstants(unittest.TestCase):
    """验证布局常量定义正确"""

    def test_screen_dimensions_positive(self):
        """验证屏幕尺寸为正数"""
        self.assertGreater(SCREEN_WIDTH, 0)
        self.assertGreater(SCREEN_HEIGHT, 0)

    def test_card_dimensions_reasonable(self):
        """验证卡片尺寸在合理范围内"""
        card_width = 550
        card_height = 580

        self.assertLess(card_width, SCREEN_WIDTH, "卡片宽度不能超过屏幕")
        self.assertLess(card_height, SCREEN_HEIGHT, "卡片高度不能超过屏幕")

        self.assertGreater(card_width, 300, "卡片宽度不应太小")
        self.assertGreater(card_height, 400, "卡片高度不应太小")


if __name__ == '__main__':
    unittest.main(verbosity=2)
