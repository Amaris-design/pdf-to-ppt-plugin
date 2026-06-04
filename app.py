#!/usr/bin/env python3
"""
PDF → PPT 桌面转换器
基于 PySide6，调用 scripts/convert.py 完成 PDF 转 PowerPoint。
支持拖拽、文件选择、进度显示、完成弹窗。
"""

import sys
import os
import re
import subprocess
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QProgressBar, QFileDialog, QMessageBox,
    QFrame, QSizePolicy,
)
from PySide6.QtCore import Qt, Signal, QThread
from PySide6.QtGui import QDragEnterEvent, QDropEvent, QFont

# ── 路径 ──────────────────────────────────────────────────────────
if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
    # PyInstaller bundle: data files are in sys._MEIPASS
    APP_DIR = Path(sys._MEIPASS)
else:
    APP_DIR = Path(__file__).resolve().parent
CONVERT_SCRIPT = APP_DIR / "scripts" / "convert.py"


# ══════════════════════════════════════════════════════════════════
# 后台工作线程
# ══════════════════════════════════════════════════════════════════
class ConvertWorker(QThread):
    """在子进程中执行 convert.py，通过信号实时反馈进度。"""

    log = Signal(str)                # stdout 原始行
    progress = Signal(int, int)      # current_page, total_pages
    finished = Signal(bool, str)     # success, message

    def __init__(self, pdf_path: str, output_path: str, script_path: str):
        super().__init__()
        self.pdf_path = pdf_path
        self.output_path = output_path
        self.script_path = script_path

    def run(self):
        if getattr(sys, 'frozen', False):
            self._run_frozen()
        else:
            self._run_subprocess()

    # ── 正常模式：子进程调用 ──
    def _run_subprocess(self):
        try:
            proc = subprocess.Popen(
                [sys.executable, self.script_path, self.pdf_path, self.output_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
            )

            for line in iter(proc.stdout.readline, ""):
                line = line.rstrip()
                if not line:
                    continue
                self.log.emit(line)

                # "Slide 3/12" → 进度
                m = re.search(r"Slide (\d+)/(\d+)", line)
                if m:
                    self.progress.emit(int(m.group(1)), int(m.group(2)))
                    continue

                # "Converting 12 page(s)..." → 设定最大值
                m = re.search(r"Converting (\d+) page", line)
                if m:
                    self.progress.emit(0, int(m.group(1)))

            proc.stdout.close()
            ret = proc.wait()

            if ret == 0:
                self.finished.emit(True, "转换完成！")
            else:
                err = proc.stderr.read().strip()
                self.finished.emit(False, err or "转换失败，未知错误。")

        except Exception as e:
            self.finished.emit(False, f"异常：{e}")

    # ── 打包模式（PyInstaller）：直接导入调用 ──
    def _run_frozen(self):
        """在 PyInstaller 打包的 .app 中直接导入 convert 函数，替代子进程。"""
        import io as _io
        import sys as _sys

        # 将 APP_DIR（即 sys._MEIPASS）加入模块搜索路径
        _sys.path.insert(0, str(APP_DIR))
        try:
            from scripts.convert import convert
        except ImportError:
            self.finished.emit(False, "无法加载转换模块，打包可能不完整。")
            return

        # 捕获 stdout 以解析进度
        old_stdout = _sys.stdout
        _sys.stdout = captured = _io.StringIO()

        try:
            page_count = convert(self.pdf_path, self.output_path)
        except Exception as e:
            self.finished.emit(False, f"转换异常：{e}")
            return
        finally:
            _sys.stdout = old_stdout

        # 解析捕获的输出
        output = captured.getvalue()
        self.log.emit(output)

        for line in output.splitlines():
            m = re.search(r"Slide (\d+)/(\d+)", line)
            if m:
                self.progress.emit(int(m.group(1)), int(m.group(2)))
                continue
            m = re.search(r"Converting (\d+) page", line)
            if m:
                self.progress.emit(0, int(m.group(1)))

        # 判定成功：转换过程中输出了 Slide 页码，或文件已保存且不为空
        output_file = Path(self.output_path)
        has_slide_output = "Slide" in output
        file_exists_and_valid = output_file.exists() and output_file.stat().st_size > 0

        if has_slide_output or file_exists_and_valid:
            self.finished.emit(True, "转换完成！")
        else:
            self.finished.emit(False, f"转换失败，请检查输出文件：{self.output_path}")


# ══════════════════════════════════════════════════════════════════
# 拖拽区域组件
# ══════════════════════════════════════════════════════════════════
class DropZone(QFrame):
    """支持拖拽和点击选择的 PDF 文件接收区。"""

    fileDropped = Signal(str)

    def __init__(self):
        super().__init__()
        self._drag_over = False
        self.setAcceptDrops(True)
        self.setMinimumHeight(200)
        self.setCursor(Qt.PointingHandCursor)

        self._init_ui()
        self._update_style()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(12)

        # 图标
        icon = QLabel("📂")
        icon_font = QFont()
        icon_font.setPointSize(44)
        icon.setFont(icon_font)
        icon.setAlignment(Qt.AlignCenter)
        layout.addWidget(icon)

        # 提示
        self.hint = QLabel("拖拽 PDF 文件到此处")
        self.hint.setAlignment(Qt.AlignCenter)
        self._hint_style = "color: #909399; font-size: 14px; background: transparent; border: none;"
        self.hint.setStyleSheet(self._hint_style)
        layout.addWidget(self.hint)

        # 选择文件按钮
        btn = QPushButton("选择文件")
        btn.setFixedWidth(160)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet("""
            QPushButton {
                background: #409eff;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 24px;
                font-size: 14px;
            }
            QPushButton:hover  { background: #66b1ff; }
            QPushButton:pressed { background: #3a8ee6; }
        """)
        btn.clicked.connect(self._browse)
        layout.addWidget(btn, alignment=Qt.AlignCenter)

    def _update_style(self):
        if self._drag_over:
            self.setStyleSheet("""
                DropZone {
                    background: #ecf5ff;
                    border: 2px solid #409eff;
                    border-radius: 12px;
                }
            """)
        else:
            self.setStyleSheet("""
                DropZone {
                    background: #f5f7fa;
                    border: 2px dashed #c0c4cc;
                    border-radius: 12px;
                }
                DropZone:hover { border-color: #409eff; }
            """)

    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "选择 PDF 文件", "", "PDF 文件 (*.pdf)"
        )
        if path:
            self.fileDropped.emit(path)

    # ── 拖拽事件 ──
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                if url.toLocalFile().lower().endswith(".pdf"):
                    event.acceptProposedAction()
                    self._drag_over = True
                    self._update_style()
                    return

    def dragLeaveEvent(self, event):
        self._drag_over = False
        self._update_style()

    def dropEvent(self, event: QDropEvent):
        self._drag_over = False
        self._update_style()
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path.lower().endswith(".pdf"):
                self.fileDropped.emit(path)
                return


# ══════════════════════════════════════════════════════════════════
# 主窗口
# ══════════════════════════════════════════════════════════════════
STYLES = {
    "title":      "color: #303133;",
    "subtitle":   "color: #909399; font-size: 13px;",
    "info_frame": "QFrame { background: #f5f7fa; border-radius: 8px; padding: 12px; }",
    "info_label": "color: #606266; font-size: 13px;",
    "status_ok":  "color: #67c23a; font-size: 13px;",
    "status_run": "color: #409eff; font-size: 13px;",
    "status_err": "color: #f56c6c; font-size: 13px;",
    "status_idle":"color: #909399; font-size: 13px;",
}


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PDF → PPT 转换器")
        self.setMinimumSize(520, 560)
        self.setAcceptDrops(False)

        self.pdf_path = ""
        self.output_path = ""
        self._worker = None

        self._init_ui()

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(16)

        # ── 标题区 ──
        title = QLabel("PDF → PPT 转换器")
        tf = QFont()
        tf.setPointSize(20)
        tf.setBold(True)
        title.setFont(tf)
        title.setStyleSheet(STYLES["title"])
        layout.addWidget(title)

        subtitle = QLabel("将 PDF 文件转换为 PowerPoint 演示文稿（每页一图）")
        subtitle.setStyleSheet(STYLES["subtitle"])
        layout.addWidget(subtitle)
        layout.addSpacing(4)

        # ── 拖拽区 ──
        self.drop_zone = DropZone()
        self.drop_zone.fileDropped.connect(self._on_file_selected)
        layout.addWidget(self.drop_zone)

        # ── 文件信息 ──
        info = QFrame()
        info.setStyleSheet(STYLES["info_frame"])
        info_layout = QVBoxLayout(info)
        info_layout.setSpacing(8)

        self.file_label = QLabel("📄  未选择文件")
        self.file_label.setStyleSheet(STYLES["info_label"])
        info_layout.addWidget(self.file_label)

        self.output_label = QLabel("📁  输出位置：")
        self.output_label.setStyleSheet(STYLES["info_label"])
        info_layout.addWidget(self.output_label)

        layout.addWidget(info)

        # ── 开始转换 ──
        self.convert_btn = QPushButton("开始转换")
        self.convert_btn.setMinimumHeight(44)
        self.convert_btn.setEnabled(False)
        self.convert_btn.setCursor(Qt.PointingHandCursor)
        self.convert_btn.setStyleSheet("""
            QPushButton {
                background: #409eff; color: white;
                border: none; border-radius: 8px;
                font-size: 16px; font-weight: bold;
            }
            QPushButton:hover    { background: #66b1ff; }
            QPushButton:pressed  { background: #3a8ee6; }
            QPushButton:disabled { background: #c0c4cc; }
        """)
        self.convert_btn.clicked.connect(self._start_convert)
        layout.addWidget(self.convert_btn)

        # ── 进度 ──
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setMinimumHeight(8)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background: #e4e7ed; border: none; border-radius: 4px;
            }
            QProgressBar::chunk {
                background: #409eff; border-radius: 4px;
            }
        """)
        layout.addWidget(self.progress_bar)

        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet(STYLES["status_idle"])
        layout.addWidget(self.status_label)

        layout.addStretch()

    # ── 事件 ────────────────────────────────────────────────────

    def _on_file_selected(self, path: str):
        self.pdf_path = path
        pdf_name = Path(path).name
        desktop = Path.home() / "Desktop"
        self.output_path = str(desktop / f"{Path(path).stem}.pptx")

        self.file_label.setText(f"📄  {pdf_name}")
        # 处理长路径显示
        out_display = self.output_path
        if len(out_display) > 60:
            out_display = "…" + out_display[-58:]
        self.output_label.setText(f"📁  输出：{out_display}")
        self.convert_btn.setEnabled(True)
        self.status_label.setText(f"已选择文件：{pdf_name}")
        self.status_label.setStyleSheet(STYLES["status_ok"])

    def _start_convert(self):
        if not self.pdf_path or not os.path.isfile(self.pdf_path):
            QMessageBox.warning(self, "错误", "请先选择一个有效的 PDF 文件。")
            return

        if not CONVERT_SCRIPT.exists():
            QMessageBox.critical(
                self, "错误",
                f"转换脚本未找到：\n{CONVERT_SCRIPT}\n\n"
                "请确认 scripts/convert.py 存在。"
            )
            return

        # 切换到运行状态
        self.convert_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.progress_bar.setMaximum(100)
        self.status_label.setText("正在转换…")
        self.status_label.setStyleSheet(STYLES["status_run"])

        self._worker = ConvertWorker(
            self.pdf_path, self.output_path, str(CONVERT_SCRIPT)
        )
        self._worker.log.connect(self._on_log)
        self._worker.progress.connect(self._on_progress)
        self._worker.finished.connect(self._on_finished)
        self._worker.start()

    def _on_log(self, text: str):
        # 不需要每行都刷新，忽略过长的日常行
        if "Installing" in text:
            self.status_label.setText(text)
        elif "Done!" in text or "page" in text and "converted" in text:
            self.status_label.setText("转换完成，正在验证…")

    def _on_progress(self, current: int, total: int):
        if total > 0:
            self.progress_bar.setMaximum(total)
            self.progress_bar.setValue(current)

    def _on_finished(self, success: bool, message: str):
        self.convert_btn.setEnabled(True)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(100 if success else 0)

        if success:
            self.status_label.setText("转换完成 ✓")
            self.status_label.setStyleSheet(STYLES["status_ok"])
            QMessageBox.information(
                self,
                "转换完成",
                f"PDF 已成功转换为 PPT！\n\n📁 {self.output_path}",
            )
        else:
            self.status_label.setText("转换失败 ✗")
            self.status_label.setStyleSheet(STYLES["status_err"])
            QMessageBox.critical(self, "转换失败", message)


# ══════════════════════════════════════════════════════════════════
# 入口
# ══════════════════════════════════════════════════════════════════
def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # 跨平台统一风格

    # macOS 系统菜单适配
    if sys.platform == "darwin":
        # 让菜单栏显示在屏幕顶部（PySide6 默认即如此）
        pass

    w = MainWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
