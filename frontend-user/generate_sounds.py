"""
生成简单的音效文件
使用Pygame的mixer生成基础音效
"""
import pygame
import numpy as np
import os

def generate_beep(filename, frequency, duration, volume=0.5):
    """生成简单的蜂鸣音"""
    sample_rate = 22050
    n_samples = int(sample_rate * duration)
    
    # 生成正弦波
    t = np.linspace(0, duration, n_samples, False)
    wave = np.sin(frequency * 2 * np.pi * t)
    
    # 添加淡入淡出
    fade_samples = int(sample_rate * 0.01)  # 10ms淡入淡出
    fade_in = np.linspace(0, 1, fade_samples)
    fade_out = np.linspace(1, 0, fade_samples)
    wave[:fade_samples] *= fade_in
    wave[-fade_samples:] *= fade_out
    
    # 调整音量
    wave = wave * volume * 32767
    wave = wave.astype(np.int16)
    
    # 转换为立体声
    stereo_wave = np.column_stack((wave, wave))
    
    # 保存为WAV文件
    sound = pygame.sndarray.make_sound(stereo_wave)
    pygame.mixer.Sound.play(sound)  # 测试播放
    
    # 保存文件
    import wave
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(2)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(stereo_wave.tobytes())
    
    print(f"✅ 生成音效: {filename}")

def main():
    """生成所有音效"""
    pygame.init()
    pygame.mixer.init(frequency=22050, size=-16, channels=2)
    
    # 创建音效目录
    os.makedirs('assets/sounds', exist_ok=True)
    
    print("=" * 60)
    print("生成游戏音效文件")
    print("=" * 60)
    print()
    
    # 按钮点击音效 - 短促的高音
    generate_beep('assets/sounds/button.wav', 800, 0.1, 0.3)
    
    # 交换音效 - 中音
    generate_beep('assets/sounds/swap.wav', 600, 0.15, 0.4)
    
    # 匹配音效 - 上升音调
    generate_beep('assets/sounds/match.wav', 500, 0.2, 0.5)
    
    # 炸弹音效 - 低音爆炸
    generate_beep('assets/sounds/bomb.wav', 200, 0.3, 0.6)
    
    # 特殊元素音效 - 高音闪烁
    generate_beep('assets/sounds/special.wav', 1000, 0.25, 0.5)
    
    # 胜利音效 - 上升音阶
    generate_beep('assets/sounds/win.wav', 700, 0.5, 0.6)
    
    # 失败音效 - 下降音调
    generate_beep('assets/sounds/lose.wav', 300, 0.4, 0.5)
    
    print()
    print("=" * 60)
    print("✅ 所有音效生成完成！")
    print("=" * 60)
    print()
    print("音效文件位置: assets/sounds/")
    print("  - button.wav  (按钮点击)")
    print("  - swap.wav    (元素交换)")
    print("  - match.wav   (匹配消除)")
    print("  - bomb.wav    (炸弹爆炸)")
    print("  - special.wav (特殊元素)")
    print("  - win.wav     (关卡胜利)")
    print("  - lose.wav    (关卡失败)")
    print()
    
    pygame.quit()

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"❌ 生成音效时出错: {e}")
        print("   请确保已安装numpy: pip install numpy")
