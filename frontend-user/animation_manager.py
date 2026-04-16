# -*- coding: utf-8 -*-
"""
动画管理系统
负责管理所有游戏动画和粒子效果
PyQt5 版本
"""
from PyQt5.QtGui import QPainter, QColor, QFont, QPen, QBrush
from PyQt5.QtCore import QPointF, Qt
import random
import math
from config import ANIMATION_SWAP, ANIMATION_REMOVE, ANIMATION_DROP, get_font_family


class Animation:
    """动画基类"""
    
    def __init__(self, duration):
        self.duration = duration
        self.elapsed = 0
        self.finished = False
    
    def update(self, dt):
        """更新动画"""
        self.elapsed += dt * 1000  # 转换为毫秒
        if self.elapsed >= self.duration:
            self.finished = True
        return not self.finished
    
    def get_progress(self):
        """获取动画进度 (0.0 - 1.0)"""
        return min(1.0, self.elapsed / self.duration)


class SwapAnimation(Animation):
    """交换动画"""
    
    def __init__(self, elem1, elem2, pos1, pos2, cell_size):
        super().__init__(ANIMATION_SWAP)
        self.elem1 = elem1
        self.elem2 = elem2
        self.cell_size = cell_size
        
        # pos格式: (row, col)
        row1, col1 = pos1
        row2, col2 = pos2
        
        # elem1: 现在在pos2，需要从pos1视觉位置开始
        self.elem1_start_dx = (col1 - col2) * cell_size
        self.elem1_start_dy = (row1 - row2) * cell_size
        
        # elem2: 现在在pos1，需要从pos2视觉位置开始
        self.elem2_start_dx = (col2 - col1) * cell_size
        self.elem2_start_dy = (row2 - row1) * cell_size
    
    def update(self, dt):
        if super().update(dt):
            progress = self.get_progress()
            eased = self._ease_in_out(progress)
            
            self.elem1.animation_offset_x = self.elem1_start_dx * (1 - eased)
            self.elem1.animation_offset_y = self.elem1_start_dy * (1 - eased)
            
            self.elem2.animation_offset_x = self.elem2_start_dx * (1 - eased)
            self.elem2.animation_offset_y = self.elem2_start_dy * (1 - eased)
            
            return True
        else:
            self.elem1.animation_offset_x = 0
            self.elem1.animation_offset_y = 0
            self.elem2.animation_offset_x = 0
            self.elem2.animation_offset_y = 0
            return False
    
    def _ease_in_out(self, t):
        """缓动函数 - 慢进慢出"""
        return t * t * (3 - 2 * t)


class FailedSwapAnimation(Animation):
    """失败的交换动画"""
    
    def __init__(self, elem1, elem2, pos1, pos2, cell_size):
        super().__init__(ANIMATION_SWAP * 0.5)
        self.elem1 = elem1
        self.elem2 = elem2
        self.cell_size = cell_size
        
        row1, col1 = pos1
        row2, col2 = pos2
        
        self.elem1_dx = (col2 - col1) * cell_size
        self.elem1_dy = (row2 - row1) * cell_size
        
        self.elem2_dx = (col1 - col2) * cell_size
        self.elem2_dy = (row1 - row2) * cell_size
    
    def update(self, dt):
        if super().update(dt):
            progress = self.get_progress()
            
            if progress < 0.5:
                eased = self._ease_in_out(progress * 2)
            else:
                eased = self._ease_in_out((1 - progress) * 2)
            
            self.elem1.animation_offset_x = self.elem1_dx * eased
            self.elem1.animation_offset_y = self.elem1_dy * eased
            
            self.elem2.animation_offset_x = self.elem2_dx * eased
            self.elem2.animation_offset_y = self.elem2_dy * eased
            
            return True
        else:
            self.elem1.animation_offset_x = 0
            self.elem1.animation_offset_y = 0
            self.elem2.animation_offset_x = 0
            self.elem2.animation_offset_y = 0
            return False
    
    def _ease_in_out(self, t):
        return t * t * (3 - 2 * t)


class RemoveAnimation(Animation):
    """消除动画"""
    
    def __init__(self, elements):
        super().__init__(ANIMATION_REMOVE)
        self.elements = elements
    
    def update(self, dt):
        if super().update(dt):
            progress = self.get_progress()
            
            for elem in self.elements:
                elem.scale = 1.0 - progress
                elem.alpha = int(255 * (1.0 - progress))
            
            return True
        return False


class DropAnimation(Animation):
    """下落动画"""
    
    def __init__(self, element, start_y, end_y, cell_size):
        distance = abs(end_y - start_y)
        super().__init__(ANIMATION_DROP * distance)
        self.element = element
        self.start_y = start_y
        self.end_y = end_y
        self.cell_size = cell_size
        self.total_distance = (end_y - start_y) * cell_size
        
        self.start_x = None
        self.end_x = None
    
    def update(self, dt):
        if super().update(dt):
            progress = self.get_progress()
            eased = self._ease_out_bounce(progress)
            
            self.element.animation_offset_y = self.total_distance * (eased - 1)
            
            if self.start_x is not None and self.end_x is not None:
                horizontal_distance = (self.end_x - self.start_x) * self.cell_size
                self.element.animation_offset_x = horizontal_distance * (eased - 1)
            
            return True
        else:
            self.element.animation_offset_y = 0
            self.element.animation_offset_x = 0
            return False
    
    def _ease_out_bounce(self, t):
        if t < 0.5:
            return 2 * t * t
        else:
            return 1 - pow(-2 * t + 2, 2) / 2


class Particle:
    """粒子类"""
    
    def __init__(self, x, y, color, velocity, lifetime):
        self.x = x
        self.y = y
        self.color = color  # (r, g, b) tuple
        self.vx, self.vy = velocity
        self.lifetime = lifetime
        self.age = 0
        self.size = random.randint(3, 8)
        self.alpha = 255
    
    def update(self, dt):
        """更新粒子"""
        self.age += dt
        if self.age >= self.lifetime:
            return False
        
        self.x += self.vx * dt * 60
        self.y += self.vy * dt * 60
        self.vy += 300 * dt
        
        progress = self.age / self.lifetime
        self.alpha = int(255 * (1 - progress))
        self.size = max(1, int(self.size * (1 - progress * 0.5)))
        
        return True
    
    def draw(self, painter: QPainter):
        """绘制粒子"""
        if self.alpha > 0:
            painter.save()
            painter.setRenderHint(QPainter.Antialiasing)
            
            color = QColor(self.color[0], self.color[1], self.color[2], self.alpha)
            painter.setBrush(QBrush(color))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(QPointF(self.x, self.y), self.size, self.size)
            
            painter.restore()


class ParticleSystem:
    """粒子系统"""
    
    def __init__(self):
        self.particles = []
    
    def emit_match(self, x, y, color, count=10):
        """发射匹配消除粒子"""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(50, 150)
            velocity = (math.cos(angle) * speed, math.sin(angle) * speed - 100)
            lifetime = random.uniform(0.5, 1.0)
            
            self.particles.append(Particle(x, y, color, velocity, lifetime))
    
    def emit_explosion(self, x, y, count=20):
        """发射爆炸粒子"""
        colors = [(255, 200, 0), (255, 150, 0), (255, 100, 0), (255, 50, 0)]
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(100, 300)
            velocity = (math.cos(angle) * speed, math.sin(angle) * speed)
            lifetime = random.uniform(0.3, 0.8)
            color = random.choice(colors)
            
            self.particles.append(Particle(x, y, color, velocity, lifetime))
    
    def emit_combo(self, x, y, combo_count):
        """发射连击粒子"""
        colors = [(255, 215, 0), (255, 255, 0), (255, 200, 100)]
        count = min(30, combo_count * 8)
        
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(80, 200)
            velocity = (math.cos(angle) * speed, math.sin(angle) * speed - 50)
            lifetime = random.uniform(0.6, 1.2)
            color = random.choice(colors)
            
            self.particles.append(Particle(x, y, color, velocity, lifetime))
    
    def update(self, dt):
        """更新所有粒子"""
        self.particles = [p for p in self.particles if p.update(dt)]
    
    def draw(self, painter: QPainter):
        """绘制所有粒子"""
        for particle in self.particles:
            particle.draw(painter)
    
    def clear(self):
        """清除所有粒子"""
        self.particles.clear()


class AnimationManager:
    """动画管理器"""
    
    def __init__(self):
        self.animations = []
        self.particle_system = ParticleSystem()
        self.combo_texts = []
    
    def add_animation(self, animation):
        """添加动画"""
        self.animations.append(animation)
    
    def add_combo_text(self, x, y, combo_count):
        """添加连击文字动画"""
        self.combo_texts.append({
            'x': x,
            'y': y,
            'combo': combo_count,
            'age': 0,
            'lifetime': 1.5
        })
    
    def update(self, dt):
        """更新所有动画"""
        self.animations = [anim for anim in self.animations if anim.update(dt)]
        self.particle_system.update(dt)
        
        for text in self.combo_texts:
            text['age'] += dt
        self.combo_texts = [t for t in self.combo_texts if t['age'] < t['lifetime']]
    
    def draw(self, painter: QPainter):
        """绘制粒子效果和连击文字"""
        self.particle_system.draw(painter)
        
        # 绘制连击文字
        for text in self.combo_texts:
            progress = text['age'] / text['lifetime']
            
            # 缓动
            if progress < 0.3:
                scale = 1.0 + progress * 3
            elif progress < 0.7:
                scale = 1.9
            else:
                scale = 1.9 - (progress - 0.7) * 3
            
            alpha = int(255 * (1 - progress))
            y_offset = -progress * 100
            
            font_size = int(60 * scale)
            font = QFont(get_font_family(), font_size)
            font.setBold(True)
            
            painter.save()
            painter.setFont(font)
            
            combo_text = f"连锁 x{text['combo']}!"
            
            # 阴影
            painter.setPen(QPen(QColor(0, 0, 0, alpha // 2)))
            painter.drawText(
                QPointF(text['x'] + 3 - len(combo_text) * font_size // 4, text['y'] + y_offset + 3),
                combo_text
            )
            
            # 主文字
            painter.setPen(QPen(QColor(255, 215, 0, alpha)))
            painter.drawText(
                QPointF(text['x'] - len(combo_text) * font_size // 4, text['y'] + y_offset),
                combo_text
            )
            
            painter.restore()
    
    def is_animating(self):
        """是否有动画正在播放"""
        return len(self.animations) > 0
    
    def clear(self):
        """清除所有动画"""
        self.animations.clear()
        self.particle_system.clear()
        self.combo_texts.clear()
