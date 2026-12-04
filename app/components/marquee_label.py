"\u8dd1\u9a6c\u706f\u6807\u7b7e \u2014\u2014 \u6587\u672c\u8fc7\u957f\u65f6\u6c34\u5e73\u6eda\u52a8\uff0c\u5b8c\u6574\u5c55\u793a\u5185\u5bb9\u3002\n\n\u652f\u6301\u4e24\u79cd\u9a71\u52a8\u6a21\u5f0f\uff1a\n* ``auto=False``\uff08\u9ed8\u8ba4\uff0c\u5217\u8868\u5361\u7247\u7528\uff09\uff1a**\u9f20\u6807\u60ac\u505c**\u624d\u6eda\u52a8\uff0c\u9759\u6b62\u96f6\u5f00\u9500\uff1b\n* ``auto=True``\uff08\u5bf9\u8bdd\u6846\u8def\u5f84\u7528\uff09\uff1a**\u81ea\u52a8\u6eda\u52a8**\uff0c\u65e0\u9700\u60ac\u505c\uff0c\u6ea2\u51fa\u5373\u5f00\u59cb\u5faa\u73af\u3002\n\n\u5b9e\u73b0\uff1a\u5185\u90e8\u6301\u6709**\u4e24\u4efd\u76f8\u540c\u6587\u672c**\u7684 ``StrongBodyLabel`` / ``BodyLabel``\n\u5b50\u63a7\u4ef6\uff0c\u5916\u5c42 ``MarqueeLabel`` \u4f5c\u4e3a\u53ef\u89c6\u7a97\u53e3\uff08Qt \u9ed8\u8ba4\u628a\u5b50\u63a7\u4ef6\u88c1\u526a\u5230\u7236\u63a7\u4ef6\n\u77e9\u5f62\u5185\uff09\u3002\u4ec5\u5f53\u6587\u672c\u5bbd\u5ea6\u8d85\u8fc7\u53ef\u89c6\u5bbd\u5ea6\u65f6\uff0c\u624d\u7528\u5b9a\u65f6\u5668\u6309\u65f6\u95f4\u7247\u628a\u4e24\u4efd\u6587\u672c\u540c\u6b65\u5de6\u79fb\uff1a\n\u6eda\u52a8\u504f\u79fb\u5728\u300c\u6587\u672c\u5bbd + \u95f4\u8ddd\u300d\u5468\u671f\u5185**\u53d6\u6a21\u5faa\u73af**\uff0c\u7b2c\u4e8c\u4efd\u6587\u672c\u6070\u597d\u5728\u7b2c\u4e00\u4efd\u5b8c\u5168\n\u6eda\u51fa\u89c6\u533a\u65f6\u63a5\u66ff\u5176\u4f4d\u7f6e\uff0c\u50cf\u7d20\u7ea7\u91cd\u5408\uff0c\u89c6\u89c9\u4e0a**\u9996\u5c3e\u76f8\u8fde**\u65e0\u7f1d\u5faa\u73af\uff1b\u4e0d\u6ee1\u8db3\u6eda\u52a8\n\u6761\u4ef6\u65f6\u9759\u6001\u5de6\u5bf9\u9f50\u53ea\u663e\u793a\u4e00\u4efd\uff08\u96f6\u5f00\u9500\uff0c\u7b2c\u4e8c\u4efd\u9690\u85cf\uff09\u3002\n\u6eda\u52a8\u4e3a**\u65f6\u95f4\u9a71\u52a8**\uff08``QElapsedTimer`` \u8ba1\u91cf\u5e27\u95f4\u9694\uff09\uff1a\u5b9a\u65f6\u5668\u5e27\u7387\u6ce2\u52a8\u4e0d\u5f71\u54cd\n\u89c2\u611f\u901f\u5ea6\uff1b\u60ac\u505c\u9a71\u52a8\u6a21\u5f0f\u7ecf\u77ed\u8d77\u59cb\u5ef6\u8fdf + 0.15s \u8d77\u6b65\u52a0\u901f\u8fdb\u5165\u5168\u901f\u5faa\u73af\uff0c\u542f\u52a8\u8ddf\u624b\u3002\n\u5b50\u63a7\u4ef6\u8bbe\u4e3a\u5bf9\u9f20\u6807\u900f\u660e\uff0c\u4fdd\u8bc1\u60ac\u505c\u8fdb\u5165/\u79bb\u5f00\u4e8b\u4ef6\u843d\u5230\u672c\u63a7\u4ef6\u4e0a\u3002\n"

from PySide6.QtCore import QElapsedTimer, QSize, Qt, QTimer
from PySide6.QtWidgets import QSizePolicy, QWidget
from qfluentwidgets import BodyLabel, StrongBodyLabel


class MarqueeLabel(QWidget):
    "\u5355\u884c\u6587\u672c\uff0c\u6ea2\u51fa\u65f6\u9996\u5c3e\u76f8\u8fde\u65e0\u7f1d\u5faa\u73af\u6eda\u52a8\uff08\u60ac\u505c\u9a71\u52a8 / \u81ea\u52a8\u4e24\u79cd\u6a21\u5f0f\uff09\u3002"

    _INTERVAL = 16  # 定时器间隔（ms）≈60fps
    _SPEED = 55  # 滚动速度（像素/秒）：放慢到约 65%，长文件名更从容
    _START_DELAY = 0.15  # 悬停后起始延迟（秒）：兼顾启动速度与误触发过滤
    _RAMP = 0.15  # 起步加速时长（秒）：速度由 50% 平滑升至 100%
    _GAP = 48  # 首尾相连时相邻两份文本的间距（像素）
    _MAX_DT = 0.05  # 单帧最大计入时长（秒）：系统卡顿后防止大跳跃

    def __init__(self, text: str = "", parent=None, bold: bool = True, auto: bool = False):
        super().__init__(parent)
        self._label_cls = StrongBodyLabel if bold else BodyLabel
        # auto=True：溢出即自动滚动，不等悬停；默认 False 保持列表卡片
        # 「悬停才滚」的零开销语义（避免数百张卡常驻定时器）
        self._auto = auto
        # 首尾两份相同文本：第二份在第一份滚出后接替，实现无缝循环。
        # 第二份**按需创建**（仅在真正开始滚动时）——不滚动的卡片永远只有一份，
        # 数百张卡的启动/刷新场景下省掉约一半标签构建开销。
        self._text_color_css = None  # 文本颜色 QSS，供按需创建的文本份复用
        self._labels = [self._make_label()]
        self._offset = 0.0  # 当前滚动偏移（一个周期内取模）
        self._age = 0.0  # 本次滚动启动后的时长（秒），用于起步加速
        self._pause = 0.0  # 剩余起始延迟（秒）
        self._text_width = 0
        self._period = 1  # 滚动周期 = 文本宽 + 间距
        self._hovered = False
        self._need_scroll = False
        self._clock = QElapsedTimer()
        self._timer = QTimer(self)
        self._timer.setInterval(self._INTERVAL)
        self._timer.setTimerType(Qt.PreciseTimer)
        self._timer.timeout.connect(self._tick)
        self.setMinimumWidth(0)
        # 水平 Ignored：sizeHint（完整文本宽）不参与父布局分配，避免长文件名
        # 把所在网格列撑宽导致列宽不一致；控件仍会拉伸填满可用宽度并在其内滚动
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        if text:
            self.setText(text)

    def _make_label(self, text: str = "") -> StrongBodyLabel:
        "\u521b\u5efa\u4e00\u4efd\u6587\u672c\u5b50\u63a7\u4ef6\uff08\u5bf9\u9f20\u6807\u900f\u660e\uff0c\u60ac\u505c\u4e8b\u4ef6\u624d\u80fd\u843d\u5230\u672c\u63a7\u4ef6\uff09\u3002"
        lb = self._label_cls(text, self)
        lb.setWordWrap(False)
        lb.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        lb.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        return lb

    def text(self) -> str:
        return self._labels[0].text()

    def setTextColor(self, color):
        "\u8bbe\u7f6e\u6587\u5b57\u989c\u8272\uff08\u63a5\u6536 ``QColor`` \u6216 CSS \u989c\u8272\u5b57\u7b26\u4e32\uff09\u3002\n\n        \u76f4\u63a5\u4f5c\u7528\u5230\u6bcf\u4e00\u4efd\u6587\u672c\u5b50\u63a7\u4ef6\uff08Fluent \u5168\u5c40 QSS \u4f1a\u8986\u76d6\u7236\u63a7\u4ef6\u7ee7\u627f\u8272\uff09\uff0c\n        \u5e76\u8bb0\u5f55 CSS \u4f9b ``_ensure_second()`` \u521b\u5efa\u7684\u7b2c\u4e8c\u4efd\u6587\u672c\u590d\u7528\u3002\n"
        if isinstance(color, str):
            css = f"color: {color};"
        else:
            css = f"color: rgb({color.red()}, {color.green()}, {color.blue()});"
        self._text_color_css = css
        for lb in self._labels:
            lb.setStyleSheet(css)

    def setText(self, text: str):
        for lb in self._labels:
            lb.setText(text or "")
        self._offset = 0
        self._age = 0
        self._pause = 0
        self._recalc()

    # ------------------------------------------------------------------ 内部
    def _recalc(self):
        "\u6309\u5b8c\u6574\u6587\u672c\u5bbd\u5ea6\u5e03\u5c40\u5b50\u63a7\u4ef6\uff0c\u5e76\u636e\u5f53\u524d\u5bbd\u5ea6/\u60ac\u505c\u72b6\u6001\u51b3\u5b9a\u662f\u5426\u6eda\u52a8\u3002"
        for lb in self._labels:
            lb.adjustSize()
            if self.height() > 0:
                lb.setFixedHeight(self.height())
        self._text_width = self._labels[0].width()
        self._period = self._text_width + self._GAP
        # 宽度变化（如窗口缩放）时把偏移钳回周期内，防止越界
        if self._period > 0:
            self._offset %= self._period
        self._need_scroll = self.width() > 0 and self._text_width > self.width()
        self._place()
        self._apply_scrolling()

    def _ensure_second(self):
        "\u6309\u9700\u521b\u5efa\u7b2c\u4e8c\u4efd\u6587\u672c\uff08\u9996\u5c3e\u76f8\u8fde\u5faa\u73af\u7528\uff09\uff1b\u5df2\u5b58\u5728\u5219\u76f4\u63a5\u8fd4\u56de\u3002"
        if len(self._labels) >= 2:
            return
        lb = self._make_label(self._labels[0].text())
        lb.adjustSize()
        if self.height() > 0:
            lb.setFixedHeight(self.height())
        if self._text_color_css:
            lb.setStyleSheet(self._text_color_css)
        self._labels.append(lb)

    def _place(self):
        "\u6309\u5f53\u524d\u504f\u79fb\u6446\u653e\u9996\u5c3e\u4e24\u4efd\u6587\u672c\uff08\u504f\u79fb\u5728\u5468\u671f\u5185\u53d6\u6a21\uff0c\u56de\u7ed5\u65e0\u611f\uff09\u3002"
        p = self._period
        for k, lb in enumerate(self._labels):
            lb.move(k * p - round(self._offset), 0)

    def _apply_scrolling(self):
        "\u81ea\u52a8\u6a21\u5f0f\uff1a\u6ea2\u51fa\u5373\u6eda\u52a8\uff1b\u60ac\u505c\u6a21\u5f0f\uff1a\u8fd8\u9700\u9f20\u6807\u60ac\u505c\u3002\u5426\u5219\u9759\u6001\u590d\u4f4d\u3002\n\n        \u81ea\u52a8\u6a21\u5f0f\u8df3\u8fc7\u8d77\u59cb\u5ef6\u8fdf\uff08\u65e0\u9700\u8bef\u89e6\u53d1\u8fc7\u6ee4\uff09\uff0c\u4f46\u4ecd\u4fdd\u7559\u8d77\u6b65\u52a0\u901f\uff0c\n        \u8fdb\u5165\u5168\u901f\u524d\u89c2\u611f\u5e73\u6ed1\u3002\n"
        should = self._need_scroll and (self._auto or self._hovered)
        if should and not self._timer.isActive():
            self._ensure_second()
            self._offset = 0
            self._age = 0
            # 自动模式跳过起始延迟（无需误触发过滤），起步加速仍保留
            self._pause = 0 if self._auto else self._START_DELAY
            self._labels[1].setVisible(True)
            self._clock.start()
            self._timer.start()
        elif not should:
            if self._timer.isActive():
                self._stop()
            elif len(self._labels) > 1:
                # 静止态：隐藏第二份文本（若已创建），确保只显示一份
                self._labels[1].setVisible(False)
        self.update()

    def _stop(self):
        "\u505c\u6b62\u6eda\u52a8\u5e76\u590d\u4f4d\u5230\u5f00\u5934\uff08\u9690\u85cf\u7b2c\u4e8c\u4efd\u6587\u672c\uff0c\u82e5\u5df2\u521b\u5efa\uff09\u3002"
        self._timer.stop()
        self._offset = 0
        self._age = 0
        self._pause = 0
        if len(self._labels) > 1:
            self._labels[1].setVisible(False)
        self._labels[0].move(0, 0)

    def _tick(self):
        if self._period <= 0 or self.width() <= 0 or self._text_width <= self.width():
            self._stop()
            return
        # 时间驱动：帧间隔波动不影响观感速度；卡顿后限制单帧步长防跳跃
        dt = min(self._clock.restart() / 1000.0, self._MAX_DT)
        if self._pause > 0:
            self._pause -= dt
            self._place()
            return
        # 起步加速：启动后前 _RAMP 秒由 50% 平滑升至全速，随后恒定
        self._age += dt
        factor = 1.0 if self._age >= self._RAMP else 0.5 + 0.5 * (self._age / self._RAMP)
        step = self._SPEED * factor * dt
        # 首尾相连：偏移在「文本宽 + 间距」周期内取模，回绕时视觉无变化
        self._offset = (self._offset + step) % self._period
        self._place()

    # ------------------------------------------------------------------ 悬停驱动
    def set_hovered(self, hovered: bool):
        "\u7531\u7236\u5361\u7247\u5728\u9f20\u6807\u8fdb\u5165/\u79bb\u5f00\u6574\u5f20\u5361\u7247\u65f6\u8c03\u7528\uff0c\u9a71\u52a8\u6eda\u52a8\u542f\u505c\u3002"
        self._hovered = hovered
        self._apply_scrolling()

    # ------------------------------------------------------------------ Qt 重载
    def sizeHint(self):
        return QSize(self._text_width, self._labels[0].sizeHint().height())

    def minimumSizeHint(self):
        # 最小宽度给 0，允许被布局压缩到很窄从而触发滚动，而不是撑宽卡片
        return QSize(0, self._labels[0].sizeHint().height())

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._recalc()

    def showEvent(self, e):
        # 自动模式：重新显示时恢复滚动（hideEvent 会停表复位）。
        # 此刻布局已就绪，_recalc 能拿到真实宽度判定溢出。
        super().showEvent(e)
        if self._auto:
            self._recalc()

    def hideEvent(self, e):
        # 页面切换/控件隐藏时停表复位，避免后台空转
        super().hideEvent(e)
        if self._timer.isActive():
            self._stop()
