"""主窗口"""
from __future__ import annotations

import sys
from typing import Any

from loguru import logger


def run_ui(components: dict[str, Any]) -> None:
    """启动 PySide6 桌面 UI"""
    try:
        from PySide6.QtWidgets import (
            QApplication,
            QMainWindow,
            QWidget,
            QVBoxLayout,
            QHBoxLayout,
            QSplitter,
            QListWidget,
            QTextEdit,
            QPushButton,
            QLabel,
            QTabWidget,
            QGroupBox,
            QComboBox,
            QLineEdit,
            QStatusBar,
        )
        from PySide6.QtCore import Qt, QTimer
    except ImportError:
        logger.error("PySide6 not installed. Run: pip install PySide6[webengine]")
        return

    class MainWindow(QMainWindow):
        def __init__(self) -> None:
            super().__init__()
            self.setWindowTitle("多平台 AI 客服系统")
            self.setMinimumSize(1200, 800)
            self._components = components
            self._setup_ui()
            self._setup_timer()

        def _setup_ui(self) -> None:
            central = QWidget()
            self.setCentralWidget(central)
            main_layout = QHBoxLayout(central)

            # 左侧面板
            left_panel = QWidget()
            left_layout = QVBoxLayout(left_panel)

            # 平台列表
            platform_group = QGroupBox("平台")
            platform_layout = QVBoxLayout(platform_group)
            self.platform_list = QListWidget()
            channels = self._components.get("channels", {})
            for name in channels:
                self.platform_list.addItem(name)
            platform_layout.addWidget(self.platform_list)

            # 控制按钮
            btn_layout = QHBoxLayout()
            self.btn_start = QPushButton("启动")
            self.btn_stop = QPushButton("停止")
            self.btn_start.clicked.connect(self._on_start)
            self.btn_stop.clicked.connect(self._on_stop)
            btn_layout.addWidget(self.btn_start)
            btn_layout.addWidget(self.btn_stop)
            platform_layout.addLayout(btn_layout)

            left_layout.addWidget(platform_group)

            # 账号列表
            account_group = QGroupBox("账号")
            account_layout = QVBoxLayout(account_group)
            self.account_list = QListWidget()
            self.account_list.addItem("(请先登录平台)")
            account_layout.addWidget(self.account_list)
            left_layout.addWidget(account_group)

            # 右侧面板
            right_panel = QWidget()
            right_layout = QVBoxLayout(right_panel)

            # 选项卡
            tabs = QTabWidget()

            # 会话选项卡
            conv_tab = QWidget()
            conv_layout = QVBoxLayout(conv_tab)
            self.conv_list = QListWidget()
            self.conv_list.addItem("(暂无会话)")
            conv_layout.addWidget(self.conv_list)
            tabs.addTab(conv_tab, "会话")

            # 消息流选项卡
            msg_tab = QWidget()
            msg_layout = QVBoxLayout(msg_tab)
            self.msg_display = QTextEdit()
            self.msg_display.setReadOnly(True)
            self.msg_display.setPlaceholderText("消息将在此显示...")
            msg_layout.addWidget(self.msg_display)
            tabs.addTab(msg_tab, "消息流")

            # AI 配置选项卡
            ai_tab = QWidget()
            ai_layout = QVBoxLayout(ai_tab)
            ai_layout.addWidget(QLabel("AI Provider:"))
            self.ai_provider = QComboBox()
            self.ai_provider.addItems(["openai_compatible", "dify"])
            ai_layout.addWidget(self.ai_provider)
            ai_layout.addWidget(QLabel("Model:"))
            self.ai_model = QLineEdit("gpt-4.1-mini")
            ai_layout.addWidget(self.ai_model)
            ai_layout.addStretch()
            tabs.addTab(ai_tab, "AI 配置")

            # 日志选项卡
            log_tab = QWidget()
            log_layout = QVBoxLayout(log_tab)
            self.log_display = QTextEdit()
            self.log_display.setReadOnly(True)
            self.log_display.setPlaceholderText("日志将在此显示...")
            log_layout.addWidget(self.log_display)
            tabs.addTab(log_tab, "日志")

            right_layout.addWidget(tabs)

            # 状态栏
            self.statusBar().showMessage("就绪")

            # 布局
            splitter = QSplitter(Qt.Orientation.Horizontal)
            splitter.addWidget(left_panel)
            splitter.addWidget(right_panel)
            splitter.setSizes([300, 900])
            main_layout.addWidget(splitter)

        def _setup_timer(self) -> None:
            self._timer = QTimer()
            self._timer.timeout.connect(self._update_status)
            self._timer.start(2000)

        def _update_status(self) -> None:
            queue = self._components.get("queue")
            if queue:
                self.statusBar().showMessage(f"队列: {queue.qsize} 条待处理")

        def _on_start(self) -> None:
            logger.info("Starting channels...")
            self.statusBar().showMessage("启动中...")

        def _on_stop(self) -> None:
            logger.info("Stopping channels...")
            self.statusBar().showMessage("已停止")

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
