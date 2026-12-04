"\u7a7a\u72b6\u6001\u63d0\u793a\u7ec4\u4ef6 \u2014\u2014 \u8868\u60c5\u5361\u7247 + \u63d0\u793a\u6587\u5b57\uff0c\u5c45\u4e2d\u663e\u793a\u3002"

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget
from qfluentwidgets import CaptionLabel, FluentIcon, IconWidget

from ..common.resource import image

# 表情卡片边长（正方形，与提示文字上下排列）
_EMOJI_SIZE = 96


class EmptyStatusWidget(QWidget):
    "\u5217\u8868\u4e3a\u7a7a\u65f6\u7684\u5c45\u4e2d\u63d0\u793a\uff1a\u8868\u60c5\u5361\u7247\u5728\u4e0a\u3001\u8bf4\u660e\u6587\u5b57\u5728\u4e0b\u3002\n\n    ``image_name`` \u5bf9\u5e94\u7684\u8d44\u6e90\u4e0d\u5b58\u5728\u65f6\u9000\u56de\u65e7\u6837\u5f0f\uff08\u4fe1\u606f\u56fe\u6807 + \u6587\u5b57\u5355\u884c\u5c45\u4e2d\uff09\u3002\n"

    def __init__(self, hint: str = "No files", parent=None, image_name: str = ""):
        super().__init__(parent)
        self.vLayout = QVBoxLayout(self)
        self.vLayout.setContentsMargins(0, 24, 0, 24)
        self.vLayout.setSpacing(12)
        self.vLayout.setAlignment(Qt.AlignCenter)

        pix = QPixmap(image(image_name)) if image_name else QPixmap()
        has_image = not pix.isNull()

        if has_image:
            # 正方形表情卡片，等比缩放、平滑插值，整体居中
            self.imageLabel = QLabel(self)
            self.imageLabel.setPixmap(
                pix.scaled(
                    _EMOJI_SIZE,
                    _EMOJI_SIZE,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation,
                )
            )
            self.imageLabel.setFixedSize(_EMOJI_SIZE, _EMOJI_SIZE)
            self.imageLabel.setAlignment(Qt.AlignCenter)
            self.vLayout.addWidget(self.imageLabel, 0, Qt.AlignHCenter)

        # 文字过长时自动换行，避免空状态提示横向溢出
        self.label = CaptionLabel(hint, self)
        self.label.setWordWrap(True)

        if has_image:
            self.vLayout.addWidget(self.label, 0, Qt.AlignHCenter)
        else:
            # 无图退路：信息图标 + 文字单行居中
            self.icon = IconWidget(FluentIcon.INFO, self)
            self.icon.setFixedSize(24, 24)
            self.row = QWidget(self)
            self.rowLayout = QHBoxLayout(self.row)
            self.rowLayout.setContentsMargins(0, 0, 0, 0)
            self.rowLayout.setSpacing(8)
            self.rowLayout.addWidget(self.icon)
            self.rowLayout.addWidget(self.label)
            self.vLayout.addWidget(self.row, 0, Qt.AlignHCenter)
