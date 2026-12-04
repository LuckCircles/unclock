"\u5c01\u9762\u9884\u89c8\u5bf9\u8bdd\u6846\uff08\u5f53\u524d\u672a\u63a5\u7ebf\uff0c\u4fdd\u7559\u5907\u7528\uff09\u3002\n\n2026-11-23 \u7528\u6237\u53d6\u6d88\u4fdd\u5b58\u6210\u529f\u63d0\u793a\u6761\u4e0a\u7684\u300c\u67e5\u770b\u300d\u6309\u94ae\u3001\u6539\u4e3a\u9ed8\u8ba4\u6210\u529f\u63d0\u793a\u540e\uff0c\n\u672c\u7ec4\u4ef6\u4e0d\u518d\u88ab\u4efb\u4f55\u9875\u9762\u5f15\u7528\uff1b\u4fdd\u7559\u5b9e\u73b0\u4ee5\u4fbf\u65e5\u540e\u9700\u8981\u5927\u56fe\u9884\u89c8\u65f6\u76f4\u63a5\u590d\u7528\u3002\n\n\u57fa\u4e8e QFluentWidgets \u7684 ``MessageBoxBase``\uff1a\u906e\u7f69 + Fluent \u6807\u9898 / \u6309\u94ae\uff0c\u968f\u5e94\u7528\n\u4e3b\u9898\uff08\u6d45\u8272/\u6df1\u8272\uff09\u81ea\u52a8\u6362\u80a4\uff0c\u98ce\u683c\u4e0e ``FileInfoDialog`` \u4e00\u81f4\u3002\u56fe\u7247\u4ece**\u78c1\u76d8\u4e0a\n\u521a\u4fdd\u5b58\u7684 PNG** \u8bfb\u53d6\uff08\u4e0d\u662f\u5361\u7247\u4e0a\u7684 44\u00d744 \u7f29\u7565\u56fe\uff09\uff0c\u8d85\u8fc7\u6700\u5927\u8fb9\u957f\u65f6\u7b49\u6bd4\u7f29\u5c0f\u3001\n\u5c0f\u56fe\u4e0d\u653e\u5927\u4ee5\u514d\u7cca\uff1b\u53ea\u63d0\u4f9b\u300c\u5173\u95ed\u300d\u6309\u94ae\uff0c\u4e0d\u4fee\u6539\u6587\u4ef6\u3001\u4e0d\u8c03\u7528\u7cfb\u7edf\u56fe\u7247\u67e5\u770b\u5668\u3002\n"

import os

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QLabel
from qfluentwidgets import CaptionLabel, MessageBoxBase, TitleLabel

# 预览最大边长（px）：800×800 的真实内嵌封面等比缩到 520，避免把对话框撑满全屏
_MAX_PREVIEW_SIDE = 520


class CoverPreviewDialog(MessageBoxBase):
    "\u53ea\u8bfb\u5c01\u9762\u5927\u56fe\u9884\u89c8\uff1a\u6807\u9898 + \u7b49\u6bd4\u7f29\u653e\u7684\u56fe\u7247 + \u6587\u4ef6\u540d/\u5c3a\u5bf8 + \u300c\u5173\u95ed\u300d\u3002\n\n    ``parent`` \u5fc5\u987b\u4f20\u5165\u6709\u6548\u7a97\u53e3\uff1aFluent \u63a9\u7801\u5bf9\u8bdd\u6846\u6309\u7236\u7a97\u53e3\u5c3a\u5bf8\u5b9a\u4f4d\u94fa\u6ee1\u906e\u7f69\u3002\n    \u56fe\u7247\u8bfb\u53d6\u5931\u8d25\uff08\u6587\u4ef6\u88ab\u79fb\u52a8 / \u975e\u56fe\u7247\uff09\u65f6\u663e\u793a\u6587\u5b57\u63d0\u793a\uff0c\u4e0d\u4f1a\u629b\u5f02\u5e38\u6216\u7a7a\u767d\u5d29\u6e83\u3002\n"

    def __init__(self, path: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(self.tr("Cover preview"))

        self.titleLabel = TitleLabel(self.tr("Cover preview"), self.widget)
        self.titleLabel.setAlignment(Qt.AlignCenter)
        self.viewLayout.addWidget(self.titleLabel)

        self.imageLabel = QLabel(self.widget)
        self.imageLabel.setAlignment(Qt.AlignCenter)
        self.imageLabel.setMinimumSize(240, 240)
        self.viewLayout.addWidget(self.imageLabel, 1, Qt.AlignCenter)

        pixmap = QPixmap(path)
        if pixmap.isNull():
            self.imageLabel.setText(self.tr("The cover image cannot be read or has been moved"))
            hint = os.path.basename(path)
        else:
            orig_w, orig_h = pixmap.width(), pixmap.height()
            if orig_w > _MAX_PREVIEW_SIDE or orig_h > _MAX_PREVIEW_SIDE:
                pixmap = pixmap.scaled(
                    _MAX_PREVIEW_SIDE,
                    _MAX_PREVIEW_SIDE,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation,
                )
            self.imageLabel.setPixmap(pixmap)
            original = self.tr("Original")
            hint = f"{os.path.basename(path)} · {original} {orig_w} × {orig_h}"

        self.captionLabel = CaptionLabel(hint, self.widget)
        self.captionLabel.setAlignment(Qt.AlignCenter)
        self.captionLabel.setWordWrap(True)
        self.captionLabel.setMaximumWidth(_MAX_PREVIEW_SIDE)
        self.viewLayout.addWidget(self.captionLabel)

        # 只保留「关闭」：隐藏取消、复用主按钮
        self.hideCancelButton()
        self.yesButton.setText(self.tr("Close"))
        self.widget.setMinimumWidth(420)
