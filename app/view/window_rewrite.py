"\u91cd\u5199\u7248 FluentWindowBase \u2014\u2014 \u4ece main_window.py \u63d0\u53d6\u7684\u7a97\u53e3\u9aa8\u67b6\u88c5\u914d\u5c42\u3002\n\n\u5b98\u65b9 ``FluentWindowBase`` \u53ea\u8d1f\u8d23\u5efa\u7acb ``hBoxLayout`` / ``stackedWidget``\uff0c\n``addSubInterface`` \u4e0e ``removeInterface`` \u662f ``NotImplementedError``\uff1b\u5b98\u65b9\n``FluentWindow`` \u53c8\u56fa\u5b9a\u4f7f\u7528 ``FluentTitleBar`` \u4e0e\u9876\u90e8\u5bfc\u822a\u3002\u672c\u9879\u76ee\u6539\u4e3a\uff1a\n\n- ``MSFluentTitleBar`` \u901a\u680f\u6a2a\u8d2f\u7a97\u53e3\u9876\u90e8\uff08\u5e94\u7528\u56fe\u6807 + \u6807\u9898\u5728\u6700\u5de6\uff0c\u7a97\u53e3\u6309\u94ae\u5728\u6700\u53f3\uff09\uff1b\n- \u5de6\u4fa7 ``NavigationInterface`` \u4f4d\u4e8e\u6807\u9898\u680f\u6b63\u4e0b\u65b9\uff0c\u9876\u90e8\u81ea\u5e26\u6c49\u5821\u83dc\u5355\uff0c\n  ``showReturnButton=False`` \u4e0d\u5e26\u8fd4\u56de\u952e\uff1b\n- \u5c55\u5f00\u6001\u4fa7\u680f\u6536\u7a84\u5230 150px\uff0c\u5185\u5bb9\u533a\u6574\u4f53\u4e0b\u79fb 48px\u3002\n\n\u8fd9\u4e9b\u539f\u672c\u5199\u5728 ``MainWindow`` \u91cc\u7684\u91cd\u5199\u4ee3\u7801\u7edf\u4e00\u6536\u53e3\u5230\u672c\u6587\u4ef6\uff0c``MainWindow``\n\u53ea\u9700\u7ee7\u627f :class:`FluentWindowRewrite` \u5e76\u88c5\u914d\u4e1a\u52a1\u9875\u9762\u3002\n"

from PySide6.QtCore import QEasingCurve, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QAbstractScrollArea, QWidget
from qfluentwidgets import (
    MSFluentTitleBar,
    NavigationInterface,
    NavigationItemPosition,
    NavigationTreeWidget,
)
from qfluentwidgets.common.icon import FluentIconBase
from qfluentwidgets.common.router import qrouter
from qfluentwidgets.window.fluent_window import FluentWindowBase


class FluentWindowRewrite(FluentWindowBase):
    "\u91cd\u5199\u7a97\u53e3\u9aa8\u67b6\uff1a\u901a\u680f\u6807\u9898\u680f + \u6807\u9898\u680f\u4e0b\u65b9\u7684\u53ef\u6298\u53e0\u5bfc\u822a\u3002"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_window_frame()

    def _init_window_frame(self):
        "\u88c5\u914d\u7a97\u53e3\u9aa8\u67b6\uff08MSFluentWindow \u5e03\u5c40 + \u53ef\u6298\u53e0\u5bfc\u822a\uff09\u3002\n\n        \u6807\u9898\u680f\uff08MSFluentTitleBar\uff09\u901a\u680f\u6a2a\u8d2f\u7a97\u53e3\u9876\u90e8\uff1a\u5e94\u7528\u56fe\u6807 + \u6807\u9898\u5728\u6700\u5de6\u3001\n        \u7a97\u53e3\u63a7\u5236\u6309\u94ae\u5728\u6700\u53f3\uff1b\u5bfc\u822a\u680f\u4e0e\u5185\u5bb9\u533a\u6574\u4f53\u4e0b\u79fb 48px\uff0c\u4f4d\u4e8e\u6807\u9898\u680f\u4e0b\u65b9\u3002\n        \u5bfc\u822a\u9876\u90e8\u81ea\u5e26\u6c49\u5821\u83dc\u5355\uff08\u53ef\u5c55\u5f00/\u6536\u8d77\u4fa7\u8fb9\u680f\uff09\uff0c\u4e0d\u5e26\u8fd4\u56de\u952e\n        \uff08showReturnButton=False\uff09\u3002\n"
        self.setTitleBar(MSFluentTitleBar(self))

        # MSFluentTitleBar 默认在窗口图标前留 20px，图标中心比导航图标偏右；
        # 收窄到 15px，使窗口图标与汉堡/导航图标视觉同轴。
        title_layout = self.titleBar.hBoxLayout
        leading_spacer = title_layout.itemAt(0).spacerItem() if title_layout.count() else None
        if leading_spacer is not None:
            leading_spacer.changeSize(15, leading_spacer.sizeHint().height())

        self.navigationInterface = NavigationInterface(
            self, showMenuButton=True, showReturnButton=False
        )
        # 缩窄展开态侧栏；仅改面板宽度，不移动图标，保持图标与汉堡按钮同轴
        self.navigationInterface.setExpandWidth(150)

        # 内容整体下移 48px，为通栏标题栏留出空间
        self.hBoxLayout.setContentsMargins(0, 48, 0, 0)
        self.hBoxLayout.addWidget(self.navigationInterface)
        self.hBoxLayout.addWidget(self.stackedWidget, 1)

        self.titleBar.raise_()
        self.titleBar.setAttribute(Qt.WA_StyledBackground)

    def addSubInterface(
        self,
        interface: QWidget,
        icon: FluentIconBase | QIcon | str,
        text: str,
        position=NavigationItemPosition.TOP,
        parent=None,
        isTransparent=False,
    ) -> NavigationTreeWidget:
        "\u6dfb\u52a0\u5b50\u9875\u9762\uff08\u9700\u5148\u8bbe\u7f6e interface.objectName\uff09\u3002\n\n        \u903b\u8f91\u4e0e qfluentwidgets.FluentWindow.addSubInterface \u4fdd\u6301\u4e00\u81f4\u3002\n"
        if not interface.objectName():
            raise ValueError("The object name of `interface` can't be empty string.")

        parentRouteKey = parent
        if parent and isinstance(parent, QWidget):
            parentRouteKey = parent.objectName()
            if not parentRouteKey:
                raise ValueError("The object name of `parent` can't be empty string.")

        interface.setProperty("isStackedTransparent", isTransparent)
        self.stackedWidget.addWidget(interface)

        routeKey = interface.objectName()
        item = self.navigationInterface.addItem(
            routeKey=routeKey,
            icon=icon,
            text=text,
            onClick=lambda: self.switchTo(interface),
            position=position,
            tooltip=text,
            parentRouteKey=parentRouteKey,
        )

        # 首个页面：建立 currentChanged 联动并设为默认路由
        if self.stackedWidget.count() == 1:
            self.stackedWidget.currentChanged.connect(self._onCurrentInterfaceChanged)
            self.navigationInterface.setCurrentItem(routeKey)
            qrouter.setDefaultRouteKey(self.stackedWidget, routeKey)

        self._updateStackedBackground()
        return item

    def switchTo(self, interface: QWidget):
        "\u5207\u6362\u5230\u6307\u5b9a\u9875\u9762\uff08\u8986\u5199\uff1apop-in \u5207\u5c4f\u7f13\u52a8 OutQuad \u2192 OutCubic\uff09\u3002\n\n        \u5b98\u65b9 ``FluentWindowBase.switchTo`` \u8d70 pop-in\uff08\u65b0\u9875\u81ea +76px \u6ed1\u5165\n        300ms\uff09\uff0c\u7f13\u52a8\u53d6 ``PopUpAniStackedWidget`` \u7684\u9ed8\u8ba4 OutQuad\uff1bOutCubic\n        \u8d77\u6b65\u66f4\u5feb\u3001\u6536\u5c3e\u51cf\u901f\u66f4\u7ef5\u957f\uff0c\u9875\u300c\u7a33\u7a33\u505c\u4f4f\u300d\u7684\u89c2\u611f\u66f4\u597d\u3002\u5bfc\u822a\u9ad8\u4eae /\n        \u8def\u7531\u63a8\u9001\u7531 ``currentChanged \u2192 _onCurrentInterfaceChanged`` \u8054\u52a8\uff0c\n        \u4e0e\u5b98\u65b9\u8def\u5f84\u4e00\u81f4\uff0c\u8fd9\u91cc\u53ea\u6362\u7f13\u52a8\u66f2\u7ebf\u3002\n"
        # 与 StackedWidget.setCurrentWidget 保持同等行为：直接调 view 层
        # 传入自定义缓动（StackedWidget.setCurrentWidget 未暴露该参数），
        # 滚动区页面回到顶部的前置逻辑一并保留。
        if isinstance(interface, QAbstractScrollArea):
            interface.verticalScrollBar().setValue(0)
        self.stackedWidget.view.setCurrentWidget(interface, False, True, 300, QEasingCurve.OutCubic)

    def removeInterface(self, interface, isDelete=False):
        "\u79fb\u9664\u5b50\u9875\u9762\u3002"
        self.navigationInterface.removeWidget(interface.objectName())
        self.stackedWidget.removeWidget(interface)
        interface.hide()

        if isDelete:
            interface.deleteLater()
