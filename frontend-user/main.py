# -*- coding: utf-8 -*-
"""
消消乐游戏主程序
游戏入口和主循环
PyQt5 版本
"""
import sys
import time
from PyQt5.QtWidgets import QApplication, QMainWindow
from PyQt5.QtCore import QTimer

from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from game_manager import GameManager
from ui_manager import UIManager


class MainWindow(QMainWindow):
    """主窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle('消消乐 - Match-3 Puzzle Game')
        self.setFixedSize(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.game_manager = GameManager()
        self.game_widget = UIManager(self.game_manager)
        self.setCentralWidget(self.game_widget)
        self.timer = QTimer()
        self.timer.timeout.connect(self._game_loop)
        self.timer.start(1000 // FPS)
        self.last_time = time.time()

    def _game_loop(self):
        current_time = time.time()
        dt = current_time - self.last_time
        self.last_time = current_time
        self.game_manager.update(dt)
        self.game_widget.update()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName('消消乐')
    app.setStyle('Fusion')
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
