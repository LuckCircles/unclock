"FlowLayout \u6269\u5c55\uff1a\u5f3a\u5236\u5076\u6570\u5217 + \u5b89\u5168\u79fb\u9664\uff08\u542b\u5360\u4f4d\u683c\uff09\u3002\n\n\u4f9b ``GridCardContainer`` \u66ff\u6362 ``QGridLayout`` \u4f7f\u7528\uff0c\u6ee1\u8db3\u9879\u76ee\u786c\u7ea6\u675f\uff1a\n\n- \u5217\u6570\u6052\u4e3a\u5076\u6570\uff082/4/6\u2026\uff09\u2014\u2014 ``AdaptiveFlowLayout`` \u539f\u751f\u4e0d\u5f3a\u5236\u5076\uff1b\n- \u5361\u7247\u5bbd\u5ea6\u6309\u884c\u5747\u644a\u62c9\u4f38\u94fa\u6ee1\u6574\u884c\uff0c\u4e24\u4fa7\u4e0d\u7559\u7a7a\u767d\uff08\u7ee7\u627f AdaptiveFlowLayout\uff09\uff1b\n- ``needAni`` \u56fa\u5b9a\u5173\u95ed\uff1a\u539f\u751f\u6bcf\u5361\u4e00\u4e2a ``QPropertyAnimation`` \u5e76\u884c\u4f4d\u79fb\uff0c\u662f\n  \u9879\u76ee\u66fe\u4e3a\u6027\u80fd\u4f18\u5316\u6389\u7684\u6a21\u5f0f\uff08\u5168\u5c4f\u5207\u6362\u987f\u632b\uff09\uff0c\u6539\u7531\u57fa\u7c7b\u81ea\u5199\u7684\u5355\u52a8\u753b FLIP \u63a5\u7ba1\uff1b\n- \u8986\u5199 ``takeAt(index)`` \u5b89\u5168\u79fb\u9664\u4efb\u610f item\uff1a``FlowLayout.takeAt`` \u4f1a\u8c03\u7528\n  ``item.widget().property('flowAni')``\uff0c\u5bf9 ``QSpacerItem``\uff08``widget()`` \u4e3a\n  None\uff09\u89e6\u53d1 ``AttributeError``\uff0c\u4e14\u53ea\u8fd4\u56de ``.widget()`` \u4e22\u6389 item \u672c\u8eab\u2014\u2014\n  PySide6/Qt \u5185\u90e8\u8c03\u7528 ``takeAt`` \u65f6\u671f\u671b\u62ff\u5230 ``QLayoutItem``\uff0c\u62ff\u5230 widget \u4f1a\n  RuntimeWarning \u5e76\u5bfc\u81f4\u6761\u76ee\u6f0f\u6302\uff08\u5b9e\u6d4b\u91cd\u6392\u540e count \u4e22\u5931\uff09\u3002\u8fd9\u91cc\u8fd4\u56de item \u672c\u8eab\uff0c\n  \u5360\u4f4d\u683c\u4e5f\u53ef\u5b89\u5168\u56de\u6536\u8fdb\u6c60\u590d\u7528\u3002\n\n\u5217\u6570\u8ba1\u7b97\u4e0e ``GridCardContainer`` \u57fa\u7c7b\u5171\u7528\u6a21\u5757\u7ea7 ``calc_cards_per_row``\n\uff08\u540c\u516c\u5f0f\u3001\u540c\u53d6\u5076\u89c4\u5219\uff09\uff0c\u4fdd\u8bc1\u57fa\u7c7b\u4ee5\u4e3a\u7684\u5217\u6570 == \u5e03\u5c40\u5b9e\u9645\u6446\u51fa\u7684\u5217\u6570\u3002\n"

from PySide6.QtCore import QPoint, QRect, QSize
from PySide6.QtWidgets import QLayout, QLayoutItem, QWidgetItem
from qfluentwidgets import AdaptiveFlowLayout


def calc_cards_per_row(available_width: int, card_min_width: int, space_x: int) -> int:
    "\u8ba1\u7b97\u6bcf\u884c\u5361\u7247\u6570\uff1a\u5411\u4e0b\u53d6\u5076\u3001\u6700\u5c0f 2\u3002\n\n    ``EvenFlowLayout._doLayout`` \u4e0e ``GridCardContainer`` \u57fa\u7c7b\u5171\u7528\u540c\u4e00\u516c\u5f0f\uff0c\n    \u4fdd\u8bc1\u57fa\u7c7b\u4ee5\u4e3a\u7684\u5217\u6570 == \u5e03\u5c40\u5b9e\u9645\u6446\u51fa\u7684\u5217\u6570\u2014\u2014\u61d2\u52a0\u8f7d\u7269\u5316/\u56de\u6536\u7684\u884c\u8ba1\u7b97\u3001\n    FLIP \u4f4d\u79fb\u90fd\u4f9d\u8d56\u4e8c\u8005\u4e25\u683c\u4e00\u81f4\uff0c\u7edd\u4e0d\u80fd\u5404\u5199\u4e00\u4efd\u4ea7\u751f\u504f\u5dee\u3002\n"
    if card_min_width + space_x <= 0:
        return 2
    raw = (available_width + space_x) // (card_min_width + space_x)
    cols = raw if raw % 2 == 0 else max(raw - 1, 2)
    return max(cols, 2)


class EvenFlowLayout(AdaptiveFlowLayout):
    "AdaptiveFlowLayout \u7684\u5076\u6570\u5217\u53d8\u4f53 + \u5360\u4f4d\u683c\u5b89\u5168\u79fb\u9664\u3002"

    def __init__(self, parent=None, card_min_width: int = 260):
        # needAni=False：禁用每卡位移动画；isTight=False：隐藏卡片仍占位，
        # 与基类「回收时 hide 但保留几何位」的策略一致
        super().__init__(parent, needAni=False, isTight=False)
        # 与基类 _CARD_MIN_W 对齐，保证列数公式一致
        self._widgetMinimumWidth = card_min_width
        # 几何缓存：懒加载物化/回收是占位格↔卡片的同索引原位互换，两者
        # 同高（64）同宽，目标矩形完全一致，无需每次都全量 _doLayout。
        # 缓存最近一次真实布局（move=True）的 rect / 高度 / item 数，
        # rect 与数量均未变且未被标记脏时直接短路返回，把滚动物化从
        # O(n) 降到 O(k)（k=变化卡片数）。heightForWidth 纯查询单独缓存。
        self._geo_dirty = True
        self._last_layout_rect = QRect()
        self._last_height = 0
        self._last_count = -1
        self._last_hfw_width = -1
        self._last_hfw_height = 0
        # FLIP 位移动画期间冻结几何写入：动画逐帧 setGeometry 才是权威，
        # 这段时间内任何 LayoutRequest 都不得把卡片拉回布局终点（"闪回"根因）。
        self._geometry_locked = False

    def set_geometry_locked(self, locked: bool):
        "\u51bb\u7ed3/\u89e3\u51bb\u5e03\u5c40\u7684\u51e0\u4f55\u5199\u5165\uff08\u53ea\u6321 move=True\uff0c\u9ad8\u5ea6\u67e5\u8be2\u4ecd\u53ef\u7528\uff09\u3002\n\n        \u51bb\u7ed3\u671f\u95f4 ``_doLayout`` \u4ecd\u8fd4\u56de\u7f13\u5b58\u9ad8\u5ea6\uff08\u6eda\u52a8\u6761\u9ad8\u5ea6\u7a33\u5b9a\uff09\uff0c\u4f46\u4e0d\u89e6\u78b0\n        \u4efb\u4f55 item \u51e0\u4f55\u2014\u2014FLIP \u52a8\u753b\u7684\u9010\u5e27\u63d2\u503c\u72ec\u5360\u51e0\u4f55\u6240\u6709\u6743\u3002\u89e3\u51bb\u65f6\u6807\u810f\uff0c\n        \u4e0b\u4e00\u6b21\u5e03\u5c40\u8bf7\u6c42\u6309\u6700\u65b0\u89c6\u53e3\u91cd\u7b97\u4e00\u6b21\uff0c\u4fdd\u8bc1\u52a8\u753b\u6536\u5c3e\u540e\u51e0\u4f55\u7cbe\u786e\u5bf9\u9f50\u3002\n"
        if self._geometry_locked == locked:
            return
        self._geometry_locked = locked
        if not locked:
            self._geo_dirty = True
            # Qt 层也必须失效：只标自定义 _geo_dirty 时，QLayout.activate()
            # 仍认为布局有效而短路，_doLayout(move=True) 根本不会被调用——
            # 卡片停留在 FLIP 插值中途 / 旧列几何（实测宽屏还原后 row51+
            # y=6808，终态应 3774），表现即「切换窗口后卡片卡在错位处」。
            QLayout.invalidate(self)

    def invalidate(self):
        "\u6807\u8bb0\u51e0\u4f55\u810f\uff1a\u4e0b\u6b21 _doLayout \u5fc5\u987b\u5168\u91cf\u91cd\u7b97\uff08\u6570\u91cf\u53d8\u5316/\u5916\u90e8\u5931\u6548\uff09\u3002"
        self._geo_dirty = True
        super().invalidate()

    def insertWidget(self, index, w):
        "\u6309\u6241\u5e73\u7d22\u5f15\u63d2\u5165\u63a7\u4ef6\u3002\n\n        \u8986\u5199 FlowLayout.insertWidget\uff1a\u539f\u7248\u65e0\u6761\u4ef6\u8c03\u7528 ``addChildWidget(w)``\uff0c\n        \u5f53 ``w`` \u5df2\u662f\u672c\u5e03\u5c40\u7236\u5bb9\u5668\uff08scrollContent\uff09\u7684\u5b50\u63a7\u4ef6\u2014\u2014\u5373\u91cd\u6392\u65f6\u56de\u586b\u7684\n        \u7f13\u5b58\u5361\u7247\u3001\u6216\u56de\u6536\u540e\u590d\u7528\u7684\u5361\u7247\u2014\u2014Qt \u5185\u90e8\u4f1a\u68c0\u6d4b\u5230\u5b83\u66fe\u5c5e\u672c\u5e03\u5c40\u5e76\u5148\n        ``takeAt`` \u6458\u9664\uff0c\u6070\u597d\u6458\u6389\u521a ``insertItem`` \u8fdb\u53bb\u7684\u9879\uff0c\u5bfc\u81f4\u5361\u7247\u4e22\u5931\n        \uff08count \u51cf\u5c11\uff09\u3002\u8fd9\u91cc\u5bf9\u5df2\u5728\u6b63\u786e\u7236\u5bb9\u5668\u4e0b\u7684\u63a7\u4ef6\u8df3\u8fc7 ``addChildWidget``\n        \uff08reparent \u4e0e\u4e8b\u4ef6\u8fc7\u6ee4\u5668\u90fd\u5df2\u5c31\u4f4d\uff09\uff1b\u9996\u6b21\u63d2\u5165\u7684\u65b0\u5361\uff08\u7236\u5bb9\u5668\u4e0d\u540c\uff09\u4ecd\n        \u8d70 ``addChildWidget`` \u5b8c\u6210 reparent\u3002\n"
        self.insertItem(index, QWidgetItem(w))
        if w.parentWidget() is not self.parentWidget():
            self.addChildWidget(w)
        self._onWidgetAdded(w, index)

    def _doLayout(self, rect: QRect, move: bool):
        "\u590d\u5236\u7236\u7c7b\u51e0\u4f55\u7b97\u6cd5\uff08cardsPerRow \u53d6\u5076\uff09\uff0c\u5e76\u52a0\u51e0\u4f55\u7f13\u5b58\u77ed\u8def\u3002\n\n        \u61d2\u52a0\u8f7d\u6eda\u52a8\u7269\u5316\u662f\u5360\u4f4d\u683c\u2194\u5361\u7247\u7684\u540c\u7d22\u5f15\u539f\u4f4d\u4e92\u6362\uff1a\u4e24\u8005\u540c\u9ad8\uff0864\uff09\u540c\u5bbd\uff0c\n        \u76ee\u6807\u77e9\u5f62\u5b8c\u5168\u4e00\u81f4\uff0c\u5168\u91cf\u91cd\u7b97\u7eaf\u5c5e\u6d6a\u8d39\u3002\u8fd9\u91cc\u7f13\u5b58\u6700\u8fd1\u4e00\u6b21\u771f\u5b9e\u5e03\u5c40\n        \uff08move=True\uff09\u7684 rect / \u9ad8\u5ea6 / item \u6570\u2014\u2014rect \u4e0e\u6570\u91cf\u5747\u672a\u53d8\u3001\u4e14\u672a\u88ab\n        \u6807\u8bb0\u810f\u65f6\u76f4\u63a5\u77ed\u8def\u8fd4\u56de\uff0c\u628a\u6eda\u52a8\u7269\u5316\u7684 O(n) \u5168\u91cf\u904d\u5386\u964d\u5230 O(1) \u8fd4\u56de\u3002\n        heightForWidth \u662f\u7eaf\u67e5\u8be2\uff08move=False\uff09\uff0c\u4e0d\u4fee\u6539 widget \u51e0\u4f55\uff0c\u5355\u72ec\n        \u7f13\u5b58\u5bbd\u5ea6\u2192\u9ad8\u5ea6\uff0c\u907f\u514d QScrollArea \u91cd\u590d\u67e5\u8be2\u65f6\u53cd\u590d\u904d\u5386\u5168\u90e8 item\u3002\n"
        n = len(self._items)
        if move and self._geometry_locked:
            # FLIP 动画期间：几何由逐帧插值独占，布局只保留高度查询结果
            return self._last_height
        if move:
            # 真实布局：rect 未变、未脏、item 数未变 → 几何已应用，直接复用
            if not self._geo_dirty and rect == self._last_layout_rect and n == self._last_count:
                return self._last_height
            total = self._compute_layout(rect, move=True)
            self._last_layout_rect = QRect(rect)
            self._last_count = n
            self._last_height = total
            self._geo_dirty = False
            # 真实布局后高度即权威值，heightForWidth 同宽查询直接复用
            self._last_hfw_width = rect.width()
            self._last_hfw_height = total
            return total
        # heightForWidth 纯查询：宽度未变、未脏、数量未变 → 复用
        if not self._geo_dirty and rect.width() == self._last_hfw_width and n == self._last_count:
            return self._last_hfw_height
        total = self._compute_layout(rect, move=False)
        self._last_hfw_width = rect.width()
        self._last_hfw_height = total
        return total

    def _compute_layout(self, rect: QRect, move: bool):
        "\u5b9e\u9645\u51e0\u4f55\u8ba1\u7b97\uff08\u4e0e\u7236\u7c7b\u9010\u884c\u7b49\u4ef7\uff0c\u4ec5 cardsPerRow \u53d6\u5076 + \u672b\u5217\u5403\u4f59\u50cf\u7d20\uff09\u3002"
        aniRestart = False
        margin = self.contentsMargins()
        spaceX = self.horizontalSpacing()
        spaceY = self.verticalSpacing()

        availableWidth = rect.width() - margin.left() - margin.right()

        # 列数公式与基类 GridCardContainer 共用 calc_cards_per_row，避免分叉
        cardsPerRow = calc_cards_per_row(availableWidth, self._widgetMinimumWidth, spaceX)

        if cardsPerRow > 1:
            cardWidth = (availableWidth - (cardsPerRow - 1) * spaceX) // cardsPerRow
        else:
            cardWidth = availableWidth

        if self._widgetMaximumWidth is not None and cardWidth > self._widgetMaximumWidth:
            cardWidth = self._widgetMaximumWidth

        x = rect.x() + margin.left()
        y = rect.y() + margin.top()
        rowHeight = 0
        colIndex = 0

        for i, item in enumerate(self._items):
            if item.widget() and not item.widget().isVisible() and self.isTight:
                continue

            nextX = x + cardWidth + spaceX

            if colIndex >= cardsPerRow > 0:
                x = rect.x() + margin.left()
                y = y + rowHeight + spaceY
                nextX = x + cardWidth + spaceX
                rowHeight = 0
                colIndex = 0

            if move:
                w_card = cardWidth
                if colIndex == cardsPerRow - 1:
                    # 最后一列吃掉整数除法的余数像素，保证整行精确铺满、右侧
                    # 不留缝隙（QGridLayout 的 setColumnStretch 原生铺满，
                    # AdaptiveFlowLayout 用 // 整除会剩 1~几 px 空白）
                    w_card = rect.x() + rect.width() - margin.right() - x
                targetSize = QSize(w_card, item.sizeHint().height())
                target = QRect(QPoint(x, y), targetSize)
                if not self.needAni:
                    item.setGeometry(target)
                elif i < len(self._anis) and target != self._anis[i].endValue():
                    self._anis[i].stop()
                    self._anis[i].setEndValue(target)
                    aniRestart = True

            x = nextX
            rowHeight = max(rowHeight, item.sizeHint().height())
            colIndex += 1

        if self.needAni and aniRestart:
            self._aniGroup.stop()
            self._aniGroup.start()

        return y + rowHeight + margin.bottom() - rect.y()

    def replace_item(self, pos: int, new_item: QLayoutItem) -> QLayoutItem:
        "\u539f\u4f4d\u66ff\u6362 pos \u5904\u7684 item\uff0c\u590d\u7528\u5176\u51e0\u4f55\uff0c\u4e0d\u89e6\u53d1\u5168\u91cf\u91cd\u6392\u3002\u8fd4\u56de\u65e7 item\u3002\n\n        \u61d2\u52a0\u8f7d\u7269\u5316\uff08\u5360\u4f4d\u683c\u2192\u5361\u7247\uff09\u4e0e\u56de\u6536\uff08\u5361\u7247\u2192\u5360\u4f4d\u683c\uff09\u662f\u540c\u7d22\u5f15\u4e92\u6362\uff1a\u4e24\u8005\n        \u540c\u9ad8\u540c\u5bbd\uff0c\u76ee\u6807\u77e9\u5f62\u5b8c\u5168\u4e00\u81f4\u3002\u76f4\u63a5\u66ff\u6362 ``_items[pos]`` \u5e76\u628a\u65b0 item\n        \u8bbe\u5230\u65e7\u51e0\u4f55\uff0c\u8df3\u8fc7 invalidate\u2014\u2014\u907f\u514d\u6bcf\u6b21\u6eda\u52a8\u7269\u5316\u90fd\u8d70 O(n) \u5168\u91cf\n        ``_doLayout``\uff08\u5b9e\u6d4b 1500 \u9879\u5355\u6b21 activate \u7ea6 21ms\uff0c\u8d85\u51fa\u4e00\u5e27\u9884\u7b97\uff09\u3002\n        \u4ec5\u5f53\u65e7\u51e0\u4f55\u65e0\u6548\uff08\u5c1a\u672a\u5e03\u5c40\u8fc7\uff0c\u5982\u521d\u59cb\u5316\u94fa\u683c\u524d\uff09\u65f6\u624d\u6807\u8bb0\u810f\uff0c\u56de\u9000\u5230\n        \u4e0b\u6b21\u5168\u91cf\u8ba1\u7b97\u3002\u65b0 widget \u82e5\u7236\u5bb9\u5668\u4e0d\u5bf9\u4f1a\u5148 reparent \u5230\u5e03\u5c40\u7236\u5bb9\u5668\u3002\n"
        old = self._items[pos]
        geo = old.geometry()
        w = new_item.widget()
        if w is not None and w.parentWidget() is not self.parentWidget():
            w.setParent(self.parentWidget())
        self._items[pos] = new_item
        if geo.width() > 0 and geo.height() > 0:
            new_item.setGeometry(geo)
        else:
            self._geo_dirty = True
        return old

    def takeAt(self, index: int):
        "\u5b89\u5168\u79fb\u9664\u5e76\u8fd4\u56de\u7d22\u5f15\u5904\u7684 QLayoutItem\uff08\u542b QSpacerItem\uff09\u3002\n\n        \u8986\u5199 ``FlowLayout.takeAt``\uff1a\u539f\u7248\u5bf9\u5360\u4f4d\u683c\u5d29\u6e83\uff08``widget()`` \u4e3a None \u65f6\n        \u8bbf\u95ee ``.property('flowAni')``\uff09\uff0c\u4e14\u8fd4\u56de ``.widget()`` \u800c\u975e item \u672c\u8eab\u2014\u2014\n        Qt \u5185\u90e8\u8c03\u7528 ``takeAt`` \u65f6\u671f\u671b ``QLayoutItem``\uff0c\u62ff\u5230 widget \u4f1a\u89e6\u53d1\n        RuntimeWarning \u5e76\u6f0f\u6302\u6761\u76ee\u3002\u8fd9\u91cc\u8fd4\u56de item \u672c\u8eab\uff0c``needAni=False`` \u6545\u65e0\n        \u52a8\u753b\u9700\u6e05\u7406\uff08\u4ecd\u505a\u517c\u5bb9\u6e05\u7406\u4ee5\u9632\u672a\u6765\u5f00\u542f\uff09\u3002\n"
        if 0 <= index < len(self._items):
            item = self._items.pop(index)
            w = item.widget()
            if w is not None:
                ani = w.property("flowAni")
                if ani:
                    try:
                        self._anis.remove(ani)
                        self._aniGroup.removeAnimation(ani)
                        ani.deleteLater()
                    except (ValueError, RuntimeError):
                        pass
            return item
        return None
