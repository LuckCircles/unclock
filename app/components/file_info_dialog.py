"\u6587\u4ef6\u4fe1\u606f\u5bf9\u8bdd\u6846 \u2014\u2014 \u5c55\u793a\u5355\u4e2a\u5df2\u89e3\u5bc6\u6587\u4ef6\u7684\u5c01\u9762 + \u8be6\u7ec6\u5143\u6570\u636e\u3002\n\n\u57fa\u4e8e QFluentWidgets \u7684 ``MessageBoxBase``\uff1a\u6240\u6709\u63a7\u4ef6\u5747\u4e3a Fluent \u63a7\u4ef6\uff0c\n\u968f\u5e94\u7528\u4e3b\u9898\uff08\u6d45\u8272/\u6df1\u8272\uff09\u4e0e\u5f3a\u8c03\u8272\u81ea\u52a8\u5207\u6362\u3002\u5e03\u5c40\u53c2\u7167\u7528\u6237\u63d0\u4f9b\u7684\u8be6\u60c5\u56fe\uff1a\n\u9876\u90e8\u5de6\u5bf9\u9f50\u300c\u6587\u4ef6\u540d\uff1axxx\u300d\u6807\u9898\u884c\uff08\u8d85\u957f\u6587\u4ef6\u540d\u81ea\u52a8\u8dd1\u9a6c\u706f\uff09\uff0c\u4e3b\u4f53**\u5de6\u53f3\u5206\u680f**\n\u2014\u2014\u5de6\u4fa7 270\u00d7340 \u7ad6\u5411\u753b\u6846\u5185\u5d4c\u5c01\u9762\uff08\u7b49\u6bd4\u7f29\u653e\u4e0d\u88c1\u526a\u3001\u5706\u89d2\uff0c\u65e0\u5c01\u9762\u65f6\u753b\u4e3b\u9898\u8272\n\u97f3\u7b26\u5360\u4f4d\u56fe\uff09\uff0c\u53f3\u4fa7 14 \u884c\u952e\u503c\u8868\uff08**\u952e\u540d\u5de6\u5bf9\u9f50**\u3001\u503c\u5de6\u5bf9\u9f50\uff0c\n\u952e\u5217\u56fa\u5b9a\u5bbd\u3001\u503c\u5217\u5403\u5269\u4f59\uff09\u3002**\u6240\u6709\u503c\u5747\u5355\u884c\u663e\u793a**\uff1a\u6587\u672c\u8fc7\u957f\uff08\u8d85\u51fa\u53f3\u5217\u5bbd\uff09\u65f6\n\u7531\u8dd1\u9a6c\u706f\u81ea\u52a8\u9996\u5c3e\u76f8\u8fde\u6eda\u52a8\u5b8c\u6574\u5c55\u793a\uff0c\u4e0d\u8fc7\u957f\u5219\u9759\u6001\u5355\u884c\uff0c\u7edd\u4e0d\u6362\u884c\u5806\u9ad8\uff1b\u5b8c\u6574\n\u8def\u5f84\u989d\u5916\u5e26\u5f3a\u8c03\u8272\u53ef\u70b9\u51fb\u94fe\u63a5\uff08\u70b9\u51fb\u5728\u6587\u4ef6\u7ba1\u7406\u5668\u4e2d\u5b9a\u4f4d\u9009\u4e2d\uff09\u4e0e Fluent\n``ToolTip`` \u60ac\u505c\u63d0\u793a\u3002\u5e95\u90e8\u4e24\u4e2a\u6309\u94ae\u7b49\u5206\u6574\u884c\u5bbd\u5ea6\u94fa\u6ee1\uff1a\u300c\u4fdd\u5b58\u5c01\u9762\u300d\uff08\u628a\u5185\u5d4c\n\u5c01\u9762\u5bfc\u51fa\u5230\u97f3\u4e50\u6587\u4ef6\u540c\u76ee\u5f55\uff0c\u4fdd\u5b58\u52a8\u4f5c\u7531\u8c03\u7528\u65b9\u6ce8\u5165\u56de\u8c03\u6267\u884c\uff0c\u672c\u7ec4\u4ef6\u4e0d\u5199\u76d8\uff09\n\u4e0e\u300c\u5173\u95ed\u7a97\u53e3\u300d\uff1b\u5de6\u4fa7\u5c01\u9762\u4e0b\u65b9\u9884\u7559\u4e00\u884c\u4fdd\u5b58\u7ed3\u679c\u53cd\u9988\u3002\n"

import os
import time

from PySide6.QtCore import QByteArray, QEvent, QObject, QRect, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QVBoxLayout
from qfluentwidgets import (
    CaptionLabel,
    FluentIcon,
    MessageBoxBase,
    PushButton,
    StrongBodyLabel,
    ToolTipFilter,
    ToolTipPosition,
    qconfig,
)

from ..common.media_info import UNKNOWN
from ..common.signal_bus import signalBus
from ..common.utils import format_size, open_file_location
from .marquee_label import MarqueeLabel

# 左侧封面画框尺寸（参照详情图的竖向大图）/ 圆角半径
_COVER_W = 270
_COVER_H = 340
_COVER_RADIUS = 12
# 键名列固定宽（容纳最长键「完整路径」4 字 + 余量），值列吃剩余
_KEY_COL_W = 76


def _decode_cover(png_bytes):
    "\u5c01\u9762\u56fe\u7247\u5b57\u8282\uff08JPEG/PNG\uff09 \u2192 ``(\u5706\u89d2\u7b49\u6bd4\u7f29\u7565\u56fe, \u539f\u56fe\u5bbd, \u539f\u56fe\u9ad8)``\u3002\n\n    ``KeepAspectRatio`` \u4fdd\u7559\u6574\u5f20\u5c01\u9762\u4e0d\u88ab\u88c1\u5207\uff1a\u5728 270\u00d7340 \u7684\u7ad6\u5411\u753b\u6846\u91cc\u7b49\u6bd4\n    \u7f29\u653e\u5e76\u5c45\u4e2d\u7559\u767d\uff08\u4e13\u8f91\u5c01\u9762\u591a\u4e3a\u6b63\u65b9\u5f62\uff0c\u4e0a\u4e0b\u7559\u767d\u5c5e\u9884\u671f\uff09\uff0c\u5706\u89d2\u53ea\u4f5c\u7528\u5728\u7f29\u653e\n    \u540e\u7684\u5b9e\u9645\u77e9\u5f62\u4e0a\uff0c\u56db\u89d2\u900f\u660e\u3002\u5b57\u8282\u65e0\u6548\u8fd4\u56de ``(QPixmap(), 0, 0)``\uff0c\u7531\u8c03\u7528\u65b9\n    \u56de\u9000\u5360\u4f4d\u56fe\u2014\u2014\u7edd\u4e0d\u628a\u635f\u574f\u5b57\u8282\u5582\u7ed9 QLabel\u3002\n"
    if not png_bytes:
        return QPixmap(), 0, 0
    img = QImage.fromData(QByteArray(png_bytes))
    if img.isNull():
        return QPixmap(), 0, 0
    orig_w, orig_h = img.width(), img.height()
    scaled = img.scaled(_COVER_W, _COVER_H, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    w, h = scaled.width(), scaled.height()
    out = QImage(w, h, QImage.Format_ARGB32)
    out.fill(Qt.transparent)
    painter = QPainter(out)
    painter.setRenderHint(QPainter.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(QRectF(0, 0, w, h), _COVER_RADIUS, _COVER_RADIUS)
    painter.setClipPath(path)
    painter.drawImage(0, 0, scaled)
    painter.end()
    return QPixmap.fromImage(out), orig_w, orig_h


def _placeholder_pixmap(w: int = _COVER_W, h: int = _COVER_H) -> QPixmap:
    "\u65e0\u5c01\u9762\u5360\u4f4d\u56fe\uff1a\u4e3b\u9898\u5f3a\u8c03\u8272\u6de1\u5e95 + \u5927\u53f7\u97f3\u7b26\uff08\u4e0e\u5361\u7247\u5360\u4f4d\u56fe\u540c\u98ce\u683c\uff09\u3002"
    color = qconfig.themeColor.value
    img = QImage(w, h, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    painter = QPainter(img)
    painter.setRenderHint(QPainter.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(QRectF(0, 0, w, h), _COVER_RADIUS, _COVER_RADIUS)
    painter.setClipPath(path)
    painter.fillRect(0, 0, w, h, QColor(color.red(), color.green(), color.blue(), 40))
    icon_size = 96
    FluentIcon.MUSIC.render(
        painter,
        QRect((w - icon_size) // 2, (h - icon_size) // 2, icon_size, icon_size),
        qconfig.theme,
    )
    painter.end()
    return QPixmap.fromImage(img)


def _fmt_time(mtime: float) -> str:
    "mtime \u65f6\u95f4\u6233 \u2192 \u53ef\u8bfb\u65e5\u671f\u65f6\u95f4\uff08\u672c\u5730\u65f6\u533a\uff09\u3002"
    try:
        return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(mtime))
    except (OSError, ValueError, OverflowError):
        return UNKNOWN


class _PathClickFilter(QObject):
    "\u8dd1\u9a6c\u706f\u8def\u5f84\u63a7\u4ef6\u7684\u70b9\u51fb\u8fc7\u6ee4\u5668\uff1a\u5de6\u952e\u70b9\u51fb\u5728\u6587\u4ef6\u7ba1\u7406\u5668\u4e2d\u5b9a\u4f4d\u6587\u4ef6\u3002\n\n    \u81ea\u52a8\u6eda\u52a8\u7531 ``MarqueeLabel`` \u81ea\u8eab\u9a71\u52a8\uff0cFluent \u63d0\u793a\u7531 ``ToolTipFilter``\n    \u72ec\u7acb\u8d1f\u8d23\uff0c\u672c\u8fc7\u6ee4\u5668\u53ea\u5904\u7406\u70b9\u51fb\uff0c\u9664\u70b9\u51fb\u5916\u4e00\u5f8b\u8fd4\u56de False\uff0c\u4fdd\u8bc1\u4e0e\u540c\u65f6\u5b89\u88c5\u7684\n    ToolTipFilter \u4e8b\u4ef6\u8fc7\u6ee4\u5668\u94fe\u4e92\u4e0d\u5e72\u6270\u3002\n"

    def __init__(self, callback, parent=None):
        super().__init__(parent)
        self._callback = callback

    def eventFilter(self, obj, event):
        if event.type() == QEvent.MouseButtonPress and event.button() == Qt.LeftButton:
            self._callback()
            return True
        return False


class FileInfoDialog(MessageBoxBase):
    "\u53ea\u8bfb\u6587\u4ef6\u4fe1\u606f\u5bf9\u8bdd\u6846\uff1a\u5de6\u5c01\u9762 + \u53f3\u952e\u503c\u8868 + \u300c\u4fdd\u5b58\u5c01\u9762\u300d\u300c\u5173\u95ed\u7a97\u53e3\u300d\u3002\n\n    ``media`` \u4e3a ``probe_audio_info()`` \u7684\u8fd4\u56de\u5b57\u5178\uff08\u53ef\u80fd\u4e3a\u7a7a \u2014\u2014 \u63a2\u6d4b\u5931\u8d25\u65f6\n    \u97f3\u9891\u76f8\u5173\u5b57\u6bb5\u7edf\u4e00\u663e\u793a\u300c\u2014\u300d\uff09\uff1b``source`` \u4e3a\u6765\u6e90\u6807\u7b7e\uff08\u5df2\u89e3\u5bc6/\u5df2\u6dfb\u52a0\uff09\uff1b\n    ``cover`` \u4e3a cover_loader \u63d0\u53d6\u7684**\u539f\u59cb\u56fe\u7247\u5b57\u8282\uff08JPEG/PNG\uff09**\uff08None / \u65e0\u6548\u8868\u793a\u65e0\u5c01\u9762\uff0c\n    \u56de\u9000\u5360\u4f4d\u56fe\u5e76\u7981\u7528\u300c\u4fdd\u5b58\u5c01\u9762\u300d\uff09\u3002``save_cover`` \u4e3a\u53ef\u9009\u56de\u8c03\uff0c\u8fd4\u56de\n    ``(ok, payload)``\uff1a\u6210\u529f\u65f6 payload \u662f\u5bfc\u51fa\u56fe\u7247\u7684\u5b8c\u6574\u8def\u5f84\uff0c\u5931\u8d25\u65f6\u662f\u53ef\u76f4\u63a5\n    \u5c55\u793a\u7684\u9519\u8bef\u6587\u6848\u2014\u2014\u843d\u76d8\u4e0e\u65e5\u5fd7\u4ecd\u5f52\u8c03\u7528\u65b9\uff0c\u672c\u7ec4\u4ef6\u53ea\u8d1f\u8d23\u6309\u94ae\u4e0e\u53cd\u9988\u3002\n    ``parent`` \u5fc5\u987b\u4f20\u5165\u6709\u6548\u7a97\u53e3\uff1aFluent \u63a9\u7801\u5bf9\u8bdd\u6846\u6309\u7236\u7a97\u53e3\u5c3a\u5bf8\u5b9a\u4f4d\u94fa\u6ee1\u906e\u7f69\u3002\n"

    def __init__(
        self,
        path: str,
        size: int,
        mtime: float,
        source: str,
        media: dict,
        parent=None,
        cover=None,
        save_cover=None,
    ):
        super().__init__(parent)
        self.setWindowTitle(self.tr("File info"))
        self._save_cover = save_cover

        # 顶部标题行（参照详情图）：左对齐「文件名：<文件名>」；文件名超长
        # 时走跑马灯，避免撑破对话框宽。窗口标题栏仍是「文件信息」。
        self.titleRow = QHBoxLayout()
        self.titleRow.setSpacing(6)
        self.titleKey = StrongBodyLabel(self.tr("File name: "), self.widget)
        self.titleRow.addWidget(self.titleKey, 0, Qt.AlignLeft | Qt.AlignVCenter)
        self.titleValue = MarqueeLabel(os.path.basename(path), self.widget, bold=True, auto=True)
        self.titleValue.setFixedHeight(self.fontMetrics().height() + 8)
        self.titleRow.addWidget(self.titleValue, 1, Qt.AlignLeft | Qt.AlignVCenter)
        self.viewLayout.addLayout(self.titleRow)

        # 主体左右分栏：左封面画框 270×340，右 14 行键值表吃掉剩余宽度。
        # 两栏间距 16，键名列固定宽后不会再空出一大条（用户 2026-11-23
        # 指出「中间间隔不要太大」）。
        self.bodyLayout = QHBoxLayout()
        self.bodyLayout.setSpacing(16)
        self.bodyLayout.setContentsMargins(0, 0, 0, 0)
        self.viewLayout.addLayout(self.bodyLayout, 1)

        self.coverLayout = QVBoxLayout()
        self.coverLayout.setSpacing(8)
        self.coverLayout.setContentsMargins(0, 0, 0, 0)
        self.coverLabel = QLabel(self.widget)
        self.coverLabel.setFixedSize(_COVER_W, _COVER_H)
        self.coverLabel.setAlignment(Qt.AlignCenter)
        self.coverLayout.addWidget(self.coverLabel, 0, Qt.AlignCenter)
        # 保存结果反馈：默认隐藏，只在点击「保存封面」后显示。模态遮罩下首页
        # 的默认成功提示浮层可能被盖住，所以成功/失败都要在对话框内可见。
        self.statusLabel = CaptionLabel("", self.widget)
        self.statusLabel.setFixedWidth(_COVER_W)
        self.statusLabel.setWordWrap(True)
        self.statusLabel.setAlignment(Qt.AlignCenter)
        self.statusLabel.hide()
        self.coverLayout.addWidget(self.statusLabel, 0, Qt.AlignCenter)
        self.coverLayout.addStretch(1)  # 封面贴顶，与信息表首行齐平
        pixmap, _, _ = _decode_cover(cover)
        has_cover = not pixmap.isNull()
        if not has_cover:
            self.coverLabel.setPixmap(_placeholder_pixmap())
        else:
            self.coverLabel.setPixmap(pixmap)
        self.bodyLayout.addLayout(self.coverLayout, 0)

        # 键值表（参照详情图）：左列 CaptionLabel（**左对齐**，与右侧值成两列）、
        # 右列 MarqueeLabel（单行，溢出自动滚动）。与旧版「右对齐 + 1:4 stretch」
        # 不同：键名左对齐后必须给定宽列，否则最长键「完整路径」会把列撑到参差。
        self.grid = QGridLayout()
        self.grid.setHorizontalSpacing(18)
        self.grid.setVerticalSpacing(11)
        self.grid.setColumnStretch(0, 0)
        self.grid.setColumnStretch(1, 1)
        self.grid.setColumnMinimumWidth(0, _KEY_COL_W)
        self.bodyLayout.addLayout(self.grid, 1)

        ext = os.path.splitext(path)[1]
        rows = [
            (self.tr("File name"), os.path.basename(path)),
            (self.tr("Full path"), path),
            (self.tr("File size"), format_size(size)),
            (self.tr("Modified"), _fmt_time(mtime)),
            (self.tr("Source"), source or UNKNOWN),
            (self.tr("Format"), ext.lstrip(".").upper() or UNKNOWN),
            (self.tr("Duration"), media.get("duration", UNKNOWN)),
            (self.tr("Codec"), media.get("codec", UNKNOWN)),
            (self.tr("Sample rate"), media.get("sample_rate", UNKNOWN)),
            (self.tr("Channels"), media.get("channels", UNKNOWN)),
            (self.tr("Bitrate"), media.get("bitrate", UNKNOWN)),
            (self.tr("Title"), media.get("title", UNKNOWN)),
            (self.tr("Artist"), media.get("artist", UNKNOWN)),
            (self.tr("Album"), media.get("album", UNKNOWN)),
        ]
        self._add_rows(rows, path)
        # 路径链接颜色随主题 / 强调色切换刷新
        qconfig.themeChanged.connect(self._apply_path_color)
        qconfig.themeColorChanged.connect(self._apply_path_color)

        # 底部按钮行：「保存封面」（次要）+「关闭窗口」（主）等分整行、铺满
        # 底部。不能用 hideCancelButton()——它会插一份左侧 stretch 留白，把
        # 两个按钮挤到右半区；直接隐藏并摘掉 cancelButton（隐藏项仍参与
        # QBoxLayout 的 stretch 分配），再把 saveButton 插到 yesButton 之前，
        # 两项各持 stretch=1，平分扣除边距与间距后的全部宽度。
        self.cancelButton.hide()
        self.buttonLayout.removeWidget(self.cancelButton)
        self.saveButton = PushButton(FluentIcon.SAVE, self.tr("Save cover"), self.buttonGroup)
        self.buttonLayout.insertWidget(0, self.saveButton, 1, Qt.AlignVCenter)
        self.yesButton.setText(self.tr("Close window"))
        self.saveButton.clicked.connect(self._on_save_clicked)
        if save_cover is None or not has_cover:
            self.saveButton.setEnabled(False)
            self.saveButton.setToolTip(
                self.tr("This file has no embedded cover to save")
                if not has_cover
                else self.tr("Saving covers is not supported on this page")
            )
            self.saveButton.setToolTipDuration(-1)
            self._save_tip = ToolTipFilter(
                self.saveButton, showDelay=300, position=ToolTipPosition.TOP
            )
            self.saveButton.installEventFilter(self._save_tip)

        # 左右分栏需容纳 270 封面 + 16 间距 + 76 键列 + 18 列间距 + 约 300
        # 值列 + 48 边距；超长内容仍统一走跑马灯滚动，不会被固定宽撑破
        self.widget.setMinimumWidth(780)
        self.widget.setMaximumWidth(840)

    def _on_save_clicked(self):
        "\u300c\u4fdd\u5b58\u5c01\u9762\u300d\uff1a\u8c03\u7528\u6ce8\u5165\u7684\u843d\u76d8\u56de\u8c03\uff0c\u7ed3\u679c\u5728\u5bf9\u8bdd\u6846\u5185\u76f4\u63a5\u53ef\u89c1\u3002\n\n        \u4e0d\u5173\u95ed\u7a97\u53e3\uff08\u7528\u6237\u53ef\u80fd\u8fd8\u8981\u67e5\u770b\u5176\u5b83\u5b57\u6bb5\uff09\uff1b\u6210\u529f\u663e\u793a\u5bfc\u51fa\u6587\u4ef6\u540d\uff0c\u5931\u8d25\n        \u663e\u793a\u56de\u8c03\u7ed9\u51fa\u7684\u539f\u56e0\u3002\u9996\u9875\u7684\u9ed8\u8ba4\u6210\u529f\u63d0\u793a\u4ecd\u7531\u8c03\u7528\u65b9\u7167\u5e38\u53d1\u51fa\uff0c\u4f46\u6a21\u6001\n        \u906e\u7f69\u53ef\u80fd\u76d6\u4f4f\u6d6e\u5c42\uff0c\u56e0\u6b64\u5bf9\u8bdd\u6846\u5185\u7684\u72b6\u6001\u884c\u662f\u5fc5\u9700\u7684\u515c\u5e95\u53cd\u9988\u3002\n"
        if self._save_cover is None:
            return
        ok, payload = self._save_cover()
        saved = self.tr("Saved next to the music file")
        text = (
            # 左栏只有 270px：手动断成「说明 + 文件名」两行，比自动折成
            # 三四行更整齐；失败文案照旧由 QLabel 自动换行。
            f"{saved}\n{os.path.basename(payload)}" if ok else str(payload)
        )
        self.statusLabel.setText(text)
        self.statusLabel.show()

    def _add_rows(self, rows, path: str):
        "\u6309\u884c\u586b\u5145\u952e\u503c\u8868\uff1a\u5b57\u6bb5\u540d\u5de6\u5bf9\u9f50\uff1b\u6240\u6709\u503c\u7edf\u4e00\u5355\u884c\u8dd1\u9a6c\u706f\u3002\n\n        \u77ed\u503c\u9759\u6001\u5355\u884c\u3001\u957f\u503c\uff08\u6ea2\u51fa\u53f3\u5217\u5bbd\uff09\u81ea\u52a8\u9996\u5c3e\u76f8\u8fde\u6eda\u52a8\u5b8c\u6574\u5c55\u793a\uff0c\u7edd\u4e0d\u6362\u884c\n        \u5806\u9ad8\u884c\u6216\u4e0e\u5176\u4ed6\u884c\u91cd\u53e0\u3002``path`` \u4f9b\u8def\u5f84\u70b9\u51fb\u56de\u8c03\u95ed\u5305\u4f7f\u7528\u3002\n"
        self._path_label = None
        # 统一固定行高：Fluent 标签一旦被 setStyleSheet（路径行染强调色），
        # sizeHint 高度会由 14 突变为 30，令它比其他值行高一截；固定行高让
        # 14 行严格等高，且与跑马灯水平滚动、固定键列宽互不影响。
        row_h = self.fontMetrics().height() + 4
        for row, (key, value) in enumerate(rows):
            key_label = CaptionLabel(key, self.widget)
            key_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

            # 值：全部单行跑马灯（普通体；auto=True 溢出即自动滚动，
            # 不溢出则静态只显示一份、定时器零开销）
            val_label = MarqueeLabel(str(value), self.widget, bold=False, auto=True)
            val_label.setFixedHeight(row_h)
            if key == self.tr("Full path"):
                # 路径额外带强调色可点击链接 + Fluent 悬停提示（其余字段普通态）
                val_label.setCursor(Qt.PointingHandCursor)
                val_label.setToolTip(
                    self.tr("<b>Full path</b><br/>Auto-scrolling · Click to open the file location")
                )
                val_label.setToolTipDuration(-1)
                self._path_tip = ToolTipFilter(
                    val_label, showDelay=300, position=ToolTipPosition.BOTTOM
                )
                val_label.installEventFilter(self._path_tip)
                # 两个过滤器都由 self 持有：PySide 不持有 Python 侧引用，
                # 局部对象会被 GC 回收导致事件过滤静默失效
                self._path_filter = _PathClickFilter(lambda: self._open_location(path), self)
                val_label.installEventFilter(self._path_filter)
                self._path_label = val_label
                self._apply_path_color()

            # 左列左对齐（参照详情图：键名成列贴左）；右列跑马灯需拉伸填满
            # 列宽（Ignored 策略）才能检测溢出并滚动，故只做垂直居中，其
            # 内部文本本就左对齐
            self.grid.addWidget(key_label, row, 0, Qt.AlignLeft | Qt.AlignVCenter)
            self.grid.addWidget(val_label, row, 1, Qt.AlignVCenter)

    def _apply_path_color(self, *_):
        "\u628a\u8def\u5f84\u6587\u5b57\u67d3\u6210\u5f3a\u8c03\u8272\uff08\u4e3b\u9898/\u5f3a\u8c03\u8272\u5207\u6362\u65f6\u5237\u65b0\uff09\u3002\n\n        \u8d70 MarqueeLabel.setTextColor()\uff1a\u76f4\u63a5\u4f5c\u7528\u5230\u6bcf\u4efd\u6587\u672c\u5b50\u63a7\u4ef6\uff0c\u907f\u514d\n        Fluent \u5168\u5c40 QSS \u8986\u76d6\u7236\u63a7\u4ef6 stylesheet \u5bfc\u81f4\u989c\u8272\u4e0d\u751f\u6548\u3002\n"
        if getattr(self, "_path_label", None) is None:
            return
        self._path_label.setTextColor(qconfig.themeColor.value)

    def _open_location(self, path: str):
        "\u70b9\u51fb\u8def\u5f84 \u2192 \u5728\u6587\u4ef6\u7ba1\u7406\u5668\u4e2d\u5b9a\u4f4d\u9009\u4e2d\uff1b\u5931\u8d25\u7ed9\u51fa toast \u63d0\u793a\u3002"
        if not open_file_location(path):
            signalBus.toast_requested.emit(
                self.tr("Cannot open: the file no longer exists or the path is invalid."), "warning"
            )
