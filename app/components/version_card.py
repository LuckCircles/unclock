"\u5de5\u5177\u7248\u672c\u5361\u7247 + \u5361\u7247\u5bb9\u5668 \u2014\u2014 \u5b98\u65b9 Fluent \u4e3b\u9898\u8272\uff0c\u65e0\u81ea\u5b9a\u4e49 QSS\u3002"

from html import escape

from PySide6.QtCore import QFile, QSize, Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
from qfluentwidgets import (
    CaptionLabel,
    CardWidget,
    FluentIcon,
    InfoBadge,
    StrongBodyLabel,
    ToolTipFilter,
    ToolTipPosition,
    TransparentToolButton,
)


def _fluent_tip(widget, text: str, position=ToolTipPosition.TOP_RIGHT):
    "\u628a\u539f\u751f ``QToolTip`` \u6362\u6210 Fluent \u98ce\u683c ``ToolTip``\uff08\u4e3b\u9898\u8272 / \u5706\u89d2 / \u6295\u5f71 / \u6de1\u5165\uff09\u3002\n\n    ``ToolTipFilter`` \u62e6\u622a ``QEvent.ToolTip``\uff0c\u9f20\u6807\u8fdb\u5165 300ms \u540e\u663e\u793a\u6d6e\u5c42\uff1b\n    ``toolTipDuration=-1`` \u8ba9\u63d0\u793a\u5728\u9f20\u6807\u79fb\u5f00\u65f6\u624d\u9690\u85cf\uff0c\u4fbf\u4e8e\u9605\u8bfb\u5b8c\u6574\u7f51\u5740\u3002\n    \u8fd4\u56de\u7684\u8fc7\u6ee4\u5668\u5fc5\u987b\u88ab\u6301\u6709\uff0c\u5426\u5219 Python \u4fa7\u5bf9\u8c61\u53ef\u80fd\u88ab\u56de\u6536\u5bfc\u81f4\u6d6e\u5c42\u5931\u6548\u3002\n    \u53c2\u8003\uff1ahttps://qfluentwidgets.com/zh/pages/components/tooltip\n"
    widget.setToolTip(text)
    widget.setToolTipDuration(-1)
    tip = ToolTipFilter(widget, showDelay=300, position=position)
    widget.installEventFilter(tip)
    return tip


class VersionCard(CardWidget):
    "\u5de5\u5177\u7248\u672c\u5361\u7247\uff08\u81ea\u9002\u5e94\u7d27\u51d1\u7248\uff0c\u6837\u5f0f\u7531 Fluent \u4e3b\u9898\u63a5\u7ba1\uff09\u3002"

    #: 右下角分享按钮被点击时带出官网地址；打开浏览器由 view 层负责，
    #: 组件层不直接调用系统服务（与 PathCard 的 clicked → view 一致）。
    homepage_requested = Signal(str)

    def __init__(
        self,
        title: str,
        image_path: str,
        description: str = "",
        parent=None,
        *,
        homepage: str = "",
    ):
        super().__init__(parent)
        self.base_title = title
        self.homepage = homepage

        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumWidth(0)
        self.setFixedHeight(64)

        self.hLayout = QHBoxLayout(self)
        self.hLayout.setContentsMargins(14, 10, 14, 10)
        self.hLayout.setSpacing(10)

        # 图标
        self.iconLabel = QLabel(self)
        if QFile.exists(image_path):
            self.iconLabel.setPixmap(
                QPixmap(image_path).scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )
        self.iconLabel.setFixedSize(40, 40)

        # 文本区
        self.textLayout = QVBoxLayout()
        self.textLayout.setSpacing(2)
        self.textLayout.setContentsMargins(0, 0, 0, 0)

        self.nameVersionLabel = StrongBodyLabel(title, self)
        self.nameVersionLabel.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Minimum)

        # 功能描述（固定文案，不随路径变化，避免长路径截断）
        self.descLabel = CaptionLabel(description, self)
        self.descLabel.setWordWrap(False)
        self.descLabel.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Minimum)

        # 状态徽章（官方 Fluent 主题色）
        self.readyBadge = InfoBadge.success(self.tr("Ready"), parent=self)
        self.missBadge = InfoBadge.warning(self.tr("Missing"), parent=self)

        # 相应提示：徽章说明状态含义（检测中两枚都隐藏，提示也不会触发）
        self._tip_filters = [
            _fluent_tip(
                self.readyBadge,
                self._status_tip(
                    self.tr("Ready"), self.tr("Detected successfully and ready for decryption")
                ),
                ToolTipPosition.TOP,
            ),
            _fluent_tip(
                self.missBadge,
                self._status_tip(
                    self.tr("Missing"), self.tr("Check the tool file or set a new path in Settings")
                ),
                ToolTipPosition.TOP,
            ),
        ]

        # 右侧列：顶部徽章 / 底部官网分享按钮。两枚徽章共用一行，同一时刻
        # 只有一个可见；行宽固定取较宽者，避免检测结果到达时文本区宽度跳动。
        self.badgeRow = QWidget(self)
        self.badgeRow.setFixedWidth(
            max(self.readyBadge.sizeHint().width(), self.missBadge.sizeHint().width())
        )
        self.badgeLayout = QHBoxLayout(self.badgeRow)
        self.badgeLayout.setContentsMargins(0, 0, 0, 0)
        self.badgeLayout.setSpacing(0)
        self.badgeLayout.addStretch(1)
        self.badgeLayout.addWidget(self.readyBadge, 0, Qt.AlignVCenter)
        self.badgeLayout.addWidget(self.missBadge, 0, Qt.AlignVCenter)

        # 分享按钮：右下角 20px 透明图标，悬停显示官网地址，点击发信号给 view
        self.shareButton = TransparentToolButton(FluentIcon.SHARE, self)
        self.shareButton.setFixedSize(20, 20)
        self.shareButton.setIconSize(QSize(14, 14))
        self.shareButton.setCursor(Qt.PointingHandCursor)
        share_tip = ""
        if homepage:
            share_tip = self._share_tip()
        self.shareButton.setVisible(bool(homepage))
        self.shareButton.clicked.connect(self._on_share_clicked)
        self._tip_filters.append(
            _fluent_tip(self.shareButton, share_tip, ToolTipPosition.TOP_RIGHT)
        )

        self.rightLayout = QVBoxLayout()
        self.rightLayout.setContentsMargins(0, 0, 0, 0)
        self.rightLayout.setSpacing(0)
        self.rightLayout.addWidget(self.badgeRow, 0, Qt.AlignTop)
        self.rightLayout.addStretch(1)
        self.rightLayout.addWidget(self.shareButton, 0, Qt.AlignBottom | Qt.AlignRight)

        self.textLayout.addWidget(self.nameVersionLabel)
        self.textLayout.addWidget(self.descLabel)

        self.hLayout.addWidget(self.iconLabel, 0, Qt.AlignTop)
        self.hLayout.addLayout(self.textLayout, 1)
        self.hLayout.addLayout(self.rightLayout, 0)

        # 初始 neutral：后台检测结果到达前两个徽章都隐藏（避免启动瞬间闪 MISS）
        self.readyBadge.setVisible(False)
        self.missBadge.setVisible(False)

    # ===== 提示文案（构建时经 self.tr 翻译；语言切换后由 refresh_tips 重建） =====
    def _status_tip(self, head: str, body: str) -> str:
        "\u5fbd\u7ae0\u72b6\u6001\u63d0\u793a\uff1a\u6807\u9898\u542b\u5de5\u5177\u540d\uff0c\u65e0\u6cd5\u6574\u53e5\u67e5\u8868\uff0c\u53ea\u80fd\u6784\u5efa\u65f6\u62fc\u88c5\u3002"
        return f"<b>{escape(self.base_title)} {head}</b><br/>{body}"

    def _share_tip(self) -> str:
        website = self.tr("Official website")
        hint = self.tr("Click to open in the default browser")
        return (
            f"<b>{escape(self.base_title)} · {website}</b><br/>{escape(self.homepage)}<br/>{hint}"
        )

    def refresh_tips(self):
        "\u8bed\u8a00\u5207\u6362\u540e\u91cd\u5efa\u4e09\u5904 Fluent \u63d0\u793a\uff08ToolTipFilter \u52a8\u6001\u8bfb\u53d6 toolTip\uff09\u3002"
        self.readyBadge.setToolTip(
            self._status_tip(
                self.tr("Ready"), self.tr("Detected successfully and ready for decryption")
            )
        )
        self.missBadge.setToolTip(
            self._status_tip(
                self.tr("Missing"), self.tr("Check the tool file or set a new path in Settings")
            )
        )
        if self.homepage:
            self.shareButton.setToolTip(self._share_tip())

    def update_info(self, version: str, ready: bool = True):
        value = version
        if "um v" in version:
            value = version.replace("um ", "")
        elif version.lower().startswith("ffmpeg "):
            value = version.replace("ffmpeg ", "")

        self.nameVersionLabel.setText(f"{self.base_title} {value}")
        self._set_badge_state(ready)

    def set_detecting(self):
        "\u68c0\u6d4b\u4e2d\u72b6\u6001\uff1a\u663e\u793a\u63d0\u793a\u6587\u672c\uff0c\u5fbd\u7ae0 neutral\uff08\u540e\u53f0\u68c0\u6d4b\u7ed3\u679c\u5230\u8fbe\u524d\u4e0d\u4eae\u706f\uff09\u3002"
        status = self.tr("Detecting...")
        self.nameVersionLabel.setText(f"{self.base_title} {status}")
        self.readyBadge.setVisible(False)
        self.missBadge.setVisible(False)

    def _set_badge_state(self, ready: bool):
        self.readyBadge.setVisible(ready)
        self.missBadge.setVisible(not ready)

    def _on_share_clicked(self):
        "\u53f3\u4e0b\u89d2\u5206\u4eab\u6309\u94ae\uff1a\u628a\u5b98\u7f51\u5730\u5740\u4ea4\u7ed9 view \u5c42\u6253\u5f00\uff08\u65e0\u5730\u5740\u65f6\u4e0d\u54cd\u5e94\uff09\u3002"
        if self.homepage:
            self.homepage_requested.emit(self.homepage)
