# coding: utf-8
"""重写版 FluentWindowBase —— 从 main_window.py 提取的窗口骨架装配层。

官方 ``FluentWindowBase`` 只负责建立 ``hBoxLayout`` / ``stackedWidget``，
``addSubInterface`` 与 ``removeInterface`` 是 ``NotImplementedError``；官方
``FluentWindow`` 又固定使用 ``FluentTitleBar`` 与顶部导航。本项目改为：

- ``MSFluentTitleBar`` 通栏横贯窗口顶部（应用图标 + 标题在最左，窗口按钮在最右）；
- 左侧 ``NavigationInterface`` 位于标题栏正下方，顶部自带汉堡菜单，
  ``showReturnButton=False`` 不带返回键；
- 展开态侧栏收窄到 150px，内容区整体下移 48px。

这些原本写在 ``MainWindow`` 里的重写代码统一收口到本文件，``MainWindow``
只需继承 :class:`FluentWindowRewrite` 并装配业务页面。
"""

from typing import Union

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
    """重写窗口骨架：通栏标题栏 + 标题栏下方的可折叠导航。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_window_frame()

    def _init_window_frame(self):
        """装配窗口骨架（MSFluentWindow 布局 + 可折叠导航）。

        标题栏（MSFluentTitleBar）通栏横贯窗口顶部：应用图标 + 标题在最左、
        窗口控制按钮在最右；导航栏与内容区整体下移 48px，位于标题栏下方。
        导航顶部自带汉堡菜单（可展开/收起侧边栏），不带返回键
        （showReturnButton=False）。
        """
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
        icon: Union[FluentIconBase, QIcon, str],
        text: str,
        position=NavigationItemPosition.TOP,
        parent=None,
        isTransparent=False,
    ) -> NavigationTreeWidget:
        """添加子页面（需先设置 interface.objectName）。

        逻辑与 qfluentwidgets.FluentWindow.addSubInterface 保持一致。
        """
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
        """切换到指定页面（覆写：pop-in 切屏缓动 OutQuad → OutCubic）。

        官方 ``FluentWindowBase.switchTo`` 走 pop-in（新页自 +76px 滑入
        300ms），缓动取 ``PopUpAniStackedWidget`` 的默认 OutQuad；OutCubic
        起步更快、收尾减速更绵长，页「稳稳停住」的观感更好。导航高亮 /
        路由推送由 ``currentChanged → _onCurrentInterfaceChanged`` 联动，
        与官方路径一致，这里只换缓动曲线。
        """
        # 与 StackedWidget.setCurrentWidget 保持同等行为：直接调 view 层
        # 传入自定义缓动（StackedWidget.setCurrentWidget 未暴露该参数），
        # 滚动区页面回到顶部的前置逻辑一并保留。
        if isinstance(interface, QAbstractScrollArea):
            interface.verticalScrollBar().setValue(0)
        self.stackedWidget.view.setCurrentWidget(
            interface, False, True, 300, QEasingCurve.OutCubic)

    def removeInterface(self, interface, isDelete=False):
        """移除子页面。"""
        self.navigationInterface.removeWidget(interface.objectName())
        self.stackedWidget.removeWidget(interface)
        interface.hide()

        if isDelete:
            interface.deleteLater()
