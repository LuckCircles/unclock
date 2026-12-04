"\u8f6c\u6362\u4efb\u52a1\u5361\u7247 \u2014\u2014 \u5355\u6587\u4ef6\u72b6\u6001\u5c55\u793a\uff0c\u7531 TaskInterface \u6d41\u5f0f\u6392\u5e03\u3002\n\n\u5361\u7247\u6700\u5de6\u4fa7\u7684 44\u00d744 \u7f29\u7565\u56fe\u4f4d\u652f\u6301\u4e24\u79cd\u6a21\u5f0f\uff08\u5171\u7528\u540c\u4e00 QLabel\uff09\uff1a\n- ``cover=True``\uff1a\u5df2\u89e3\u5bc6\u9875\u7684\u4e13\u8f91\u5c01\u9762\uff0c\u521d\u59cb\u4e3b\u9898\u5360\u4f4d\u56fe\u3001\u540e\u53f0\u56de\u586b\uff1b\n- ``icon=True``\uff1a\u4efb\u52a1\u9875\u7684\u5e73\u53f0\u56fe\u6807\uff0c\u6309\u540e\u7f00\u663e\u793a\u5bf9\u5e94\u5e73\u53f0 logo\uff0c\u672a\u6620\u5c04\n  \u7684\u540e\u7f00\uff08\u660e\u6587\u7b49\uff09\u663e\u793a\u9ed8\u8ba4\u97f3\u4e50\u56fe\u6807\u3002\n\u4e24\u79cd\u6a21\u5f0f\u4e92\u65a5\uff1b\u5747\u4e0d\u542f\u7528\u65f6\u5de6\u4fa7\u4f4d\u5b8c\u5168\u4e0d\u521b\u5efa\uff0c\u5e03\u5c40\u96f6\u6539\u53d8\u3002\n"

import os
import time

from PySide6.QtCore import QByteArray, QEasingCurve, QRect, Qt, QVariantAnimation
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import (
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
)
from qfluentwidgets import (
    CaptionLabel,
    CardWidget,
    FluentIcon,
    FluentIconBase,
    InfoBadge,
    qconfig,
)

from ..common.utils import format_size
from .marquee_label import MarqueeLabel

# 封面缩略图尺寸 / 圆角半径（卡片高 64，内容区 44，正好贴合）
_COVER_SIDE = 44
_COVER_RADIUS = 6

# 44×44 圆角缩略图的模块级缓存。占位图的输出只取决于 (尺寸, 圆角, 主题,
# 强调色)，平台图标只取决于图标资源——逐卡新建 QImage + QPainter + 图标
# 渲染 / 缩放裁剪纯属重复像素工作，是懒加载页滚动建卡（实测单卡约 9.5ms）
# 的主要成分之一。QPixmap 隐式共享，跨 QLabel 复用安全。
# 键值随主题自动变化（切换后必 miss 重绘、自愈），挂 qconfig 信号清空只为
# 收敛内存，不承担正确性。
_PLACEHOLDER_CACHE: dict = {}  # (side, radius, 主题, 强调色) → QPixmap
_PLATFORM_ICON_CACHE: dict = {}  # (图标资源路径, side, radius) → QPixmap


def _on_theme_changed_clear_placeholder(*_):
    "\u4e3b\u9898 / \u5f3a\u8c03\u8272\u5207\u6362\uff1a\u6e05\u7a7a\u5360\u4f4d\u56fe\u7f13\u5b58\uff08\u5e73\u53f0\u56fe\u6807\u4e0e\u4e3b\u9898\u65e0\u5173\uff0c\u4e0d\u7528\u6e05\uff09\u3002"
    _PLACEHOLDER_CACHE.clear()


qconfig.themeChanged.connect(_on_theme_changed_clear_placeholder)
qconfig.themeColorChanged.connect(_on_theme_changed_clear_placeholder)
# 封面真图淡入时长：占位图 → 专辑封面的平滑过渡，与滚动短淡入
# （_FADE_SCROLL_MS=170）同量级，快到不打断浏览节奏、慢到不觉得闪现
_COVER_FADE_MS = 220

# 任务状态 → (徽章构造方法, 文本)
_STATUS_META = {
    "pending": ("info", "pending"),
    "running": ("success", "decrypting"),
    "success": ("success", "decrypted"),
    "failed": ("warning", "failed"),
    "skipped": ("info", "skipped"),
}


def _rounded_pixmap(
    pixmap: QPixmap, side: int = _COVER_SIDE, radius: int = _COVER_RADIUS
) -> QPixmap:
    "QPixmap \u2192 \u5c45\u4e2d\u88c1\u526a + \u5706\u89d2\u7f29\u7565\u56fe\uff08\u4fdd\u6301\u5bbd\u9ad8\u6bd4\uff0c\u4e0d\u62c9\u4f38\u53d8\u5f62\uff09\u3002\n\n    \u5c01\u9762\u5b57\u8282\u4e0e qrc \u5e73\u53f0\u56fe\u6807\u7edf\u4e00\u8d70\u6b64\u51fd\u6570\uff1a\u5148\u628a\u6765\u6e90\u8f6c\u6210 QPixmap\uff0c\u518d\u505a\u540c\u4e00\u5957\n    \u5c45\u4e2d\u88c1\u526a + \u5706\u89d2\uff0c\u4fdd\u8bc1\u4e24\u7c7b\u7f29\u7565\u56fe\u89c6\u89c9\u4e00\u81f4\u3002\n"
    if pixmap.isNull():
        return QPixmap()
    scaled = pixmap.toImage().scaled(
        side, side, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation
    )
    x, y = (scaled.width() - side) // 2, (scaled.height() - side) // 2
    square = scaled.copy(max(0, x), max(0, y), side, side)
    out = QImage(side, side, QImage.Format_ARGB32)
    out.fill(Qt.transparent)
    painter = QPainter(out)
    painter.setRenderHint(QPainter.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(0, 0, side, side, radius, radius)
    painter.setClipPath(path)
    painter.drawImage(0, 0, square)
    painter.end()
    return QPixmap.fromImage(out)


def _rounded_cover(
    png_bytes: bytes, side: int = _COVER_SIDE, radius: int = _COVER_RADIUS
) -> QPixmap:
    "\u5c01\u9762\u56fe\u7247\u5b57\u8282\uff08JPEG/PNG\uff09 \u2192 \u5c45\u4e2d\u88c1\u526a + \u5706\u89d2\u7f29\u7565\u56fe\uff08\u4fdd\u6301\u5bbd\u9ad8\u6bd4\uff09\u3002"
    img = QImage.fromData(QByteArray(png_bytes))
    return _rounded_pixmap(QPixmap.fromImage(img), side, radius)


def _placeholder_cover(side: int = _COVER_SIDE, radius: int = _COVER_RADIUS) -> QPixmap:
    "\u65e0\u5c01\u9762\u65f6\u7684\u5360\u4f4d\u56fe\uff1a\u4e3b\u9898\u5f3a\u8c03\u8272\u6de1\u5e95 + \u97f3\u7b26\u56fe\u6807\uff08\u968f\u4e3b\u9898\u5207\u6362\u91cd\u7ed8\uff09\u3002\n\n    \u8f93\u51fa\u53ea\u53d6\u51b3\u4e8e (\u5c3a\u5bf8, \u5706\u89d2, \u4e3b\u9898, \u5f3a\u8c03\u8272)\uff0c\u6309\u6b64\u4f5c\u952e\u8d70\u6a21\u5757\u7ea7\u7f13\u5b58\u2014\u2014\n    \u61d2\u52a0\u8f7d\u9875\u6eda\u52a8\u5efa\u5361\u662f\u9ad8\u9891\u8def\u5f84\uff0c\u547d\u4e2d\u76f4\u63a5\u8fd4\u56de\uff0c\u53ea\u6709\u4e3b\u9898\u5207\u6362\u540e\u7b2c\u4e00\u5f20\u5361\n    \u624d\u771f\u6b63\u91cd\u7ed8\u4e00\u6b21\u3002\n"
    key = (side, radius, str(qconfig.theme.value), qconfig.themeColor.value.name())
    cached = _PLACEHOLDER_CACHE.get(key)
    if cached is not None:
        return cached
    color = qconfig.themeColor.value
    img = QImage(side, side, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    painter = QPainter(img)
    painter.setRenderHint(QPainter.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(0, 0, side, side, radius, radius)
    painter.setClipPath(path)
    painter.fillRect(0, 0, side, side, QColor(color.red(), color.green(), color.blue(), 40))
    icon_size = 24
    FluentIcon.MUSIC.render(
        painter,
        QRect((side - icon_size) // 2, (side - icon_size) // 2, icon_size, icon_size),
        qconfig.theme,
    )
    painter.end()
    pixmap = QPixmap.fromImage(img)
    _PLACEHOLDER_CACHE[key] = pixmap
    return pixmap


class TaskCard(CardWidget):
    "\u5355\u4e2a\u5f85\u8f6c\u6362/\u5df2\u8f6c\u6362\u6587\u4ef6\u5361\u7247\u3002"

    def __init__(
        self,
        file_path: str,
        parent=None,
        meta=None,
        badge=None,
        cover=False,
        icon=False,
        platform_icon=None,
    ):
        '\u6784\u5efa\u5355\u5f20\u6587\u4ef6\u5361\u7247\u3002\n\n        ``meta`` \u4e3a ``(size, mtime)`` \u9884\u53d6\u5143\u6570\u636e\uff1a\u7531\u626b\u63cf\u7ebf\u7a0b\u6279\u91cf\u53d6\u9f50\u540e\n        \u4f20\u5165\uff0c\u5efa\u5361\u4e0d\u518d\u9010\u5361\u8bbf\u95ee\u78c1\u76d8\uff1b\u7f3a\u7701\u65f6\u56de\u9000\u4e3a\u672c\u5730 ``os.stat``\u3002\n        ``badge`` \u4e3a ``(\u6587\u672c, kind)`` \u521d\u59cb\u5fbd\u7ae0\uff1a\u8df3\u8fc7\u9ed8\u8ba4"\u5f85\u89e3\u5bc6"\u5fbd\u7ae0\u7684\n        \u521b\u5efa-\u9500\u6bc1-\u91cd\u5efa\uff0c\u957f\u5217\u8868\u6279\u91cf\u5efa\u5361\u65f6\u7701\u4e00\u534a\u5fbd\u7ae0\u63a7\u4ef6\u3002\n        ``cover=True`` \u5728\u6700\u5de6\u4fa7\u542f\u7528\u4e13\u8f91\u5c01\u9762\u4f4d\uff08\u4ec5\u5df2\u89e3\u5bc6\u9875\u4f7f\u7528\uff09\u3002\n        ``icon=True`` \u5728\u6700\u5de6\u4fa7\u542f\u7528\u5e73\u53f0\u56fe\u6807\u4f4d\uff08\u4ec5\u4efb\u52a1\u9875\u4f7f\u7528\uff09\uff0c``platform_icon``\n        \u4e3a\u5b98\u65b9 ``FluentIconBase`` \u56fe\u6807\uff08\u5982 ``PlatformIcon.QQ_MUSIC``\uff09\uff1b\u5176\n        ``path()`` \u8fd4\u56de ``:/`` qrc \u8def\u5f84\uff0c\u4e3a None \u65f6\u663e\u793a\u9ed8\u8ba4\u97f3\u4e50\u56fe\u6807\u5360\u4f4d\u56fe\u3002\n        \u4e24\u8005\u5747\u4e0d\u4f20\u65f6\u5b8c\u5168\u4e0d\u521b\u5efa\u5de6\u4fa7\u7f29\u7565\u56fe\u63a7\u4ef6\uff0c\u5e03\u5c40\u96f6\u6539\u53d8\u3002\n'
        super().__init__(parent)
        self.file_path = file_path
        # 文件大小供任务页工具栏汇总「共计大小」使用；元数据只 stat 一次
        self.size, mtime = self._meta_values(file_path, meta)
        self._status = "pending"
        self._badge = None
        self._cover_label = None
        self._has_real_cover = False  # 左侧位当前是否显示真实图片（区别于默认占位图）

        # 固定高度、宽度自适应拉伸（网格均分填满整行）：
        # 高度固定保证网格行高与实际渲染一致，不重叠
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        # 最小宽 240：与网格 6 列布局（卡宽可至约 260）兼容，避免顶破网格
        self.setMinimumWidth(240)
        self.setFixedHeight(64)

        self.hLayout = QHBoxLayout(self)
        self.hLayout.setContentsMargins(14, 10, 14, 10)
        self.hLayout.setSpacing(10)

        # 左侧缩略图位：cover（已解密页封面）/ icon（任务页平台图标）共用同一
        # 44×44 位与相同布局，插在最左侧；立即放图避免空档。两者都不传时整段
        # 跳过，卡片布局零改变。
        if cover or icon:
            self._cover_label = QLabel(self)
            self._cover_label.setFixedSize(_COVER_SIDE, _COVER_SIDE)
            self._cover_label.setAlignment(Qt.AlignCenter)
            self._cover_label.setAttribute(Qt.WA_TransparentForMouseEvents, True)
            if icon:
                self.set_platform_icon(platform_icon)
            else:
                self._cover_label.setPixmap(_placeholder_cover())
            self.hLayout.addWidget(self._cover_label, 0, Qt.AlignVCenter)

        self.textLayout = QVBoxLayout()
        self.textLayout.setSpacing(2)
        self.textLayout.setContentsMargins(0, 0, 0, 0)

        # 文件名用跑马灯：拉伸填满左侧，过长时悬停整张卡片即首尾相连无缝滚动展示完整文件名
        # （MarqueeLabel 水平策略为 Ignored：不撑宽网格列，列宽保持一致）
        self.nameLabel = MarqueeLabel(os.path.basename(file_path), self)
        self.nameLabel.setMinimumWidth(0)
        self.nameLabel.setAttribute(Qt.WA_TransparentForMouseEvents, True)

        # 单行省略号，避免文本换行撑高卡片导致网格行高不一致
        self.metaLabel = CaptionLabel(self._meta_text(mtime), self)
        self.metaLabel.setWordWrap(False)
        self.metaLabel.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Minimum)
        self.metaLabel.setMinimumWidth(0)
        self.metaLabel.setAttribute(Qt.WA_TransparentForMouseEvents, True)

        self.textLayout.addWidget(self.nameLabel)
        self.textLayout.addWidget(self.metaLabel)

        # 文件名区拉伸填满，徽章按自然宽度贴在右侧——避免给徽章固定 1/5 造成其右侧大片留白
        self.hLayout.addLayout(self.textLayout, 1)

        self._badge = None
        if badge is not None:
            self.set_badge(*badge)
        else:
            self.set_status("pending")

    @staticmethod
    def _meta_values(file_path: str, meta=None) -> tuple[int, float | None]:
        "\u53d6 (\u5927\u5c0f, \u4fee\u6539\u65f6\u95f4)\uff1b\u65e0\u9884\u53d6\u5143\u6570\u636e\u65f6\u53ea stat \u4e00\u6b21\uff0c\u5931\u8d25\u8fd4\u56de\u7a7a\u65f6\u95f4\u3002"
        if meta is not None:
            return meta[0], meta[1]
        try:
            stats = os.stat(file_path)
            return stats.st_size, stats.st_mtime
        except OSError:
            return 0, None

    def _meta_text(self, mtime) -> str:
        if mtime is None:
            return ""
        when = time.strftime("%Y-%m-%d %H:%M", time.localtime(mtime))
        return f"{format_size(self.size)} · {when}"

    def update_meta(self, size, mtime):
        "\u5237\u65b0\u65f6\u540c\u6b65\u5361\u7247\u4e0a\u7684\u5927\u5c0f / \u4fee\u6539\u65f6\u95f4\uff08\u6587\u672c\u672a\u53d8\u4e0d setText\uff09\u3002\n\n        \u5143\u6570\u636e\u53d8\u5316\u4e0d\u8be5\u89e6\u53d1\u6574\u9875\u91cd\u5efa\uff1b\u6587\u672c\u76f8\u540c\u4e5f\u4e0d\u6295\u9012 LayoutRequest\u3002\n"
        self.size = size
        text = self._meta_text(mtime)
        if self.metaLabel.text() != text:
            self.metaLabel.setText(text)

    def set_status(self, status: str):
        if status not in _STATUS_META:
            return
        self._status = status
        method, _ = _STATUS_META[status]
        # lupdate 只抽取字面量，动态 self.tr(text) 在本类上下文里没有词条；
        # 因此在这里显式列出各状态文案（模块级常量在翻译器安装前求值，不能用）。
        text = {
            "pending": self.tr("Pending"),
            "running": self.tr("Decrypting"),
            "success": self.tr("Decrypted"),
            "failed": self.tr("Failed"),
            "skipped": self.tr("Skipped"),
        }[status]
        self.set_badge(text, method)

    def set_badge(self, text: str, kind: str = "info"):
        "\u8bbe\u7f6e\u4efb\u610f\u6587\u672c\u5fbd\u7ae0\uff08kind: info / success / warning\uff09\u3002\n\n        \u6587\u672c\u4e0e\u7c7b\u578b\u90fd\u6ca1\u53d8\u65f6\u76f4\u63a5\u8fd4\u56de\uff1a\u5361\u7247\u590d\u7528 / \u72b6\u6001\u91cd\u590d\u5237\u65b0\u65f6\u7701\u53bb\n        InfoBadge \u7684\u9500\u6bc1-\u91cd\u5efa\uff08\u957f\u5217\u8868\u6eda\u52a8\u7701\u4e00\u534a\u5fbd\u7ae0\u63a7\u4ef6\u5f00\u9500\uff09\u3002\n        \u5148\u79fb\u9664\u65e7\u5fbd\u7ae0\u518d\u9500\u6bc1\uff0c\u907f\u514d deleteLater \u5ef6\u8fdf\u751f\u6548\u5bfc\u81f4\u65b0\u65e7\u5fbd\u7ae0\u540c\u5e27\u53e0\u52a0\u95ea\u70c1\u3002\n"
        if self._badge is not None and getattr(self, "_badge_key", None) == (text, kind):
            return
        self._badge_key = (text, kind)
        if self._badge is not None:
            self.hLayout.removeWidget(self._badge)
            self._badge.deleteLater()
            self._badge = None
        if kind == "success":
            self._badge = InfoBadge.success(text, parent=self)
        elif kind == "warning":
            self._badge = InfoBadge.warning(text, parent=self)
        else:
            self._badge = InfoBadge.info(text, parent=self)
        self._badge.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.hLayout.addWidget(self._badge, 0, Qt.AlignTop)  # 徽章自然宽度、贴右

    # ------------------------------------------------------------ 平台图标（任务页）
    def set_platform_icon(self, icon: FluentIconBase | None):
        "\u8bbe\u7f6e\u5e73\u53f0\u56fe\u6807\uff1bNone \u6216\u65e0\u6548\u8d44\u6e90\u56de\u9000\u9ed8\u8ba4\u97f3\u4e50\u5360\u4f4d\u56fe\u3002\n\n        ``icon`` \u4e3a\u5b98\u65b9 ``FluentIconBase`` \u56fe\u6807\uff0c\u7ecf ``icon.path()`` \u53d6\u5f97 ``:/``\n        qrc \u8d44\u6e90\u8def\u5f84\u52a0\u8f7d\uff08\u9075\u5faa\u5b98\u65b9\u81ea\u5b9a\u4e49\u56fe\u6807\u7528\u6cd5\uff09\uff0c\u518d\u590d\u7528\u4e0e\u5c01\u9762\u4e00\u81f4\u7684\u5706\u89d2\u88c1\u526a\u3002\n        \u771f\u5b9e\u5e73\u53f0\u56fe\u6807\u6807\u8bb0 ``_has_real_cover=True``\uff0c\u4e3b\u9898\u5207\u6362\u65f6\u4e0d\u91cd\u7ed8\u8986\u76d6\u3002\n"
        if self._cover_label is None:
            return
        if icon:
            # 圆角缩略图输出恒定（qrc 资源 + 固定尺寸/圆角），按资源路径作键
            # 走模块级缓存：同一平台只有第一张卡做一次缩放裁剪。资源无效时
            # 缓存的 null QPixmap 也能命中，跳过重复的无效解码。
            path = icon.path()
            key = (path, _COVER_SIDE, _COVER_RADIUS)
            pixmap = _PLATFORM_ICON_CACHE.get(key)
            if pixmap is None:
                pixmap = _rounded_pixmap(QPixmap(path))
                _PLATFORM_ICON_CACHE[key] = pixmap
            if not pixmap.isNull():
                self._cover_label.setPixmap(pixmap)
                self._has_real_cover = True
                return
        self._cover_label.setPixmap(_placeholder_cover())
        self._has_real_cover = False

    # ------------------------------------------------------------ 封面（可选能力）
    def _fade_in_cover(self):
        "\u5c01\u9762\u771f\u56fe\u6de1\u5165\uff1a\u5360\u4f4d\u56fe \u2192 \u4e13\u8f91\u5c01\u9762\u5e73\u6ed1\u8fc7\u6e21\u3002\n\n        \u6de1\u5165\u671f\u95f4\u7ed9\u7f29\u7565\u56fe\u6302 QGraphicsOpacityEffect\uff0c\u7ed3\u675f\u540e\u79fb\u9664\u2014\u2014\u7a33\u6001\u96f6\n        \u5f00\u9500\uff0c\u4e0d\u6539\u53d8\u5361\u7247\u5176\u4f59\u90e8\u5206\u7684\u5408\u6210\u65b9\u5f0f\u3002\u91cd\u5165\uff08\u5feb\u901f\u8fde\u7eed\u56de\u586b\uff09\u65f6\u5148\u6536\n        \u6389\u4e0a\u4e00\u6b21\u52a8\u753b\uff0c\u4ece\u5f53\u524d\u4e0d\u900f\u660e\u5ea6\u7ee7\u7eed\uff0c\u4e0d\u95ea\u70c1\u3002\n"
        label = self._cover_label
        if label is None:
            return
        ani = getattr(self, "_cover_fade_ani", None)
        if ani is not None:
            return  # 回填已排队：本次 setPixmap 已就位，等动画收尾即可
        effect = QGraphicsOpacityEffect(label)
        label.setGraphicsEffect(effect)
        effect.setOpacity(0.0)
        ani = QVariantAnimation(self, duration=_COVER_FADE_MS)
        ani.setStartValue(0.0)
        ani.setEndValue(1.0)
        ani.setEasingCurve(QEasingCurve.OutCubic)

        def _tick(v, eff=effect):
            eff.setOpacity(v)

        def _done(ani_ref=ani, lab=label):
            self._cover_fade_ani = None
            lab.setGraphicsEffect(None)  # 移除合成层，稳态绘制零开销
            ani_ref.deleteLater()

        ani.valueChanged.connect(_tick)
        ani.finished.connect(_done)
        self._cover_fade_ani = ani
        ani.start()

    def set_cover_pixmap(self, pixmap: QPixmap | None):
        "\u76f4\u63a5\u8d34\u5df2\u88c1\u526a\u597d\u7684 44\u00d744 \u5706\u89d2\u7f29\u7565\u56fe\uff08\u7f29\u7565\u56fe\u7f13\u5b58\u547d\u4e2d\u8def\u5f84\uff09\u3002\n\n        \u4e0e ``set_cover`` \u7684\u533a\u522b\uff1a\u8df3\u8fc7 PNG \u89e3\u7801 / \u7f29\u653e / \u5706\u89d2\u88c1\u526a\uff0c\u5b9e\u6d4b\n        40 \u5f20\u4ece\u7ea6 651ms \u964d\u5230 0.17ms\u3002``None`` \u8868\u793a\u8be5\u6587\u4ef6\u786e\u8ba4\u65e0\u5c01\u9762\uff0c\n        \u56de\u9000\u4e3b\u9898\u8272\u5360\u4f4d\u56fe\u3002\u8c03\u7528\u65b9\u8d1f\u8d23\u4fdd\u8bc1 pixmap \u5c3a\u5bf8\u4e0e\u5706\u89d2\u5df2\u5904\u7406\u5b8c\u6bd5\u3002\n"
        if self._cover_label is None:
            return
        if pixmap is not None and not pixmap.isNull():
            self._cover_label.setPixmap(pixmap)
            if not self._has_real_cover:
                self._fade_in_cover()  # 占位 → 真图：淡入过渡
            self._has_real_cover = True
        else:
            self._cover_label.setPixmap(_placeholder_cover())
            self._has_real_cover = False

    def set_cover(self, png_bytes: bytes | None) -> QPixmap | None:
        "PNG \u5b57\u8282 \u2192 \u89e3\u7801\u88c1\u526a\u5e76\u663e\u793a\uff1b\u8fd4\u56de\u751f\u6210\u7684\u7f29\u7565\u56fe\u4f9b\u8c03\u7528\u65b9\u7f13\u5b58\u3002\n\n        \u8fd4\u56de ``None`` \u8868\u793a\u65e0\u5c01\u9762 / \u5b57\u8282\u65e0\u6548\uff08\u5f53\u524d\u663e\u793a\u5360\u4f4d\u56fe\uff09\uff1b\u8c03\u7528\u65b9\u5e94\u628a\n        \u8fd9\u4e2a None \u4e5f\u7f13\u5b58\u8d77\u6765\uff0c\u907f\u514d\u5bf9\u65e0\u5c01\u9762\u6587\u4ef6\u91cd\u590d\u89e3\u7801\u3001\u91cd\u590d\u8d77 ffmpeg\u3002\n"
        if self._cover_label is None:
            return None
        if png_bytes:
            pixmap = _rounded_cover(png_bytes)
            if not pixmap.isNull():
                self._cover_label.setPixmap(pixmap)
                if not self._has_real_cover:
                    self._fade_in_cover()  # 占位 → 真图：淡入过渡
                self._has_real_cover = True
                return pixmap
        self._cover_label.setPixmap(_placeholder_cover())
        self._has_real_cover = False
        return None

    def refresh_cover_placeholder(self):
        "\u4e3b\u9898/\u5f3a\u8c03\u8272\u5207\u6362\u65f6\u91cd\u7ed8\u5360\u4f4d\u56fe\u2014\u2014\u53ea\u5f71\u54cd\u4ecd\u663e\u793a\u5360\u4f4d\u56fe\u7684\u5361\u7247\u3002"
        if self._cover_label is None or self._has_real_cover:
            return
        self._cover_label.setPixmap(_placeholder_cover())

    # ------------------------------------------------------------ 悬停驱动跑马灯
    def enterEvent(self, e):
        # 鼠标进入整张卡片：若文件名过长则开始滚动
        self.nameLabel.set_hovered(True)
        super().enterEvent(e)

    def leaveEvent(self, e):
        # 鼠标离开卡片：停止滚动并复位到开头
        self.nameLabel.set_hovered(False)
        super().leaveEvent(e)

    @property
    def status(self) -> str:
        return self._status
