# -*- coding: utf-8 -*-
"""
游戏元素类定义
包含基础元素、特殊元素和障碍物
PyQt5 版本
"""
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush, QRadialGradient, QFont, QPainterPath
from PyQt5.QtCore import QRectF, QPointF, Qt
from config import ELEMENT_COLORS, CELL_SIZE


class GameElement:
    """游戏元素基类"""
    
    def __init__(self, element_type, color, x, y):
        self.type = element_type  # 'basic', 'bomb', 'rainbow', 'row_clear', 'column_clear'
        self.color = color
        self.x = x
        self.y = y
        self.is_frozen = False
        self.freeze_level = 0
        self.is_obstacle = False
        self.obstacle_health = 0
        self.is_locked = False
        self.chain_partner_pos = None  # 锁链配对位置 (row, col)，仅 chain 类型使用
        self.animation_offset_x = 0
        self.animation_offset_y = 0
        self.scale = 1.0
        self.alpha = 255
        
    def draw(self, painter: QPainter, screen_x: int, screen_y: int):
        """绘制元素"""
        pass
    
    def can_move(self):
        """是否可以移动"""
        return not self.is_obstacle and not self.is_locked


class BasicElement(GameElement):
    """基础元素"""
    
    def __init__(self, color, x, y):
        super().__init__('basic', color, x, y)
        
    def draw(self, painter: QPainter, screen_x: int, screen_y: int):
        """绘制基础元素"""
        if self.color not in ELEMENT_COLORS:
            return
            
        color = ELEMENT_COLORS[self.color]
        size = int(CELL_SIZE * 0.8 * self.scale)
        
        # 计算实际位置（包含动画偏移）
        actual_x = screen_x + self.animation_offset_x
        actual_y = screen_y + self.animation_offset_y
        center_x = actual_x + CELL_SIZE // 2
        center_y = actual_y + CELL_SIZE // 2
        
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 设置透明度
        if self.alpha < 255:
            painter.setOpacity(self.alpha / 255.0)
        
        # 阴影
        shadow_color = QColor(0, 0, 0, 40)
        painter.setBrush(QBrush(shadow_color))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QPointF(center_x, center_y + 2), size // 2 + 2, size // 2 + 2)
        
        # 主体渐变
        gradient = QRadialGradient(center_x - size // 4, center_y - size // 4, size)
        highlight_color = QColor(
            min(255, color.red() + 80),
            min(255, color.green() + 80),
            min(255, color.blue() + 80)
        )
        gradient.setColorAt(0, highlight_color)
        gradient.setColorAt(1, color)
        
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QPointF(center_x, center_y), size // 2, size // 2)
        
        # 高光
        highlight = QColor(255, 255, 255, 180)
        painter.setBrush(QBrush(highlight))
        painter.drawEllipse(QPointF(center_x - size // 6, center_y - size // 6), size // 8, size // 8)
        
        # 冰冻效果
        if self.is_frozen:
            ice_color = QColor(173, 216, 230, 150)
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(ice_color, 3))
            painter.drawEllipse(QPointF(center_x, center_y), size // 2 + 3, size // 2 + 3)

        # 锁链叠加层（覆盖在元素上，不遮挡颜色）
        if self.is_locked:
            self._draw_chain_overlay(painter, center_x, center_y, size)

        painter.restore()

    def _draw_chain_overlay(self, painter, center_x, center_y, size):
        """在元素上叠加锁链装饰"""
        link_size = max(size // 5, 5)
        shadow = QColor(30, 20, 0, 200)
        silver = QColor(230, 230, 230)

        # 带阴影的链环（两个圆圈）
        for offset, color, width in [((0, 0), shadow, 5), ((0, 0), silver, 3)]:
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(color, width))
            painter.drawEllipse(
                QPointF(center_x - link_size + offset[0], center_y - link_size + offset[1]),
                link_size, link_size)
            painter.drawEllipse(
                QPointF(center_x + link_size + offset[0], center_y + link_size + offset[1]),
                link_size, link_size)

        # 连接线
        painter.setPen(QPen(shadow, 5))
        painter.drawLine(
            QPointF(center_x - link_size, center_y - link_size),
            QPointF(center_x + link_size, center_y + link_size))
        painter.setPen(QPen(silver, 3))
        painter.drawLine(
            QPointF(center_x - link_size, center_y - link_size),
            QPointF(center_x + link_size, center_y + link_size))

        # 金锁主体
        lock_w = max(size // 4, 8)
        lock_h = lock_w // 2
        lock_rect = QRectF(center_x - lock_w // 2, center_y - lock_h // 2, lock_w, lock_h)
        painter.setBrush(QBrush(QColor(255, 215, 0)))
        painter.setPen(QPen(QColor(160, 120, 0), 1))
        painter.drawRoundedRect(lock_rect, 3, 3)
        # 锁孔
        painter.setBrush(QBrush(QColor(80, 55, 0)))
        painter.setPen(Qt.NoPen)
        hole_r = max(lock_w // 8, 2)
        painter.drawEllipse(QPointF(center_x, center_y), hole_r, hole_r)


class BombElement(GameElement):
    """炸弹元素"""
    
    def __init__(self, x, y):
        super().__init__('bomb', 'bomb', x, y)
        
    def draw(self, painter: QPainter, screen_x: int, screen_y: int):
        """绘制炸弹"""
        size = int(CELL_SIZE * 0.8 * self.scale)
        actual_x = screen_x + self.animation_offset_x
        actual_y = screen_y + self.animation_offset_y
        center_x = actual_x + CELL_SIZE // 2
        center_y = actual_y + CELL_SIZE // 2
        
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        
        if self.alpha < 255:
            painter.setOpacity(self.alpha / 255.0)
        
        # 黑色炸弹主体
        painter.setBrush(QBrush(QColor(50, 50, 50)))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QPointF(center_x, center_y), size // 2, size // 2)
        
        # 红色爆炸标记
        painter.setBrush(QBrush(QColor(231, 76, 60)))
        painter.drawEllipse(QPointF(center_x, center_y), size // 4, size // 4)
        
        # 引线
        painter.setPen(QPen(QColor(139, 69, 19), 3))
        painter.drawLine(
            QPointF(center_x, center_y - size // 2),
            QPointF(center_x - size // 4, center_y - size // 2 - size // 3)
        )
        
        painter.restore()
        
    def explode(self, grid, position):
        """爆炸效果：消除周围3x3区域"""
        x, y = position
        affected = []
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                nx, ny = x + dx, y + dy
                if 0 <= nx < len(grid[0]) and 0 <= ny < len(grid):
                    affected.append((nx, ny))
        return affected


class RainbowElement(GameElement):
    """彩虹元素"""
    
    def __init__(self, x, y):
        super().__init__('rainbow', 'rainbow', x, y)
        
    def draw(self, painter: QPainter, screen_x: int, screen_y: int):
        """绘制彩虹元素"""
        size = int(CELL_SIZE * 0.8 * self.scale)
        actual_x = screen_x + self.animation_offset_x
        actual_y = screen_y + self.animation_offset_y
        center_x = actual_x + CELL_SIZE // 2
        center_y = actual_y + CELL_SIZE // 2
        
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        
        if self.alpha < 255:
            painter.setOpacity(self.alpha / 255.0)
        
        # 绘制多彩圆环
        colors = [
            QColor(231, 76, 60),
            QColor(241, 196, 15),
            QColor(46, 204, 113),
            QColor(52, 152, 219),
            QColor(155, 89, 182)
        ]
        
        painter.setPen(Qt.NoPen)
        for i, color in enumerate(colors):
            radius = size // 2 - i * (size // 10)
            if radius > 0:
                painter.setBrush(QBrush(color))
                painter.drawEllipse(QPointF(center_x, center_y), radius, radius)
        
        # 中心白色星星效果
        painter.setBrush(QBrush(QColor(255, 255, 255)))
        painter.drawEllipse(QPointF(center_x, center_y), size // 6, size // 6)
        
        painter.restore()


class RowClearElement(GameElement):
    """横向消除器"""
    
    def __init__(self, color, x, y):
        super().__init__('row_clear', color, x, y)
        
    def draw(self, painter: QPainter, screen_x: int, screen_y: int):
        """绘制横向消除器"""
        size = int(CELL_SIZE * 0.8 * self.scale)
        actual_x = screen_x + self.animation_offset_x
        actual_y = screen_y + self.animation_offset_y
        center_x = actual_x + CELL_SIZE // 2
        center_y = actual_y + CELL_SIZE // 2
        
        color = ELEMENT_COLORS.get(self.color, QColor(100, 100, 100))
        
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        
        if self.alpha < 255:
            painter.setOpacity(self.alpha / 255.0)
        
        # 主体圆形
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QPointF(center_x, center_y), size // 2, size // 2)
        
        # 横向箭头
        painter.setPen(QPen(QColor(255, 255, 255), 5))
        painter.drawLine(
            QPointF(center_x - size // 3, center_y),
            QPointF(center_x + size // 3, center_y)
        )
        
        # 箭头头部
        arrow_path = QPainterPath()
        arrow_path.moveTo(center_x + size // 3, center_y)
        arrow_path.lineTo(center_x + size // 4, center_y - size // 8)
        arrow_path.lineTo(center_x + size // 4, center_y + size // 8)
        arrow_path.closeSubpath()
        
        painter.setBrush(QBrush(QColor(255, 255, 255)))
        painter.setPen(Qt.NoPen)
        painter.drawPath(arrow_path)
        
        painter.restore()


class ColumnClearElement(GameElement):
    """纵向消除器"""
    
    def __init__(self, color, x, y):
        super().__init__('column_clear', color, x, y)
        
    def draw(self, painter: QPainter, screen_x: int, screen_y: int):
        """绘制纵向消除器"""
        size = int(CELL_SIZE * 0.8 * self.scale)
        actual_x = screen_x + self.animation_offset_x
        actual_y = screen_y + self.animation_offset_y
        center_x = actual_x + CELL_SIZE // 2
        center_y = actual_y + CELL_SIZE // 2
        
        color = ELEMENT_COLORS.get(self.color, QColor(100, 100, 100))
        
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        
        if self.alpha < 255:
            painter.setOpacity(self.alpha / 255.0)
        
        # 主体圆形
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QPointF(center_x, center_y), size // 2, size // 2)
        
        # 纵向箭头
        painter.setPen(QPen(QColor(255, 255, 255), 5))
        painter.drawLine(
            QPointF(center_x, center_y - size // 3),
            QPointF(center_x, center_y + size // 3)
        )
        
        # 箭头头部
        arrow_path = QPainterPath()
        arrow_path.moveTo(center_x, center_y + size // 3)
        arrow_path.lineTo(center_x - size // 8, center_y + size // 4)
        arrow_path.lineTo(center_x + size // 8, center_y + size // 4)
        arrow_path.closeSubpath()
        
        painter.setBrush(QBrush(QColor(255, 255, 255)))
        painter.setPen(Qt.NoPen)
        painter.drawPath(arrow_path)
        
        painter.restore()


class ObstacleElement(GameElement):
    """障碍物元素"""
    
    def __init__(self, obstacle_type, x, y, health=1):
        super().__init__('obstacle', obstacle_type, x, y)
        self.is_obstacle = True
        self.obstacle_health = health
        self.obstacle_type = obstacle_type  # 'stone', 'ice', 'chain'
        
        # 冰块：同步冻结状态字段与 obstacle_health
        if obstacle_type == 'ice':
            self.is_frozen = True
            self.freeze_level = health
        
    def draw(self, painter: QPainter, screen_x: int, screen_y: int):
        """绘制障碍物"""
        size = int(CELL_SIZE * 0.9)
        actual_x = screen_x + self.animation_offset_x
        actual_y = screen_y + self.animation_offset_y
        center_x = actual_x + CELL_SIZE // 2
        center_y = actual_y + CELL_SIZE // 2
        
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        
        if self.obstacle_type == 'stone':
            # 石头 - 阴影
            painter.setBrush(QBrush(QColor(60, 60, 60)))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(QPointF(center_x + 2, center_y + 2), size // 2, size // 2)
            
            # 石头 - 主体
            gradient = QRadialGradient(center_x - size // 4, center_y - size // 4, size)
            gradient.setColorAt(0, QColor(180, 180, 180))
            gradient.setColorAt(1, QColor(100, 100, 100))
            painter.setBrush(QBrush(gradient))
            painter.drawEllipse(QPointF(center_x, center_y), size // 2, size // 2)
            
            # 边框
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(QColor(70, 70, 70), 3))
            painter.drawEllipse(QPointF(center_x, center_y), size // 2, size // 2)
            
            # 高光
            painter.setBrush(QBrush(QColor(220, 220, 220)))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(QPointF(center_x - size // 6, center_y - size // 6), size // 8, size // 8)
            
            # 显示生命值
            if self.obstacle_health > 1:
                font = QFont("Arial", 20)
                font.setBold(True)
                painter.setFont(font)
                painter.setPen(QPen(QColor(255, 255, 255)))
                painter.drawText(QRectF(actual_x, actual_y, CELL_SIZE, CELL_SIZE), 
                               Qt.AlignCenter, str(self.obstacle_health))
            
        elif self.obstacle_type == 'ice':
            # 冰块
            ice_color = QColor(173, 216, 230)
            rect = QRectF(actual_x + 5, actual_y + 5, size - 10, size - 10)
            
            painter.setBrush(QBrush(ice_color))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(rect, 8, 8)
            
            # 边框
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(QColor(80, 130, 200), 4))
            painter.drawRoundedRect(rect, 8, 8)
            
            # 高光
            highlight_rect = QRectF(rect.x() + 5, rect.y() + 5, rect.width() // 3, rect.height() // 3)
            painter.setBrush(QBrush(QColor(240, 250, 255)))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(highlight_rect, 4, 4)
            
            # 显示冰层数
            if self.obstacle_health > 1:
                font = QFont("Arial", 18)
                font.setBold(True)
                painter.setFont(font)
                painter.setPen(QPen(QColor(255, 255, 255)))
                painter.drawText(QRectF(actual_x, actual_y, CELL_SIZE, CELL_SIZE),
                               Qt.AlignCenter, str(self.obstacle_health))
                
        elif self.obstacle_type == 'chain':
            # 不画背景，直接在格子上叠加链条装饰，让底色完全透出
            chain_color = QColor(220, 220, 220)
            shadow_color = QColor(60, 60, 60, 180)
            link_size = size // 5

            # 链环（两个圆圈，带阴影增强可见性）
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(shadow_color, 5))
            painter.drawEllipse(QPointF(center_x - link_size, center_y - link_size), link_size, link_size)
            painter.drawEllipse(QPointF(center_x + link_size, center_y + link_size), link_size, link_size)
            painter.setPen(QPen(chain_color, 3))
            painter.drawEllipse(QPointF(center_x - link_size, center_y - link_size), link_size, link_size)
            painter.drawEllipse(QPointF(center_x + link_size, center_y + link_size), link_size, link_size)

            # 链环连接线
            painter.setPen(QPen(shadow_color, 5))
            painter.drawLine(
                QPointF(center_x - link_size, center_y - link_size),
                QPointF(center_x + link_size, center_y + link_size)
            )
            painter.setPen(QPen(chain_color, 3))
            painter.drawLine(
                QPointF(center_x - link_size, center_y - link_size),
                QPointF(center_x + link_size, center_y + link_size)
            )

            # 金锁图标（居中，小尺寸）
            lock_size = size // 4
            lock_rect = QRectF(center_x - lock_size // 2, center_y - lock_size // 4,
                               lock_size, lock_size // 2)
            painter.setBrush(QBrush(QColor(255, 215, 0)))
            painter.setPen(QPen(QColor(180, 140, 0), 1))
            painter.drawRoundedRect(lock_rect, 3, 3)

            # 锁孔
            painter.setBrush(QBrush(QColor(80, 60, 0)))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(QPointF(center_x, center_y), lock_size // 6, lock_size // 6)

            # 显示锁链层数
            if self.obstacle_health > 1:
                font = QFont("Arial", 13)
                font.setBold(True)
                painter.setFont(font)
                painter.setPen(QPen(QColor(255, 240, 80)))
                painter.drawText(QRectF(actual_x, actual_y + size * 0.55, CELL_SIZE, CELL_SIZE * 0.4),
                                 Qt.AlignCenter, str(self.obstacle_health))
        
        painter.restore()
    
    def take_damage(self):
        """受到伤害"""
        self.obstacle_health -= 1
        # 冰块：同步冻结层数与 obstacle_health
        if self.obstacle_type == 'ice':
            self.freeze_level = self.obstacle_health
            if self.obstacle_health <= 0:
                self.is_frozen = False
                self.freeze_level = 0
        return self.obstacle_health <= 0
