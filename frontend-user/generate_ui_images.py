"""
生成UI图片资源
包括时钟图标、暂停图标、星星图标和帮助界面图片
"""
import pygame
import os

# 确保目录存在
os.makedirs('assets/images', exist_ok=True)

def generate_clock_icon():
    """生成时钟图标（2x抗锯齿）"""
    size = 64  # 2x尺寸
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    
    center = (size // 2, size // 2)
    radius = size // 2 - 4
    
    # 外圈
    pygame.draw.circle(surface, (255, 200, 0), center, radius, 6)
    
    # 时针（指向12点）
    pygame.draw.line(surface, (255, 200, 0), center, 
                    (center[0], center[1] - radius + 16), 6)
    
    # 分针（指向3点）
    pygame.draw.line(surface, (255, 200, 0), center,
                    (center[0] + radius - 16, center[1]), 4)
    
    # 中心点
    pygame.draw.circle(surface, (255, 200, 0), center, 6)
    
    # 缩小到原始尺寸（抗锯齿）
    final_surface = pygame.transform.smoothscale(surface, (32, 32))
    
    pygame.image.save(final_surface, 'assets/images/clock_icon.png')
    print("✓ 生成时钟图标: assets/images/clock_icon.png")

def generate_pause_icon():
    """生成暂停图标（2x抗锯齿）"""
    size = 96  # 2x尺寸
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    
    center = (size // 2, size // 2)
    
    # 两个竖条
    bar_width = 16
    bar_height = 60
    gap = 12
    
    # 左边的竖条
    left_rect = pygame.Rect(center[0] - gap - bar_width, center[1] - bar_height // 2,
                           bar_width, bar_height)
    pygame.draw.rect(surface, (52, 73, 94), left_rect, border_radius=4)
    
    # 右边的竖条
    right_rect = pygame.Rect(center[0] + gap, center[1] - bar_height // 2,
                            bar_width, bar_height)
    pygame.draw.rect(surface, (52, 73, 94), right_rect, border_radius=4)
    
    # 缩小到原始尺寸（抗锯齿）
    final_surface = pygame.transform.smoothscale(surface, (48, 48))
    
    pygame.image.save(final_surface, 'assets/images/pause_icon.png')
    print("✓ 生成暂停图标: assets/images/pause_icon.png")

def generate_star_icon():
    """生成星星图标（2x抗锯齿）"""
    size = 80  # 2x尺寸
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    
    center = (size // 2, size // 2)
    
    # 五角星的点
    import math
    points = []
    for i in range(5):
        # 外点
        angle = math.pi / 2 + i * 2 * math.pi / 5
        x = center[0] + (size // 2 - 4) * math.cos(angle)
        y = center[1] - (size // 2 - 4) * math.sin(angle)
        points.append((x, y))
        
        # 内点
        angle = math.pi / 2 + (i + 0.5) * 2 * math.pi / 5
        x = center[0] + (size // 4) * math.cos(angle)
        y = center[1] - (size // 4) * math.sin(angle)
        points.append((x, y))
    
    # 绘制填充的星星
    pygame.draw.polygon(surface, (255, 215, 0), points)
    pygame.draw.polygon(surface, (218, 165, 32), points, 3)  # 边框
    
    # 缩小到原始尺寸（抗锯齿）
    final_surface = pygame.transform.smoothscale(surface, (40, 40))
    
    pygame.image.save(final_surface, 'assets/images/star_filled.png')
    print("✓ 生成星星图标（填充）: assets/images/star_filled.png")
    
    # 生成空心星星
    surface_empty = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.polygon(surface_empty, (200, 200, 200), points)
    pygame.draw.polygon(surface_empty, (150, 150, 150), points, 4)
    
    # 缩小到原始尺寸（抗锯齿）
    final_surface_empty = pygame.transform.smoothscale(surface_empty, (40, 40))
    
    pygame.image.save(final_surface_empty, 'assets/images/star_empty.png')
    print("✓ 生成星星图标（空心）: assets/images/star_empty.png")

def generate_help_image():
    """生成帮助界面图片（使用元素图片）"""
    width = 800
    height = 700  # 增加高度以容纳所有内容
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    
    # 背景
    surface.fill((240, 240, 250))
    
    # 字体 - 使用系统中文字体
    pygame.font.init()
    
    # 尝试加载中文字体
    chinese_fonts = ['microsoftyahei', 'microsoft yahei', 'simhei', 'simsun', 'kaiti']
    font_name = None
    for fname in chinese_fonts:
        try:
            test_font = pygame.font.SysFont(fname, 24)
            test_surface = test_font.render('测试', True, (0, 0, 0))
            if test_surface.get_width() > 10:
                font_name = fname
                print(f"✓ 使用字体: {fname}")
                break
        except:
            continue
    
    if font_name:
        title_font = pygame.font.SysFont(font_name, 44, bold=True)  # 稍微缩小标题
        subtitle_font = pygame.font.SysFont(font_name, 28, bold=True)  # 稍微缩小副标题
        normal_font = pygame.font.SysFont(font_name, 24)
        small_font = pygame.font.SysFont(font_name, 20)
    else:
        print("⚠ 未找到中文字体，使用默认字体")
        title_font = pygame.font.Font(None, 44)
        subtitle_font = pygame.font.Font(None, 28)
        normal_font = pygame.font.Font(None, 24)
        small_font = pygame.font.Font(None, 20)
    
    # 导入元素绘制
    from config import CELL_SIZE, ELEMENT_COLORS
    
    # 标题
    title = title_font.render('游戏帮助', True, (52, 73, 94))
    surface.blit(title, (width // 2 - title.get_width() // 2, 15))
    
    y = 70
    
    # 基础玩法
    section = subtitle_font.render('基础玩法', True, (41, 128, 185))
    surface.blit(section, (40, y))
    y += 35
    
    text = small_font.render('交换相邻元素，使三个或更多相同颜色连成一线', True, (52, 73, 94))
    surface.blit(text, (60, y))
    y += 40
    
    # 特殊元素（使用实际元素图片）
    section = subtitle_font.render('特殊元素', True, (41, 128, 185))
    surface.blit(section, (40, y))
    y += 35
    
    # 绘制炸弹元素
    elem_size = 32  # 稍微缩小元素尺寸
    x_offset = 60
    
    # 炸弹
    draw_bomb_element(surface, x_offset, y, elem_size)
    text = normal_font.render('炸弹', True, (52, 73, 94))
    surface.blit(text, (x_offset + elem_size + 10, y + 3))
    desc = small_font.render('2×2方块匹配生成，消除3×3区域', True, (127, 140, 141))
    surface.blit(desc, (x_offset + elem_size + 75, y + 6))
    y += 38
    
    # 彩虹
    draw_rainbow_element(surface, x_offset, y, elem_size)
    text = normal_font.render('彩虹', True, (52, 73, 94))
    surface.blit(text, (x_offset + elem_size + 10, y + 3))
    desc = small_font.render('匹配5个或T/L型生成，消除所有同色', True, (127, 140, 141))
    surface.blit(desc, (x_offset + elem_size + 75, y + 6))
    y += 38
    
    # 横向消除
    draw_row_clear_element(surface, x_offset, y, elem_size)
    text = normal_font.render('横向消除', True, (52, 73, 94))
    surface.blit(text, (x_offset + elem_size + 10, y + 3))
    desc = small_font.render('匹配4个横向生成，消除整行', True, (127, 140, 141))
    surface.blit(desc, (x_offset + elem_size + 105, y + 6))
    y += 38
    
    # 纵向消除
    draw_column_clear_element(surface, x_offset, y, elem_size)
    text = normal_font.render('纵向消除', True, (52, 73, 94))
    surface.blit(text, (x_offset + elem_size + 10, y + 3))
    desc = small_font.render('匹配4个纵向生成，消除整列', True, (127, 140, 141))
    surface.blit(desc, (x_offset + elem_size + 105, y + 6))
    y += 45
    
    # 特殊组合
    section = subtitle_font.render('特殊组合', True, (41, 128, 185))
    surface.blit(section, (40, y))
    y += 35
    
    # 炸弹+炸弹
    draw_bomb_element(surface, x_offset, y, elem_size)
    text = normal_font.render('+', True, (52, 73, 94))
    surface.blit(text, (x_offset + elem_size + 5, y + 3))
    draw_bomb_element(surface, x_offset + elem_size + 25, y, elem_size)
    text = normal_font.render('=', True, (52, 73, 94))
    surface.blit(text, (x_offset + elem_size * 2 + 30, y + 3))
    desc = small_font.render('5×5大爆炸', True, (127, 140, 141))
    surface.blit(desc, (x_offset + elem_size * 2 + 55, y + 6))
    y += 38
    
    # 横+竖
    draw_row_clear_element(surface, x_offset, y, elem_size)
    text = normal_font.render('+', True, (52, 73, 94))
    surface.blit(text, (x_offset + elem_size + 5, y + 3))
    draw_column_clear_element(surface, x_offset + elem_size + 25, y, elem_size)
    text = normal_font.render('=', True, (52, 73, 94))
    surface.blit(text, (x_offset + elem_size * 2 + 30, y + 3))
    desc = small_font.render('十字消除', True, (127, 140, 141))
    surface.blit(desc, (x_offset + elem_size * 2 + 55, y + 6))
    y += 45
    
    # 障碍物
    section = subtitle_font.render('障碍物', True, (41, 128, 185))
    surface.blit(section, (40, y))
    y += 35
    
    # 石头
    draw_stone_element(surface, x_offset, y, elem_size)
    text = normal_font.render('石头', True, (52, 73, 94))
    surface.blit(text, (x_offset + elem_size + 10, y + 3))
    desc = small_font.render('不可移动，需相邻匹配3次消除', True, (127, 140, 141))
    surface.blit(desc, (x_offset + elem_size + 75, y + 6))
    y += 38
    
    # 冰块
    draw_ice_element(surface, x_offset, y, elem_size)
    text = normal_font.render('冰块', True, (52, 73, 94))
    surface.blit(text, (x_offset + elem_size + 10, y + 3))
    desc = small_font.render('阻挡元素，需相邻匹配2次消除', True, (127, 140, 141))
    surface.blit(desc, (x_offset + elem_size + 75, y + 6))
    
    pygame.image.save(surface, 'assets/images/help_screen.png')
    print("✓ 生成帮助界面: assets/images/help_screen.png")

def draw_bomb_element(surface, x, y, size):
    """绘制炸弹元素"""
    center = (x + size // 2, y + size // 2)
    radius = int(size * 0.4)
    
    # 黑色炸弹主体
    pygame.draw.circle(surface, (50, 50, 50), center, radius)
    
    # 红色爆炸标记
    pygame.draw.circle(surface, (231, 76, 60), center, radius // 2)
    
    # 引线
    fuse_start = (center[0], center[1] - radius)
    fuse_end = (center[0] - radius // 2, center[1] - radius - radius // 2)
    pygame.draw.line(surface, (139, 69, 19), fuse_start, fuse_end, 2)

def draw_rainbow_element(surface, x, y, size):
    """绘制彩虹元素"""
    center = (x + size // 2, y + size // 2)
    radius = int(size * 0.4)
    
    # 彩虹渐变圆
    colors = [(255, 0, 0), (255, 127, 0), (255, 255, 0), (0, 255, 0), (0, 0, 255), (75, 0, 130)]
    for i, color in enumerate(colors):
        angle_start = i * 60
        angle_end = (i + 1) * 60
        pygame.draw.arc(surface, color, 
                       (center[0] - radius, center[1] - radius, radius * 2, radius * 2),
                       angle_start * 3.14159 / 180, angle_end * 3.14159 / 180, 3)
    
    # 白色中心
    pygame.draw.circle(surface, (255, 255, 255), center, radius // 2)

def draw_row_clear_element(surface, x, y, size):
    """绘制横向消除元素"""
    center = (x + size // 2, y + size // 2)
    radius = int(size * 0.4)
    
    # 蓝色圆形
    pygame.draw.circle(surface, (52, 152, 219), center, radius)
    
    # 横向箭头
    arrow_y = center[1]
    pygame.draw.line(surface, (255, 255, 255), 
                    (center[0] - radius // 2, arrow_y),
                    (center[0] + radius // 2, arrow_y), 3)
    # 箭头头部
    pygame.draw.polygon(surface, (255, 255, 255), [
        (center[0] + radius // 2, arrow_y),
        (center[0] + radius // 3, arrow_y - radius // 4),
        (center[0] + radius // 3, arrow_y + radius // 4)
    ])

def draw_column_clear_element(surface, x, y, size):
    """绘制纵向消除元素"""
    center = (x + size // 2, y + size // 2)
    radius = int(size * 0.4)
    
    # 绿色圆形
    pygame.draw.circle(surface, (46, 204, 113), center, radius)
    
    # 纵向箭头
    arrow_x = center[0]
    pygame.draw.line(surface, (255, 255, 255),
                    (arrow_x, center[1] - radius // 2),
                    (arrow_x, center[1] + radius // 2), 3)
    # 箭头头部
    pygame.draw.polygon(surface, (255, 255, 255), [
        (arrow_x, center[1] + radius // 2),
        (arrow_x - radius // 4, center[1] + radius // 3),
        (arrow_x + radius // 4, center[1] + radius // 3)
    ])

def draw_stone_element(surface, x, y, size):
    """绘制石头元素"""
    center = (x + size // 2, y + size // 2)
    radius = int(size * 0.4)
    
    # 灰色石头
    pygame.draw.circle(surface, (120, 120, 120), center, radius)
    pygame.draw.circle(surface, (80, 80, 80), center, radius, 2)
    
    # 数字3
    font = pygame.font.Font(None, int(size * 0.6))
    text = font.render('3', True, (255, 255, 255))
    text_rect = text.get_rect(center=center)
    surface.blit(text, text_rect)

def draw_ice_element(surface, x, y, size):
    """绘制冰块元素"""
    center = (x + size // 2, y + size // 2)
    radius = int(size * 0.4)
    
    # 浅蓝色冰块
    pygame.draw.circle(surface, (174, 214, 241), center, radius)
    pygame.draw.circle(surface, (133, 193, 233), center, radius, 2)
    
    # 数字2
    font = pygame.font.Font(None, int(size * 0.6))
    text = font.render('2', True, (52, 73, 94))
    text_rect = text.get_rect(center=center)
    surface.blit(text, text_rect)

def main():
    """生成所有UI图片"""
    pygame.init()
    
    print("=" * 50)
    print("生成UI图片资源")
    print("=" * 50)
    
    generate_clock_icon()
    generate_pause_icon()
    generate_star_icon()
    generate_help_image()
    
    print("\n✓ 所有UI图片生成完成！")
    
    pygame.quit()

if __name__ == '__main__':
    main()
