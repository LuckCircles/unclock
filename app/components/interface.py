"\u9875\u9762\u57fa\u7c7b \u2014\u2014 \u56fa\u5b9a\u5934\u90e8\uff08stickyLayout\uff09+ \u6eda\u52a8\u5185\u5bb9\uff08vLayout\uff09\u53cc\u533a\u7ed3\u6784\u3002\n\n\u4e0d\u9700\u8981\u7f6e\u9876\u5185\u5bb9\u7684\u9875\u9762\uff08\u9996\u9875 / \u8bbe\u7f6e / \u65e5\u5fd7\uff09\u53ea\u7528 ``vLayout``\uff0c\u5e03\u5c40\u4e0e\u65e7\u7248\u4e00\u81f4\uff1b\n\u9700\u8981\u5de5\u5177\u680f\u7f6e\u9876\u7684\u9875\u9762\uff08\u4efb\u52a1 / \u5df2\u89e3\u5bc6\uff09\u628a\u5de5\u5177\u680f\u653e\u8fdb ``stickyLayout``\u3001\u5217\u8868\u653e\u8fdb\n``vLayout``\u2014\u2014\u5782\u76f4\u6eda\u52a8\u53ea\u53d1\u751f\u5728\u5185\u5bb9\u533a\uff0c\u7f6e\u9876\u5de5\u5177\u680f\u59cb\u7ec8\u53ef\u89c1\u3001\u4e0d\u968f\u5361\u7247\u4e0b\u62c9\u3002\n\n\u6eda\u52a8\u533a**\u89c6\u53e3**\u5c3a\u5bf8\u53d8\u5316\uff08\u7a97\u53e3\u7f29\u653e / \u6eda\u52a8\u6761\u663e\u9690\uff09\u7ecf\u4e8b\u4ef6\u8fc7\u6ee4\u5668\u901a\u77e5\u5b50\u7c7b\n\uff08``_on_viewport_resized``\uff09\uff1a\u9875\u9762 resizeEvent \u89e6\u53d1\u65f6\u5185\u5d4c\u6eda\u52a8\u533a\u5c1a\u672a\u88ab\u5e03\u5c40\n\u5237\u65b0\uff0c\u89c6\u53e3\u5bbd\u5ea6\u4f1a\u6ede\u540e\u4e00\u5e27\uff0c\u6309\u89c6\u53e3\u5bbd\u5ea6\u7b97\u7f51\u683c\u5217\u6570\u7684\u9875\u9762\u5fc5\u987b\u8d70\u6b64\u94a9\u5b50\u3002\n"

from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import QVBoxLayout, QWidget
from qfluentwidgets import ScrollArea


class Interface(QWidget):
    "\u6240\u6709\u9875\u9762\u7684\u57fa\u7c7b\uff1a\u56fa\u5b9a\u5934\u90e8 + \u6eda\u52a8\u5185\u5bb9\u53cc\u533a\u9aa8\u67b6\u3002"

    def __init__(self, object_name: str, parent=None):
        super().__init__(parent)
        self._object_name = object_name

        # 页面级布局：固定头部 + 滚动内容（零边距，边距由两区自行管理）
        self.pageLayout = QVBoxLayout(self)
        self.pageLayout.setContentsMargins(0, 0, 0, 0)
        self.pageLayout.setSpacing(0)

        # 固定头部区：不随内容滚动；无内容时零高度零边距，与旧版单区一致
        self.stickyLayout = QVBoxLayout()
        self.stickyLayout.setContentsMargins(0, 0, 0, 0)
        self.stickyLayout.setSpacing(0)
        self.pageLayout.addLayout(self.stickyLayout)

        # 滚动内容区（旧版 Interface 自身即此 ScrollArea，现内嵌为子区）
        self.scrollArea = ScrollArea(self)
        # 视口尺寸变化 → 通知子类重排（此时视口已是新宽度，比页面 resizeEvent 准）
        self.scrollArea.viewport().installEventFilter(self)
        self.view = QWidget()
        self.vLayout = QVBoxLayout(self.view)
        self.vLayout.setContentsMargins(30, 30, 30, 30)
        self.vLayout.setSpacing(20)
        self.vLayout.setAlignment(Qt.AlignTop)
        self.scrollArea.setWidget(self.view)
        self.scrollArea.setWidgetResizable(True)
        # 让滚动区背景透明，融入主窗口的主题背景色，
        # 避免内容区出现与窗口不一致的白色/深色分层色块
        self.scrollArea.enableTransparentBackground()
        self.pageLayout.addWidget(self.scrollArea, 1)

        self.setObjectName(object_name)

    def eventFilter(self, obj, event):
        # 滚动区视口尺寸变化（窗口缩放 / 滚动条显隐）→ 通知子类重排
        if obj is self.scrollArea.viewport() and event.type() == QEvent.Resize:
            self._on_viewport_resized()
        return super().eventFilter(obj, event)

    def _on_viewport_resized(self):
        "\u89c6\u53e3\u5c3a\u5bf8\u53d8\u5316\u94a9\u5b50\u2014\u2014\u9700\u8981\u6309\u5bbd\u5ea6\u91cd\u6392\u7f51\u683c\u7684\u9875\u9762\u91cd\u5199\u6b64\u65b9\u6cd5\u3002"
