"\u5e94\u7528\u5165\u53e3 \u2014\u2014 \u5c4f\u853d QFluentWidgets \u63a8\u5e7f\u8f93\u51fa\u540e\u542f\u52a8 GUI\u3002"

import contextlib
import io
import sys

# 屏蔽 QFluentWidgets Pro 推广输出（必须位于首次导入 qfluentwidgets 之前）
with contextlib.redirect_stdout(io.StringIO()):
    import qfluentwidgets.common.config  # noqa: F401

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QWidget
from qfluentwidgets import MessageBox

from app.common.application import SingletonApplication
from app.common.config import PROJECT_ROOT
from app.common.i18n import install_language, translate_ui
from app.common.logger import logger
from app.view.main_window import MainWindow


def main():
    app = SingletonApplication(sys.argv, "unclock")
    # 语言必须在任何控件创建前装载，之后 self.tr() 直接命中翻译表
    install_language()
    logger.info("=" * 60)
    logger.info(translate_ui("Music Unlock Tool started"))
    logger.info(f"Python {sys.version.split()[0]} | PySide6")
    logger.info(translate_ui("Project root: %1").replace("%1", str(PROJECT_ROOT)))
    # 应用显示名按当前语言覆盖构造时的英文源文
    app.setApplicationDisplayName(translate_ui("Music Unlock Tool"))
    # 单实例：已有实例在运行则提示并退出（不重复启动）
    if app.already_running:
        logger.warning(translate_ui("Another instance is already running; exiting"))
        # Fluent MessageBox 依赖父窗口尺寸铺满遮罩，此时主窗口尚未创建：
        # 用与主屏可用区域等大的透明无边框宿主充当父对象，点击确定后随进程退出
        host = QWidget()
        host.setWindowTitle(translate_ui("Music Unlock Tool"))
        host.setWindowFlag(Qt.FramelessWindowHint)
        host.setAttribute(Qt.WA_TranslucentBackground)
        host.setGeometry(QApplication.primaryScreen().availableGeometry())
        host.show()
        box = MessageBox(
            translate_ui("Music Unlock Tool"), translate_ui("The program is already running."), host
        )
        box.yesButton.setText(translate_ui("OK"))
        box.cancelButton.hide()
        box.exec()
        host.close()
        return
    window = MainWindow()
    window.show()
    app.aboutToQuit.connect(window.on_exit)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
