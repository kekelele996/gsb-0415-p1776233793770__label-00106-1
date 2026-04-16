# -*- coding: utf-8 -*-
"""
音效管理系统
负责加载和播放背景音乐、音效
PyQt5 版本
"""
import os
from PyQt5.QtCore import QUrl
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent, QSoundEffect
from config import MUSIC_VOLUME, SFX_VOLUME


class SoundManager:
    """音效管理器"""

    def __init__(self):
        self.audio_available = True
        self.music_volume = MUSIC_VOLUME
        self.sfx_volume = SFX_VOLUME
        self.sounds = {}
        self.music_enabled = True
        self.sfx_enabled = True
        self.music_player = None

        try:
            self.music_player = QMediaPlayer()
            self.music_player.setVolume(int(self.music_volume * 100))
        except Exception as e:
            print(f"Warning: Audio device not available: {e}")
            self.audio_available = False

        if self.audio_available:
            self._load_sounds()

    def _load_sounds(self):
        """加载音效文件"""
        sound_files = {
            'swap': 'assets/sounds/swap.wav',
            'match': 'assets/sounds/match.wav',
            'bomb': 'assets/sounds/bomb.wav',
            'special': 'assets/sounds/special.wav',
            'button': 'assets/sounds/button.wav',
            'win': 'assets/sounds/win.wav',
            'lose': 'assets/sounds/lose.wav'
        }

        for name, filepath in sound_files.items():
            if os.path.exists(filepath):
                try:
                    effect = QSoundEffect()
                    effect.setSource(QUrl.fromLocalFile(os.path.abspath(filepath)))
                    effect.setVolume(self.sfx_volume)
                    self.sounds[name] = effect
                except Exception as e:
                    print(f"Warning: Could not load sound {filepath}: {e}")

    def play_sound(self, sound_name):
        """播放音效"""
        if not self.audio_available or not self.sfx_enabled:
            return

        if sound_name in self.sounds:
            try:
                self.sounds[sound_name].play()
            except Exception:
                pass

    def play_music(self, music_file):
        """播放背景音乐"""
        if not self.audio_available or not self.music_enabled:
            return

        if os.path.exists(music_file):
            try:
                url = QUrl.fromLocalFile(os.path.abspath(music_file))
                self.music_player.setMedia(QMediaContent(url))
                self.music_player.mediaStatusChanged.connect(self._on_media_status_changed)
                self.music_player.play()
            except Exception as e:
                print(f"Warning: Could not play music {music_file}: {e}")

    def _on_media_status_changed(self, status):
        """音乐结束循环播放"""
        if status == QMediaPlayer.EndOfMedia and self.music_enabled:
            try:
                self.music_player.play()
            except Exception:
                pass

    def stop_music(self):
        """停止背景音乐"""
        if self.audio_available and self.music_player:
            try:
                self.music_player.stop()
            except Exception:
                pass

    def set_music_volume(self, volume):
        """设置音乐音量"""
        self.music_volume = max(0.0, min(1.0, volume))
        if self.audio_available and self.music_player:
            try:
                self.music_player.setVolume(int(self.music_volume * 100))
            except Exception:
                pass

    def set_sfx_volume(self, volume):
        """设置音效音量"""
        self.sfx_volume = max(0.0, min(1.0, volume))
        for sound in self.sounds.values():
            try:
                sound.setVolume(self.sfx_volume)
            except Exception:
                pass

    def toggle_music(self):
        """切换音乐开关"""
        self.music_enabled = not self.music_enabled
        if self.audio_available and self.music_player:
            try:
                if self.music_enabled:
                    self.music_player.play()
                else:
                    self.music_player.pause()
            except Exception:
                pass

    def toggle_sfx(self):
        """切换音效开关"""
        self.sfx_enabled = not self.sfx_enabled
