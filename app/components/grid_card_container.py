'\u5361\u7247\u7f51\u683c\u5bb9\u5668\u57fa\u7c7b \u2014\u2014 \u56fa\u5b9a\u5de5\u5177\u680f + \u72ec\u7acb\u6eda\u52a8\u5361\u7247\u7f51\u683c\u53cc\u533a\u9aa8\u67b6\u3002\n\n\u9875\u9762\u7ed3\u6784\uff08\u4efb\u52a1\u7ba1\u7406 / \u5df2\u89e3\u5bc6\u4e24\u9875\u5171\u7528\uff09\uff1a\n- \u4e0a\u4fa7\uff1a\u5de5\u5177\u680f\u5361\u7247\u56fa\u5b9a\uff0c\u4e0d\u968f\u5217\u8868\u6eda\u52a8\uff1b\n- \u4e0b\u4fa7\uff1a\u72ec\u7acb\u6eda\u52a8\u533a\u57df\uff0c\u5185\u90e8\u662f\u81ea\u9002\u5e94\u5217\u6570\u7684\u5361\u7247\u7f51\u683c\u2014\u2014\u6eda\u52a8\u6761\u5728\u6eda\u52a8\u533a\u5185\u90e8\uff0c\n  \u4e0d\u518d\u8d34\u7740\u7a97\u53e3\u53f3\u7f18\u8d2f\u7a7f\u5de5\u5177\u680f\u9ad8\u5ea6\u3002\n\n\u5b50\u7c7b\u94a9\u5b50\uff1a\n- ``_make_card(item)``\uff1a\u7531\u6761\u76ee\u6784\u5efa\u5355\u5f20\u5361\u7247\uff08\u5fc5\u9009\uff09\uff1b\n- ``_sort_items(items)``\uff1a\u91cd\u5efa\u524d\u5bf9\u6761\u76ee\u9884\u6392\u5e8f\uff08\u9ed8\u8ba4\u4fdd\u6301\u539f\u987a\u5e8f\uff09\u2014\u2014\u6e10\u8fdb\u586b\u5145\u8def\u5f84\n  \u76f4\u63a5\u6309\u6b64\u987a\u5e8f\u9010\u5f20\u8865\u683c\u3001\u4e0d\u8d70 ``_sort_cards()``\uff0c\u6545\u9700\u5728\u6b64\u4fdd\u8bc1\u521d\u59cb\u987a\u5e8f\uff1b\n- ``_sort_cards()``\uff1a\u91cd\u6392\u524d\u5bf9 ``_cards`` \u6392\u5e8f\uff08\u9ed8\u8ba4\u4fdd\u6301\u65e2\u6709\u987a\u5e8f\uff0c\u4ec5\u5373\u65f6\u9875\uff09\uff1b\n- ``_visible_cards()``\uff1a\u8fd4\u56de\u53c2\u4e0e\u6392\u5e03\u7684\u5361\u7247\uff08\u9ed8\u8ba4\u5168\u90e8\uff0c\u4f9b\u641c\u7d22/\u8fc7\u6ee4\u9875\u8986\u5199\uff0c\u4ec5\u5373\u65f6\u9875\uff09\uff1b\n- ``_lazy_filter()``\uff1a\u61d2\u52a0\u8f7d\u9875\u7684\u6761\u76ee\u8fc7\u6ee4\uff08\u9ed8\u8ba4\u5168\u90e8\u6761\u76ee\uff09\uff1b\n- ``_update_count()``\uff1a\u5237\u65b0\u5de5\u5177\u680f\u8ba1\u6570\u4e0e\u7a7a\u72b6\u6001\u63d0\u793a\uff08\u5fc5\u9009\uff09\uff1b\n- ``_on_card_removed(card)``\uff1a\u5361\u7247\u88ab\u79fb\u9664\u65f6\u7684\u8054\u52a8\uff08\u9ed8\u8ba4\u65e0\u64cd\u4f5c\uff09\u3002\n\n\u4e24\u79cd\u586b\u5145\u6a21\u5f0f\uff1a\n- \u5373\u65f6\u6a21\u5f0f\uff08\u9ed8\u8ba4\uff09\uff1a\u6761\u76ee\u9010\u4e2a\u5efa\u5361\u5165\u7f51\u683c\uff0c\u65f6\u95f4\u7247\u5206\u6279\u9632\u5047\u6b7b\uff1b\n- \u61d2\u52a0\u8f7d\u6a21\u5f0f\uff08\u7c7b\u5c5e\u6027 ``lazy_fill = True``\uff09\uff1a\u5148\u4e3a\u5168\u90e8\u6761\u76ee\u94fa QSpacerItem\n  \u5360\u4f4d\u683c\uff08\u7eaf\u51e0\u4f55\u5bf9\u8c61\u800c\u975e\u63a7\u4ef6\uff0c\u5343\u7ea7\u6761\u76ee\u94fa\u683c\u4e5f\u53ea\u82b1\u51e0\u6beb\u79d2\uff09\uff0c\u771f\u5b9e\u5361\u7247\n  \u6eda\u52a8\u5230\u89c6\u53e3\u5185\uff08\u4e0a\u4e0b\u5404\u9884\u8f7d 2 \u884c\uff09\u624d\u6309\u9700\u521b\u5efa\u2014\u2014\u9996\u5c4f\u4e0e\u6eda\u52a8\u5747\u4e0d\u5361\u987f\uff0c\n  \u6eda\u52a8\u6761\u9ad8\u5ea6\u59cb\u7ec8\u6b63\u786e\u3002\n\n\u5165\u573a\u5448\u73b0\uff08\u7c7b\u5c5e\u6027 ``fade_in = True``\uff09\uff1a\u65b0\u5efa\u5361\u7247\u5148\u5728\u540c\u4e00\u5e27\u6302 opacity=0\n\u7684\u900f\u660e\u5ea6\u6548\u679c\uff0c\u518d\u7531**\u5355\u4e2a QVariantAnimation \u65f6\u95f4\u8f74**\u6309\u300c\u884c\u7ea7\u9519\u5cf0\u300d\u9a71\u52a8\n\u6574\u6279\u6de1\u5165\u2014\u2014\u540c\u6392\u5361\u7247\u540c\u523b\u542f\u52a8\uff0c\u4e00\u6392\u63a5\u4e00\u6392\u94fa\u5f00\uff0c\u5f62\u6210\u7011\u5e03\u6d41\u300c\u9010\u884c\u6d6e\u73b0\u300d\u3002\n\u6574\u6279\u53ea\u6709\u4e00\u4e2a\u52a8\u753b\u5bf9\u8c61\u9010\u5e27\u6279\u91cf\u5237\u900f\u660e\u5ea6\uff08\u66ff\u4ee3\u65e7\u7684\u6bcf\u5361\u4e00\u4e2a QPropertyAnimation\uff09\uff0c\n\u900f\u660e\u5ea6\u53ea\u6539\u7ed8\u5236\u3001\u4e0d\u6539\u51e0\u4f55\uff0c\u7ed3\u675f\u65f6\u7acb\u5373\u5378\u8f7d\u6548\u679c\u6062\u590d\u539f\u751f\u7ed8\u5236\uff0c\n\u56e0\u6b64\u4e0d\u4f1a\u89e6\u53d1 Qt \u5e03\u5c40\u8865\u7b97\uff08\u4e0d\u4ea7\u751f\u5361\u7247\u4f4d\u79fb\uff09\u3002\n\n\u5217\u6570\u5207\u6362\u5448\u73b0\uff08\u7c7b\u5c5e\u6027 ``relayout_motion = True``\uff09\uff1a\u5168\u5c4f / \u6700\u5927\u5316\u5bfc\u81f4\n2 \u5217 \u2194 4 \u5217\uff08\u6216\u66f4\u591a\uff09\u65f6\u8d70 FLIP \u52a8\u753b\u2014\u2014\u91cd\u6392\u524d\u5feb\u7167\u89c6\u53e3\u5361\u7247\u65e7\u51e0\u4f55\uff08First\uff09\uff0c\n\u5e03\u5c40\u6536\u655b\u5230\u65b0\u51e0\u4f55\uff08Last\uff09\u540e\u628a\u5361\u7247\u653e\u56de\u65e7\u4f4d\u7f6e\uff08Invert\uff09\uff0c\u518d\u7528\u5355\u4e2a\nQVariantAnimation \u9010\u5e27\u63d2\u503c x/y/w/h \u64ad\u653e\u5230\u65b0\u4f4d\u7f6e\uff08Play\uff09\u3002\u5217\u6570\u53d8\u5316\u4f1a\u540c\u65f6\n\u6539\u53d8\u4f4d\u7f6e\u548c\u5217\u5bbd\uff0c\u56e0\u6b64\u63d2\u503c\u7684\u662f\u5b8c\u6574 QRect \u800c\u975e\u4ec5 move()\u3002\u65e0\u65e7\u51e0\u4f55\u7684\u65b0\u8fdb\n\u89c6\u53e3\u5361\u7247\u540c\u6b65\u77ed\u6de1\u5165\uff0c\u4e0e\u4f4d\u79fb\u5171\u7528\u4e00\u4e2a\u52a8\u753b\u5bf9\u8c61\uff0c\u4e0d\u589e\u52a0\u5e76\u53d1\u52a8\u753b\u3002\n\n\u51e0\u4f55\u91cd\u6392\u4e0e\u52a8\u753b\u64ad\u653e\u523b\u610f\u89e3\u8026\uff1a\u5217\u6570\u8df3\u53d8\u65f6**\u7acb\u5373**\u91cd\u6392\uff08\u6eda\u52a8\u6761/\u7269\u5316\u6309\u65b0\u5217\u6570\n\u8ba1\u7b97\uff0c\u4e0d\u51fa\u73b0"\u65e0\u6eda\u52a8\u6761 / \u6eda\u4e0d\u52a8"\u7684\u4e2d\u95f4\u6001\uff09\uff0c\u4f46 FLIP \u5ef6\u540e\u5230\u89c6\u53e3\u5c3a\u5bf8\u7a33\u5b9a\u540e\n\u624d\u64ad\u4e00\u6b21\uff1b\u7a97\u53e3\u6700\u5927\u5316 / \u8fd8\u539f\u81ea\u5e26\u7ea6 250ms \u7684\u7cfb\u7edf\u52a8\u753b\uff0c\u671f\u95f4 Resize \u6bcf\u9694\n\u51e0\u5341\u6beb\u79d2\u5c31\u6765\u4e00\u6b21\uff0c\u82e5\u5217\u6570\u4e00\u53d8\u5c31\u7acb\u5373\u64ad 300ms \u52a8\u753b\uff0c\u4f1a\u88ab\u540e\u7eed Resize \u7684\u6536\u655b\n\u903b\u8f91\u5207\u6210\u51e0\u6bb5\uff0c\u8868\u73b0\u4e3a"\u95ea\u4e00\u4e0b\u518d\u8df3\u5230\u4f4d\u7f6e"\u3002\u52a8\u753b\u64ad\u653e\u671f\u95f4\u51bb\u7ed3\u5e03\u5c40\u51e0\u4f55\u5199\u5165\uff0c\n\u907f\u514d\u4efb\u4f55 LayoutRequest \u628a\u5361\u7247\u62c9\u56de\u7ec8\u70b9\uff1b\u4e24\u9875\u5171\u7528\u540c\u4e00\u8c03\u5ea6\u5165\u53e3\uff0c\u786e\u4fdd\u4efb\u52a1\u9875\n\u4e0e\u5df2\u89e3\u5bc6\u9875\u52a8\u753b\u65f6\u673a\u3001\u53c2\u6570\u3001\u6536\u655b\u884c\u4e3a\u5b8c\u5168\u4e00\u81f4\u3002\n'

import time
from collections import deque

from PySide6.QtCore import (
    QEasingCurve,
    QEvent,
    QRect,
    Qt,
    QTimer,
    QVariantAnimation,
)
from PySide6.QtWidgets import (
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QSizePolicy,
    QSpacerItem,
    QVBoxLayout,
    QWidget,
    QWidgetItem,
)
from qfluentwidgets import CardWidget, ScrollArea

from ..common.logger import logger
from .empty_status import EmptyStatusWidget
from .flow_layout_ex import EvenFlowLayout, calc_cards_per_row

# 网格热路径诊断日志开关。滚动跨行、列数切换时这些 debug 行会逐帧同步写
# app.log，且 f-string 在调用前就已完成拼接；默认关闭，排查布局问题时临时
# 置 True 即可恢复原有诊断输出。
_PERF_LOG = False

# 网格布局参数：卡片最小宽 + 水平间距，用于计算列数。
# 列数取偶（2/4/6…）并随窗口宽度自适应：视口每多容纳一列（≥_CARD_MIN_W）
# 就加列；卡片始终拉伸填满整行，两侧不留空白。
_CARD_MIN_W = 260
_H_SPACING = 12
# 网格垂直间距 + 卡片固定行高（与 TaskCard.setFixedHeight(64) 一致）：
# 懒加载按此计算视口覆盖的行范围
_V_SPACING = 10
_ROW_H = 64
# 占位格 hint 高度：FlowLayout 的行高 = max(本行 item.sizeHint().height())，
# 卡片固定高 64（TaskCard.setFixedHeight(64)），故占位格必须也是 64，所有
# 行 stride 才统一为 64+10=74，滚动条高度不随物化逐行漂移、卡片位置不累积
# 偏移（历史「上下晃动」根因）。与 _pin_content_height() 的
# rows*(_ROW_H+_V_SPACING)-_V_SPACING 计算一致。
_SPACER_H = _ROW_H
# 视口外保留行数：超出 [视口-KEEP, 视口+KEEP] 的卡片回收为占位格。
# 比 _LAZY_PRELOAD_ROWS(2) 大，避免小幅来回滚动反复建卡（单卡构建约 3.5ms）。
_LAZY_KEEP_ROWS = 4
# 回收卡片复用池上限：常驻卡片约 60 张，留一倍余量；超出直接销毁。
# 实测滚完千级列表会触发 956 次 _make_card（单卡约 3.5ms，累计 3.3s），
# 复用后只需首次建卡，后续滚动仅重绑文本/徽章/封面。
_CARD_POOL_MAX = 96
# 时间片分批建卡：单帧构建满此预算（毫秒）即让出事件循环。
# 卡片构建耗时不一（磁盘 stat / 徽章控件创建），按时间切片比固定张数
# 分批更能把每帧开销稳定压在一帧预算内，填充期间交互不卡顿。
_FILL_BUDGET_MS = 12
# 滚动物化的单帧时间预算（毫秒）：单帧新建卡片张数不固定为常数——按最近
# 建卡耗时（指数滑动平均 ``_card_build_ema_ms``）自适应算出
# ``张数 = 帧预算 / 单卡耗时``。旧实现固定 6 张/帧，而实测单卡构建约
# 9.5ms（Fluent 控件树 + 占位图绘制），一帧 57ms 远超 16.7ms 帧预算，
# 是高速滚动逐批顿挫的直接来源；自适应后慢机自动降为 2~3 张保帧率，
# 缩略图缓存命中变快后自动放宽。超限部分仍 singleShot(0) 下帧续传
# （已物化条目天然跳过，续传零重复）。
_MATERIALIZE_FRAME_BUDGET_MS = 12
# 自适应单帧新建上限：防复用路径的极快测量值（亚毫秒）把单帧建卡数
# 放大到一次建满整屏，反而重回建卡风暴
_MATERIALIZE_MAX_NEW = 24
# 视口 resize 重排防抖（毫秒）：拖拽缩放 / 全屏切换时合并连续 resize 事件，
# 只在尺寸稳定后重排一次。原 40ms 在 Windows 最大化动画（约 250ms）期间
# 会被帧间隙（偶发 45~60ms）切开，触发 2~3 次全量摘挂；提到 80ms 覆盖
# 常见动画空档，改为一次到位，延迟仍低于人眼可感知的 100ms。
_RELAYOUT_DEBOUNCE_MS = 80
# FLIP 动画启动防抖（毫秒）：列数变化时几何立即收敛，动画等视口尺寸稳定
# 后再播一次。每次 Resize 都会重置该计时器，覆盖 Windows 最大化/还原的
# 整段系统动画（约 250ms），避免 300ms 位移被切成几段中途收敛。
_MOTION_START_DELAY_MS = 80
# 懒加载视口外预载行数：上下各多建几行，滚动方向上提前物化
_LAZY_PRELOAD_ROWS = 2
# 瀑布流入场（单时间轴引擎）：帧节拍 / 行级错峰间隔 / 单卡淡入时长 /
# 滚动物化的短淡入。错峰按**行**不按张——同排卡片同刻启动，整屏铺开
# 时长比按张减半（40 张 10 排从 ~1s 缩到 ~0.5s），「逐行铺开」的瀑布流
# 观感也更明确。缓动 OutQuart 由节拍器逐帧手工插值（无动画对象参与），
# 起步利落、收尾绵长；插值按绝对时间换算，帧延迟下一帧一次追平、不累积。
_FADE_TICK_MS = 16
_FADE_STAGGER_MS = 18
_FADE_DURATION_MS = 260
_FADE_SCROLL_MS = 170
# 批量短淡入 / 同步脉冲仍由 QVariantAnimation 驱动，缓动沿用 OutQuart；
# 错峰时间轴改为逐帧手工插值（_out_quart），不建动画对象。
_FADE_EASING = QEasingCurve.OutQuart


def _out_quart(t: float) -> float:
    "OutQuart \u7f13\u52a8 ``1-(1-t)^4``\uff08\u6de1\u5165\u63d2\u503c\u624b\u5de5\u8ba1\u7b97\uff0c\u4e0d\u5efa\u52a8\u753b\u5bf9\u8c61\uff09\u3002"
    u = 1.0 - t
    return 1.0 - u * u * u * u


# 全屏/缩放导致列数变化后的 FLIP 位移动画（First-Last-Invert-Play）：
# 重排前快照视口卡片旧几何，重排收敛后把卡片放回旧位置，再用单个动画
# 逐帧插值到新几何。只作用于视口附近几十张，开销与卡片总量无关。
# 位移用 OutCubic（起步利落、落位绵长），与瀑布流入场的 OutQuart 刻意
# 区分：几何移动比透明度变化更需要「稳稳停住」的收尾。
_RELAYOUT_MOVE_MS = 300
_RELAYOUT_MOVE_EASING = QEasingCurve.OutCubic
# 无旧几何可插值（列数变化后新进入视口）的卡片：不从 0 开始，短淡入补位，
# 避免凭空闪现。与位移共用一个动画对象，不额外增加并发动画。
_RELAYOUT_FADE_MIN = 0.72
# 单次最多错峰淡入的卡片数：超出部分（视口外）直接完全显示，
# 避免千级列表把动画拖到数秒；40 张 ≈ 5 行 8 列首屏，覆盖典型视口。
_FADE_MAX_CARDS = 40
# 非刷新内部扫描的原地脉冲 / 空列表刷新反馈：目标从该透明度回到 1.0。
# 刻意不从 0 开始、不做错峰——这些场景要的是「闪一次」，而不是把整屏
# 清空后自上而下重新铺一遍；用户主动刷新走 replay_from_top() 的瀑布流。
_REPLAY_MIN_OPACITY = 0.45
_REPLAY_PULSE_MS = 200
# 刷新瀑布流的起始透明度：不能从 0 开始。旧实现把首屏所有卡片同帧置为
# 全透明再逐张淡入，点击刷新的一瞬间整屏空白（用户即见「白屏」；连点两次
# 每次都从头清零，表现为「全白」）。保留自上而下的刷新顺序，但每张卡片
# 始终可见——用轻微变暗 + 恢复表达「正在刷新」。
_REPLAY_SWEEP_MIN_OPACITY = 0.55


class GridCardContainer(QWidget):
    "\u56fa\u5b9a\u5de5\u5177\u680f + \u6eda\u52a8\u5361\u7247\u7f51\u683c\u7684\u9875\u9762\u9aa8\u67b6\uff08\u6d88\u9664\u4e24\u9875\u7ea6 60% \u7684\u91cd\u590d\u4ee3\u7801\uff09\u3002"

    # 懒加载开关：True 时仅创建视口内可见卡片（大数据量页面开启）
    lazy_fill = False
    # 瀑布流入场：新建卡片按网格顺序错峰淡入（只改绘制，不改几何）
    fade_in = True
    # 列数切换位移动画：全屏 / 最大化导致 2 列 ↔ 4 列（或更多）时，
    # 卡片沿插值路径滑到新格位，而非瞬间硬切。纯几何动画，不影响布局算法。
    relayout_motion = True
    # 回收卡片复用池上限（懒加载页覆写 _park_card 时使用）
    card_pool_max = _CARD_POOL_MAX

    def __init__(self, object_name: str, parent=None):
        super().__init__(parent)
        self._object_name = object_name
        self._cards = []
        self._grid_cols = 0
        self._pending_paths = deque()  # 分批建卡的在途路径队列
        self._filling = False  # 渐进填充进行中：抑制空状态提示闪现
        self._fill_restore_value = None  # 渐进重建前的滚动位置（填充完成时恢复）
        self._fill_frozen = False  # 渐进重建期间冻结页面绘制（隐藏中间态）
        self._fill_refresh = False  # 本轮重建是否来自「刷新」（决定回顶部 / 恢复视点）

        # 懒加载状态（lazy_fill=True 的页面使用）
        self._items = []  # 全量数据条目（对基类不透明：路径或元组）
        self._view = []  # 过滤排序后的展示条目
        self._card_cache = {}  # 已物化卡片：item → card
        self._spacer_at = {}  # 未物化占位格：item → QSpacerItem
        self._spacer_pool = []  # 可复用占位格池（重排时零新建）
        self._card_pool = []  # 回收可复用的卡片（子类决定如何重新绑定）
        self._pos_of = {}  # item → 当前 _view 中的位置（回收定位）
        self._last_view = None  # 上次重排的视图（视图+列数均未变则短路）
        self._last_visible_items = None  # 上次通知子类的「屏幕内」条目（内容变化才再通知）
        # 分帧物化的续传是否已排队：尺寸变化每帧都会调用物化，若不防重入
        # 会投递多条续传链，又退化成建卡风暴（连续切换卡顿的根因）。
        self._materialize_queued = False
        # 最近单卡物化耗时（毫秒，指数滑动平均）：自适应单帧建卡预算的数据
        # 源。初始 2ms → 首帧预算 6 张（与旧固定值一致），首卡实测后立即收敛。
        self._card_build_ema_ms = 2.0
        # 锚定滚动位置期间忽略 scroll 回调对 FLIP 的收敛：锚定是重排的
        # 一部分，不是用户滚动，不该打断刚登记的位移动画。
        self._anchor_in_progress = False

        # 视口 resize 重排防抖：拖拽缩放期间合并连续事件，停下后重排一次
        self._relayoutTimer = QTimer(self)
        self._relayoutTimer.setSingleShot(True)
        self._relayoutTimer.setInterval(_RELAYOUT_DEBOUNCE_MS)
        self._relayoutTimer.timeout.connect(self._on_relayout_timeout)
        # 即时页短路判据：上次参与排布的卡片序列（id 元组）。列数与序列
        # 都没变时几何本就正确，导航切页 / 滚动条显隐引发的 Resize 不该
        # 触发整页摘挂。
        self._last_layout_seq = None
        # 页面隐藏期间收到的重排请求：showEvent 里补排一次即可
        self._relayout_pending = False

        # 瀑布流入场：单时间轴批量淡入。``_stagger_fade = (cards, start_ms)``
        # 为待淡入卡片与每卡起始毫秒偏移（行级错峰：同排同刻），由一个
        # PreciseTimer 逐帧驱动整批插值——替代旧的「队列 + 节拍器 + 每卡
        # 一个 QPropertyAnimation」（40 个动画对象抢事件循环 + 每帧 40 次
        # 独立插值，是入场顿挫来源）。运行期间新批卡片直接续排尾部，
        # 渐进填充多轮建卡时铺开不断拍。
        self._stagger_fade = None
        self._stagger_start = 0.0  # 时间轴起始单调时钟（绝对时间插值）
        self._staggerTimer = QTimer(self)
        self._staggerTimer.setInterval(_FADE_TICK_MS)
        self._staggerTimer.setTimerType(Qt.PreciseTimer)
        self._staggerTimer.timeout.connect(self._on_stagger_tick)
        self._fade_scheduled = 0  # 本次重建已排入淡入的累计张数（上限 40）
        self._batch_fade = None  # 滚动短淡入：(QVariantAnimation, cards)
        self._pulse_anim = None  # 同步脉冲：(QVariantAnimation, [(card, effect)])
        # 当前错峰批次的起始透明度：首次入场 0，刷新改为 _REPLAY_SWEEP_MIN_OPACITY
        self._fade_min_opacity = 0.0
        # 列数切换 FLIP 位移动画：(anim, pairs, fades)。
        # pairs = ((card, 旧 QRect, 新 QRect), ...)，fades = 无旧几何的卡片。
        # 整批只用一个 QVariantAnimation 逐帧刷几何，避免几十个动画抢事件循环。
        self._move_anim = None
        # 待播放 FLIP 的 First 快照：列数变化时立即重排几何，但把动画
        # 延后到尺寸稳定后播（_motionTimer）；每次 Resize 都重置计时器。
        self._pending_motion_geo = None
        self._motionTimer = QTimer(self)
        self._motionTimer.setSingleShot(True)
        self._motionTimer.setInterval(_MOTION_START_DELAY_MS)
        self._motionTimer.timeout.connect(self._on_motion_timeout)
        # 上一次「稳定布局」的可见卡片几何（FLIP First 的可靠来源）。
        # 视口 Resize 与 QScrollArea 自动布局的先后顺序不保证：实时快照有
        # 时已拿到新列几何，First==Last 时动画直接消失（「第二次最大化没有
        # 动画」）。缓存来自上一次收敛后的稳定态，与事件顺序无关。
        self._settled_geo = {}
        self._settled_cols = 0
        # 懒加载重建期间关闭物化入场动画（改由 replay_fade_in 整屏脉冲）
        self._suppress_materialize_fade = False

        self.setObjectName(object_name)

        # 页面骨架：上侧工具栏固定 + 下侧滚动区平级挂载（滚动区只包卡片网格）
        self.pageLayout = QVBoxLayout(self)
        self.pageLayout.setContentsMargins(30, 30, 30, 30)
        self.pageLayout.setSpacing(20)

        # 固定工具栏卡片：子类把控件放进 toolbarLayout
        self.toolbarCard = CardWidget(self)
        self.toolbarLayout = QHBoxLayout(self.toolbarCard)
        self.toolbarLayout.setContentsMargins(15, 12, 15, 12)
        self.toolbarLayout.setSpacing(10)
        self.pageLayout.addWidget(self.toolbarCard)

        # 滚动区：垂直滚动条在滚动区内部（视口自动收缩，卡片不会被遮挡），
        # 横向禁用（网格列数随宽度自适应，无需横向滚动）
        self.scrollArea = ScrollArea(self)
        self.scrollArea.enableTransparentBackground()
        self.scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scrollArea.setWidgetResizable(True)
        self.scrollArea.viewport().installEventFilter(self)
        self.pageLayout.addWidget(self.scrollArea, 1)

        # 滚动内容：网格贴顶排布，剩余高度由底部 stretch 吸收——
        # 若给网格加 stretch，Qt 会把额外高度分摊到各行、使固定高度的卡片
        # 垂直居中漂浮，出现上方大片空白
        self.scrollContent = QWidget()
        self.scrollLayout = QVBoxLayout(self.scrollContent)
        self.scrollLayout.setContentsMargins(0, 0, 0, 0)
        # 几何引擎：EvenFlowLayout（AdaptiveFlowLayout 偶数列变体）替换原
        # QGridLayout。列数恒偶、卡片宽度按行均摊铺满整行（两侧无侧隙）、
        # needAni=False（每卡一位移动画的模式已由基类单动画 FLIP 取代）。
        self.gridLayout = EvenFlowLayout(card_min_width=_CARD_MIN_W)
        self.gridLayout.setContentsMargins(0, 0, 0, 0)
        self.gridLayout.setHorizontalSpacing(_H_SPACING)
        self.gridLayout.setVerticalSpacing(_V_SPACING)
        self.scrollLayout.addLayout(self.gridLayout)
        self.scrollLayout.addStretch(1)
        self.scrollArea.setWidget(self.scrollContent)
        # setWidget() 会把内容控件的 autoFillBackground 置为 True，其 palette
        # 的 Window 色不随主题切换（深色下仍是浅灰 #efefef）；卡片是半透明
        # 白背景叠在其上 → 深色模式出现「浅底 + 白字」看不清。必须在
        # setWidget() 之后关闭，让内容区透明、透出 viewport 的深色底。
        self.scrollContent.setAutoFillBackground(False)

        # 懒加载：滚动到新区域时物化视口内占位格为真实卡片（即时页为空操作）
        self.scrollArea.verticalScrollBar().valueChanged.connect(self._on_lazy_scroll)

        # 空状态提示：叠加在滚动区中央的浮层（表情卡片 + 提示文字，
        # 对鼠标透明，不拦卡片操作）
        self.emptyHint = EmptyStatusWidget(
            self.tr("Nothing here"), self.scrollArea, image_name="task_complete.png"
        )
        self.emptyHint.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.emptyHint.hide()
        self._empty_shown = False  # 记录显隐状态，避免重复 setVisible 触发布局

    # ------------------------------------------------------------ 钩子（子类实现）
    def _make_card(self, path: str):
        "\u7531\u8def\u5f84\u6784\u5efa\u5355\u5f20\u5361\u7247\uff08\u5b50\u7c7b\u5fc5\u987b\u5b9e\u73b0\uff09\u3002"
        raise NotImplementedError

    def _sort_items(self, items: list) -> list:
        "\u91cd\u5efa\u524d\u5bf9\u6761\u76ee\u9884\u6392\u5e8f\uff08\u9ed8\u8ba4\u4fdd\u6301\u539f\u987a\u5e8f\uff09\u3002\n\n        \u6e10\u8fdb\u586b\u5145\u8def\u5f84\uff08``_replace_cards(progressive=True)``\uff09\u76f4\u63a5\u6309\u6761\u76ee\u987a\u5e8f\n        \u9010\u5f20\u5efa\u5361\u8865\u683c\uff0c\u4e8b\u540e\u4e0d\u518d\u8c03\u7528 ``_sort_cards()``\uff1b\u56e0\u6b64\u521d\u59cb\u987a\u5e8f\u5fc5\u987b\u5728\u6b64\n        \u51b3\u5b9a\u3002\u5b50\u7c7b\u6309\u4e1a\u52a1\u89c4\u5219\u8986\u5199\uff08\u5982\u4efb\u52a1\u9875\u300c\u672a\u89e3\u5bc6\u5728\u4e0a\u3001\u5df2\u89e3\u5bc6\u6c89\u5e95\u300d\uff09\u3002\n"
        return items

    def _sort_cards(self):
        "\u91cd\u6392\u524d\u6392\u5e8f\u94a9\u5b50\uff08\u9ed8\u8ba4\u4fdd\u6301\u65e2\u6709\u987a\u5e8f\uff09\u3002"

    def _visible_cards(self) -> list:
        "\u53c2\u4e0e\u6392\u5e03\u7684\u5361\u7247\uff08\u9ed8\u8ba4\u5168\u90e8\uff1b\u641c\u7d22/\u8fc7\u6ee4\u9875\u8986\u5199\uff0c\u4ec5\u5373\u65f6\u9875\uff09\u3002"
        return self._cards

    def _lazy_filter(self) -> list:
        "\u61d2\u52a0\u8f7d\u9875\u7684\u6761\u76ee\u8fc7\u6ee4\u94a9\u5b50\uff08\u9ed8\u8ba4\u5168\u90e8\u6761\u76ee\uff1b\u641c\u7d22/\u5206\u7c7b\u9875\u8986\u5199\uff09\u3002"
        return list(self._items)

    def _reuse_card(self, item):
        "\u4ece\u56de\u6536\u6c60\u53d6\u5361\u7247\u5e76\u91cd\u65b0\u7ed1\u5b9a\u6761\u76ee\uff1b\u9ed8\u8ba4\u4e0d\u590d\u7528\uff08\u8fd4\u56de None\uff09\u3002"
        return

    def _park_card(self, card):
        "\u56de\u6536\u5361\u7247\uff1a\u9ed8\u8ba4\u9500\u6bc1\uff1b\u61d2\u52a0\u8f7d\u9875\u8986\u5199\u4e3a\u653e\u5165\u6c60\u590d\u7528\u3002"
        card.hide()
        card.deleteLater()

    def visible_items(self) -> tuple:
        "\u5f53\u524d\u89c6\u53e3\u5185**\u5b9e\u9645\u53ef\u89c1**\u7684\u5c55\u793a\u6761\u76ee\uff08\u81ea\u4e0a\u800c\u4e0b\u3001\u81ea\u5de6\u800c\u53f3\uff09\u3002\n\n        \u4e0d\u542b\u4e0a\u4e0b\u9884\u8f7d\u884c\u2014\u2014\u5b50\u7c7b\u636e\u6b64\u628a\u6709\u9650\u7684\u540e\u53f0\u8d44\u6e90\uff08\u5c01\u9762 / \u5143\u6570\u636e\u63a2\u6d4b\uff09\n        \u53ea\u5206\u7ed9\u5f53\u524d\u5c4f\u5e55\uff0c\u800c\u4e0d\u662f\u6309\u6574\u4efd\u5217\u8868\u987a\u5e8f\u6392\u961f\u3002\u5c01\u88c5\u6210\u65b9\u6cd5\u662f\u4e3a\u4e86\u4e0d\u628a\n        \u5185\u90e8\u7f13\u5b58\u76f4\u63a5\u66b4\u9732\u7ed9 view \u5c42\u3002\n"
        return self._last_visible_items or ()

    def _on_visible_items(self, items):
        "\u5c4f\u5e55\u5185\u53ef\u89c1\u6761\u76ee\u53d1\u751f\u53d8\u5316\u65f6\u7684\u94a9\u5b50\uff08\u9ed8\u8ba4\u65e0\u64cd\u4f5c\uff0c\u61d2\u52a0\u8f7d\u9875\u53ef\u8986\u5199\uff09\u3002\n\n        \u4ec5\u5728\u53ef\u89c1\u5185\u5bb9\u771f\u6b63\u53d8\u5316\u65f6\u89e6\u53d1\uff08\u6eda\u52a8\u672a\u8de8\u884c\u3001\u89c6\u56fe\u77ed\u8def\u91cd\u6392\u5747\u4e3a\u96f6\u5f00\u9500\uff09\u3002\n        ``items`` \u987a\u5e8f\u5373\u7f51\u683c\u5c55\u793a\u987a\u5e8f\uff0c\u4f9b\u5b50\u7c7b\u6309\u300c\u5f53\u524d\u754c\u9762\u4f18\u5148\u300d\u8c03\u5ea6\u4efb\u52a1\u3002\n"

    def _update_count(self):
        "\u5237\u65b0\u5de5\u5177\u680f\u8ba1\u6570\u4e0e\u7a7a\u72b6\u6001\u63d0\u793a\uff08\u5b50\u7c7b\u5fc5\u987b\u5b9e\u73b0\uff09\u3002"
        raise NotImplementedError

    def _on_card_removed(self, card):
        "\u5361\u7247\u88ab\u79fb\u9664\u65f6\u7684\u8054\u52a8\u94a9\u5b50\uff08\u9ed8\u8ba4\u65e0\u64cd\u4f5c\uff09\u3002"

    # ------------------------------------------------------------ 事件
    def _on_relayout_timeout(self):
        "\u9632\u6296\u5230\u671f\uff1a\u9875\u9762\u5df2\u9690\u85cf\u5c31\u53ea\u8bb0 pending\uff0c\u7edd\u4e0d\u4e3a\u770b\u4e0d\u89c1\u7684\u9875\u9762\u505a\u5168\u91cf\u6458\u6302\u3002\n\n        \u53ef\u89c1\u6027\u5224\u65ad\u523b\u610f\u653e\u5728\u8fd9\u91cc\u800c\u975e ``_relayout()`` \u5185\u90e8\uff1a\u4e1a\u52a1\u4e3b\u52a8\u89e6\u53d1\u7684\n        \u91cd\u6392\uff08\u540e\u53f0\u91cd\u5efa\u5217\u8868\u3001\u589e\u5220\u5361\u7247\uff09\u5fc5\u987b\u540c\u6b65\u6267\u884c\u4ee5\u4fdd\u8bc1\u51e0\u4f55\u6b63\u786e\uff0c\u4e0d\u80fd\n        \u56e0\u4e3a\u9875\u9762\u5f53\u65f6\u9690\u85cf\u5c31\u88ab\u8df3\u8fc7\uff1b\u53ea\u6709\u300c\u5c3a\u5bf8\u53d8\u5316\u300d\u8fd9\u7c7b\u7eaf\u89c6\u89c9\u91cd\u6392\u624d\u8be5\u7701\u3002\n"
        if not self.isVisible():
            self._relayout_pending = True
            return
        self._relayout()

    def eventFilter(self, obj, event):
        # 滚动区视口尺寸变化（窗口缩放 / 全屏切换 / 滚动条显隐）→ 防抖重排
        if obj is self.scrollArea.viewport() and event.type() == QEvent.Resize:
            vp = self.scrollArea.viewport()
            # 页面不可见 / 顶层窗口最小化：视口尺寸没有观众，重排与动画都
            # 没有意义；更糟的是最小化会让视口坍缩成极窄列数，恢复时再跳回
            # 来，两段看不见的 FLIP 叠加成「恢复后卡片乱跳」。这里只记 pending
            # 并收敛在途动画，恢复后从稳定几何起步。
            if not self.isVisible() or self._window_iconified():
                self._relayout_pending = True
                self._cancel_relayout_motion()
                self._pending_motion_geo = None
                self._motionTimer.stop()
                self._sync_overlay_geometry()
                return super().eventFilter(obj, event)
            # 淡入与几何变换是两条视觉线索：只在列数真变（马上要整页重排）
            # 时收敛。列数不变的普通 Resize 不再打断动画——旧实现每次 Resize
            # 都无条件收敛，是最大化动画期间 FLIP 被切成几段的直接原因。
            vp_w = max(vp.width(), 0)
            new_cols = calc_cards_per_row(vp_w, _CARD_MIN_W, _H_SPACING)
            cols_changed = new_cols != self._grid_cols
            if cols_changed:
                self._cancel_relayout_motion()
                if self._stagger_fade is not None or self._batch_fade is not None:
                    self._cancel_fade_in()
            # 列数真变了必须立即同步重排：setWidgetResizable 下 QScrollArea
            # 会主动用新宽度调 heightForWidth 重算内容高度（EvenFlowLayout
            # 内部按新宽度算列数），但 self._grid_cols 原先要等防抖 80ms 才
            # 更新。这 80ms 内物化/回收/可见性判断都按旧列数算行 → 卡片错位、
            # 初始化看起来「无滚动条 / 滚不动」。几何必须立即到位；动画由
            # _queue_relayout_motion 登记，等尺寸稳定后再播一次。
            if cols_changed:
                # 先起计时器再重排：让 _relayout_lazy 从第一轮 Resize 起就
                # 知道「尺寸仍在变化」，跳过昂贵的大预算物化。连续点击
                # 最大化时若每轮首帧都建满视口（84 张 ≈ 300ms），会累积
                # 成建卡风暴——闪屏 + 卡顿的直接来源。
                self._motionTimer.start()
                self._relayoutTimer.stop()
                self._relayout()
                self._relayoutTimer.start()
            else:
                self._relayoutTimer.start()
            # 每次 Resize 都把动画起点推后：最大化/还原的系统动画期间连续
            # Resize 让计时器不断重置，最终只在尺寸落定后播一次完整 FLIP。
            if self._pending_motion_geo is not None:
                self._motionTimer.start()
            self._sync_overlay_geometry()
            # 视口尺寸落定后通知子类：首次进入时后台扫描可能在视口还是
            # 默认 100×30 时就完成，结果被暂存；这里让子类把暂存结果补上。
            self._on_viewport_resized()
        return super().eventFilter(obj, event)

    def _window_iconified(self) -> bool:
        "\u9876\u5c42\u7a97\u53e3\u662f\u5426\u5904\u4e8e\u6700\u5c0f\u5316 / \u9690\u85cf\uff08\u7eaf\u67e5\u8be2\uff0c\u4e0d\u6295\u9012\u4e8b\u4ef6\uff09\u3002"
        try:
            w = self.window()
            return bool(w.isMinimized() or w.isHidden())
        except RuntimeError:
            return False

    def _on_motion_timeout(self):
        "\u89c6\u53e3\u5c3a\u5bf8\u7a33\u5b9a\u540e\u8865\u9f50\u89c6\u53e3\u5e76\u64ad\u653e\u5217\u6570\u5207\u6362 FLIP\uff08\u4e24\u9875\u5171\u7528\u5165\u53e3\uff09\u3002"
        geo = self._pending_motion_geo
        self._pending_motion_geo = None
        if not geo or not self.isVisible() or self._window_iconified():
            # 页面在动画等待期被隐藏 / 最小化：First 作废，几何已在重排时
            # 立即收敛。懒加载页仍需补一次物化——否则恢复后视口停在旧的
            # 占位格范围，用户要滚一下滚轮才看到卡片。
            self._settle_lazy_visible()
            return
        # 尺寸变化期间刻意跳过了大预算物化（见 _relayout_lazy），现在尺寸
        # 已稳定：先一次填满视口，再让 FLIP 有真实卡片可插值。顺序不能
        # 反过来——先播动画会让 newcomers 全部走极淡补位，看不到位移。
        self._settle_lazy_visible()
        self._play_relayout_motion(geo)

    def _settle_lazy_visible(self):
        "FLIP \u6536\u655b\u540e\u8865\u9f50\u61d2\u52a0\u8f7d\u9875\u7684\u89c6\u53e3\u7269\u5316\uff08\u5373\u65f6\u9875\u4e3a\u7a7a\u64cd\u4f5c\uff09\u3002\n\n        \u5217\u6570\u5207\u6362\u65f6 scrollContent \u9ad8\u5ea6\u4ece\u300c\u5168\u5c4f\u5c11\u6570\u884c\u300d\u53d8\u4e3a\u300c\u6b63\u5e38\u591a\u6570\u884c\u300d\uff0c\n        QScrollArea \u7684\u6eda\u52a8\u6761 range / value \u5728\u4e8b\u4ef6\u5faa\u73af\u91cc\u5f02\u6b65\u6536\u655b\uff1b\u91cd\u6392\u5f53\u5e27\n        \u7684 ``_materialize_visible()`` \u4f9d\u636e\u7684\u662f\u6536\u655b\u524d\u7684\u6eda\u52a8\u72b6\u6001\uff0c\u89c6\u53e3\u4e0b\u534a\u90e8\n        \u4f1a\u7559\u4e0b\u672a\u7269\u5316\u7684\u5360\u4f4d\u683c\u2014\u2014\u7528\u6237\u5373\u89c1\u300c\u8fd8\u539f\u540e\u5361\u7247\u5361\u5728\u4e0a\u65b9\u4e00\u5927\u7247\u7a7a\u767d\uff0c\n        \u6eda\u52a8\u4e00\u4e0b\u6eda\u8f6e\u624d\u6062\u590d\u300d\uff08\u6eda\u52a8\u89e6\u53d1 ``_on_lazy_scroll`` \u91cd\u65b0\u7269\u5316\uff09\u3002\n        \u52a8\u753b\u6536\u655b / \u88ab\u8df3\u8fc7\u540e\u4e3b\u52a8\u505a\u4e00\u6b21\u7b49\u4ef7\u8865\u9f50\uff0c\u6d88\u9664\u8fd9\u4e2a\u65f6\u5e8f\u7a97\u53e3\u3002\n\n        \u4f20\u5165``budget=len(self._view)`` \u8868\u793a\u4e0d\u6309\u6eda\u52a8\u7684\u81ea\u9002\u5e94\u5206\u5e27\u9884\u7b97\u622a\u65ad\uff1a\n        \u7a97\u53e3\u5207\u6362\u662f\u4e00\u6b21\u6027\u9759\u6001\u91cd\u6392\uff0c\u89c6\u53e3\u5185\u53ef\u80fd\u6709\u51e0\u5341\u4e0a\u767e\u4e2a\u5360\u4f4d\u683c\uff1b\u6cbf\u7528\u6eda\u52a8\n        \u9884\u7b97\u4f1a\u8ba9\u8865\u9f50\u5206\u591a\u5e27\u62d6\u5230\u6570\u767e\u6beb\u79d2\uff0c\u671f\u95f4\u5927\u7247\u7a7a\u767d\u2014\u2014\u6b63\u662f\u300c\u5207\u6362\u7a97\u53e3\n        \u5361\u4f4f\u300d\u7684\u6210\u56e0\u3002\n        \u672c\u65b9\u6cd5\u53ea\u5728\u5c3a\u5bf8\u843d\u5b9a\u540e\u8c03\u7528\uff0c\u8fde\u7eed Resize \u671f\u95f4\u7531 ``_relayout_lazy``\n        \u523b\u610f\u8df3\u8fc7\u7269\u5316\uff0c\u907f\u514d\u53cd\u590d\u5efa\u5361\u5f62\u6210\u95ea\u5c4f\u4e0e\u5361\u987f\u3002\n"
        if not self.lazy_fill or not self._view:
            return
        # 补物化不引入第二套入场动画：几何对齐交给 activate，呈现仍由
        # 重排路径的 newcomers 淡入（或 FLIP）统一负责。
        prev = self._suppress_materialize_fade
        self._suppress_materialize_fade = True
        try:
            self._materialize_visible(stagger=False, budget=len(self._view))
        finally:
            self._suppress_materialize_fade = prev

    def _queue_relayout_motion(self, old_geo: dict):
        "\u767b\u8bb0 FLIP \u7684 First \u5feb\u7167\uff0c\u7b49\u7a97\u53e3\u5c3a\u5bf8\u7a33\u5b9a\u540e\u7edf\u4e00\u64ad\u653e\u4e00\u6b21\u3002\n\n        \u5373\u65f6\u9875\u4e0e\u61d2\u52a0\u8f7d\u9875\u7684\u91cd\u6392\u90fd\u8d70\u8fd9\u91cc\uff0c\u4fdd\u8bc1\u4e24\u9875\u52a8\u753b\u65f6\u673a\u3001\u53c2\u6570\u3001\u6536\u655b\u884c\u4e3a\n        \u5b8c\u5168\u4e00\u81f4\uff1b\u51e0\u4f55\u672c\u8eab\u5df2\u5728 ``_relayout`` \u91cc\u7acb\u5373\u6536\u655b\uff0c\u5ef6\u8fdf\u53ea\u5f71\u54cd\u89c2\u611f\u3002\n"
        if not old_geo:
            self._pending_motion_geo = None
            self._motionTimer.stop()
            return
        self._pending_motion_geo = old_geo
        self._motionTimer.start()

    def _on_viewport_resized(self):
        "\u89c6\u53e3\u5c3a\u5bf8\u53d8\u5316\u540e\u7684\u5b50\u7c7b\u94a9\u5b50\uff08\u57fa\u7c7b\u7a7a\u64cd\u4f5c\uff09\u3002"

    def showEvent(self, e):
        super().showEvent(e)
        if self._relayout_pending:
            self._relayout_pending = False
            # 延后到防抖窗口：与子类 showEvent 的首次扫描（singleShot(0)）
            # 错开，避免同一帧里「扫描重建」与「尺寸重排」互相叠加。
            self._relayoutTimer.start()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._sync_overlay_geometry()

    # ------------------------------------------------------------ 网格排布
    def _grid_add_widget(self, card, pos: int):
        "\u5361\u7247\u5165\u683c\uff08\u6241\u5e73\u7d22\u5f15\uff09+ \u7acb\u5373\u663e\u793a\u3002\n\n        \u5fc5\u987b\u663e\u5f0f show\uff1a``_make_card`` \u5efa\u5361\u7684 parent \u662f\u9875\u9762\u672c\u8eab\uff0caddWidget\n        \u65f6 Qt \u4f1a\u628a\u5361\u7247\u8fc1\u79fb\u5230\u5e03\u5c40\u5bb9\u5668\uff08scrollContent\uff09\uff0c**setParent \u8fc1\u79fb\n        \u5373 hide**\u3002hidden \u7684 widget \u5728\u5e03\u5c40 sizeHint() \u4e2d\u8d21\u732e\u4e3a 0\uff0cQScrollArea\n        \u636e\u6b64\u628a\u5185\u5bb9\u9ad8\u5ea6\u538b\u5c0f \u2192 \u7f51\u683c\u5404\u884c\u88ab\u5f3a\u5236\u538b\u7f29\u3001\u5361\u7247\u6324\u5230\u9519\u8bef\u4f4d\u7f6e\uff1b\u5361\u7247\n        \u7a0d\u540e\u88ab\u663e\u793a\u540e\u9ad8\u5ea6\u6062\u590d\u3001\u5361\u7247\u53c8\u5f39\u56de\u539f\u4f4d\u2014\u2014\u4e24\u5e27\u4e4b\u95f4\u7684\u5927\u5e45\u4f4d\u79fb\u5c31\u662f\n        \u300c\u70b9\u5237\u65b0\u540e\u5361\u7247\u4e0a\u4e0b\u6643\u52a8\u300d\u3002\u6de1\u5165\u6a21\u5f0f\u4e0b show \u7531 opacity=0 \u6548\u679c\u906e\u853d\uff0c\n        \u4e0d\u4f1a\u95ea\u73b0\u3002\n\n        \u6ce8\u610f\uff1a``_relayout``\uff08\u5373\u65f6\u9875\uff09**\u4e0d\u8d70\u8fd9\u91cc**\u2014\u2014\u5b83\u6458\u5e03\u5c40\u9879\u65f6\u4e0d\u8131\u79bb\n        parent\uff0c\u5361\u7247\u59cb\u7ec8 visible\uff0c\u56de\u586b addWidget \u4e0d\u8fc1\u79fb\u4e5f\u5c31\u4e0d\u9700 show\uff1b\n        \u672c\u5165\u53e3\u4ec5\u4f9b ``_add_cards`` / ``_materialize_visible`` \u7b49\u65b0\u5efa\u5361\u7247\u8def\u5f84\u3002\n"
        self.gridLayout.insertWidget(pos, card)
        card.show()

    def _visible_grid_cards(self) -> list:
        "\u89c6\u53e3\u5f53\u524d\u8986\u76d6\u884c\u5185\u7684\u5df2\u7269\u5316\u5361\u7247\uff08\u5168\u5c4f\u91cd\u6392\u540e\u67d4\u548c\u8fc7\u6e21\u7684\u4f5c\u7528\u57df\uff09\u3002\n\n        \u53ea\u53d6\u89c6\u53e3\u4e0a\u4e0b\u5404\u4e00\u884c\u2014\u2014\u5168\u5c4f\u5207\u6362\u65f6\u771f\u6b63\u88ab\u770b\u5230\u7684\u5c31\u662f\u8fd9\u4e9b\u5361\u7247\uff0c\n        \u5bf9\u5b83\u4eec\u6302 opacity \u6548\u679c\u5f00\u9500\u53ef\u63a7\uff08\u51e0\u5341\u5f20\uff09\uff0c\u89c6\u53e3\u5916\u5361\u7247\u4fdd\u6301\u539f\u751f\u7ed8\u5236\u3002\n        \u4e0e\u61d2\u52a0\u8f7d\u7684\u9884\u8f7d\u884c\u6570\uff08\u4e0a\u4e0b\u5404 2 \u884c\uff09\u523b\u610f\u4e0d\u540c\uff1a\u8fc7\u6e21\u53ea\u9700\u8986\u76d6\u53ef\u89c1\u533a\u3002\n"
        cols = self._grid_cols
        if not cols:
            return []
        stride = _ROW_H + _V_SPACING
        y0 = self.scrollArea.verticalScrollBar().value()
        y1 = y0 + self.scrollArea.viewport().height()
        first = max(int(y0 // stride) - 2, 0)
        last = int(y1 // stride) + 2
        out = []
        # 只遍历视口覆盖的扁平索引区间：千级列表的整表扫描 O(n) 降为
        # O(可见行数 × 列数)，快照与插值的作用域都不随卡片总量增长。
        count = self.gridLayout.count()
        stop = min((last + 1) * cols, count)
        for i in range(first * cols, stop):
            item = self.gridLayout.itemAt(i)
            w = item.widget() if item is not None else None
            if w is not None and w.isVisible():
                out.append(w)
        return out

    def _snapshot_visible_geometry(self) -> dict:
        "\u5217\u6570\u53d8\u5316\u524d\u5feb\u7167\u89c6\u53e3\u9644\u8fd1\u5361\u7247\u51e0\u4f55\uff08FLIP \u7684 First\uff09\u3002\n\n        \u53ea\u53d6\u5f53\u524d\u89c6\u53e3\u4e0a\u4e0b\u5404\u4e00\u884c\uff1a\u5168\u5c4f\u5207\u6362\u65f6\u7528\u6237\u771f\u6b63\u770b\u5230\u7684\u5c31\u662f\u8fd9\u4e9b\u5361\u7247\uff0c\n        \u4e14\u5176 QRect \u4e0e\u91cd\u6392\u540e\u540c\u5c5e ``scrollContent`` \u5750\u6807\u7cfb\uff0c\u53ef\u76f4\u63a5\u63d2\u503c\u3002\n        \u9996\u6b21\u6392\u5e03\uff08``_grid_cols == 0``\uff09\u8fd4\u56de\u7a7a\u5b57\u5178\uff0c\u4e0d\u89e6\u53d1\u52a8\u753b\u3002\n\n        \u6293\u53d6\u524d\u5148\u6536\u655b\u5728\u9014\u52a8\u753b\uff1a\u4e1a\u52a1\u4e3b\u52a8\u91cd\u6392\uff08\u8f6c\u6362\u7ed3\u675f\u3001\u589e\u5220\u5361\u7247\uff09\u53ef\u80fd\u649e\u5728\n        \u4e0a\u4e00\u8f6e\u4f4d\u79fb\u64ad\u653e\u4e2d\u9014\uff0c\u82e5\u76f4\u63a5\u5feb\u7167\u4f1a\u62ff\u5230\u63d2\u503c\u534a\u8def\u7684\u51e0\u4f55\uff0c\u65b0\u4e00\u8f6e\u52a8\u753b\n        \u5c31\u4f1a\u4ece\u300c\u534a\u8def\u300d\u5012\u9000\u7740\u8d77\u6b65\u3002\u6536\u655b\u540e First \u59cb\u7ec8\u662f\u7a33\u5b9a\u51e0\u4f55\u3002\n\n        \u4f18\u5148\u53d6\u4e0a\u4e00\u6b21\u7a33\u5b9a\u5e03\u5c40\u7684\u7f13\u5b58\u51e0\u4f55\uff1aResize \u4e8b\u4ef6\u4e0e QScrollArea \u81ea\u52a8\u5e03\u5c40\n        \u7684\u5148\u540e\u987a\u5e8f\u4e0d\u4fdd\u8bc1\uff0c\u5b9e\u65f6\u5feb\u7167\u6709\u65f6\u5df2\u7ecf\u662f\u65b0\u5217\u51e0\u4f55\uff0cFirst==Last \u65f6 FLIP\n        \u76f4\u63a5\u9000\u5316\u6210\u786c\u5207\uff08\u8868\u73b0\u4e3a\u300c\u7b2c\u4e00\u6b21\u6709\u52a8\u753b\uff0c\u7b2c\u4e8c\u6b21\u6ca1\u6709\u300d\uff09\u3002\u7f13\u5b58\u7684\u51e0\u4f55\n        \u7531\u6bcf\u6b21\u5e03\u5c40\u6536\u655b\u540e\u5199\u5165\uff0c\u4e0e\u4e8b\u4ef6\u987a\u5e8f\u65e0\u5173\u3002\n"
        if not self.relayout_motion or not self._grid_cols:
            return {}
        self._cancel_relayout_motion()
        live = self._visible_grid_cards()
        if self._settled_geo and self._settled_cols == self._grid_cols:
            live_set = set(live)
            cached = {}
            for card, rect in self._settled_geo.items():
                if card in live_set:
                    try:
                        cached[card] = QRect(rect)
                    except RuntimeError:
                        continue
            if cached:
                return cached
        return {card: QRect(card.geometry()) for card in live}

    def _remember_geometry(self, cols: int):
        "\u8bb0\u5f55\u672c\u6b21\u5e03\u5c40\u6536\u655b\u540e\u7684\u53ef\u89c1\u5361\u7247\u51e0\u4f55\uff08\u4f9b\u4e0b\u4e00\u6b21 FLIP \u4f5c First\uff09\u3002"
        try:
            self._settled_geo = {
                card: QRect(card.geometry()) for card in self._visible_grid_cards()
            }
            self._settled_cols = cols
        except RuntimeError:
            self._settled_geo = {}
            self._settled_cols = 0

    def _play_relayout_motion(self, old_geo: dict):
        "\u5217\u6570\u53d8\u5316\u540e\u7684 FLIP \u52a8\u753b\uff1aInvert \u56de\u65e7\u51e0\u4f55 \u2192 Play \u63d2\u503c\u5230\u65b0\u51e0\u4f55\u3002\n\n        ``old_geo`` \u6765\u81ea ``_snapshot_visible_geometry()``\uff1b\u4e3a\u7a7a\u65f6\uff08\u9996\u6b21\u6392\u5e03 /\n        \u52a8\u753b\u5173\u95ed\uff09\u9000\u5316\u4e3a\u539f\u6765\u7684\u786c\u5207\uff0c\u4e0d\u989d\u5916\u6302\u4efb\u4f55\u6548\u679c\u3002\n\n        \u6574\u6279\u53ea\u7528\u4e00\u4e2a ``QVariantAnimation``\uff1a\u89c6\u53e3\u51e0\u5341\u5f20\u5361\u7247\u82e5\u5404\u6302\u4e00\u4e2a\n        QPropertyAnimation\uff0c\u4f1a\u5728\u5207\u6362\u77ac\u95f4\u5e76\u53d1\u51e0\u5341\u4e2a\u52a8\u753b\u62a2\u4e8b\u4ef6\u5faa\u73af\u2014\u2014\u6b63\u662f\n        \u5168\u5c4f\u987f\u632b\u7684\u6210\u56e0\u3002\u5355\u52a8\u753b\u9010\u5e27\u6279\u91cf\u5237 ``setGeometry``\uff0c\u5e27\u5f00\u9500\u53ea\u4e0e\u53ef\u89c1\n        \u5361\u7247\u6570\u7ebf\u6027\u76f8\u5173\uff0c\u4e0e\u5217\u8868\u603b\u91cf\u65e0\u5173\u3002\n"
        # 先统一收敛：在途错峰淡入 / 批量淡入 / 上一轮位移都要清干净，
        # 否则两套效果叠加会留下半透明残留或停在半路的几何。
        self._cancel_fade_in()
        if not self.relayout_motion or not old_geo:
            return
        targets = self._visible_grid_cards()
        if not targets:
            return
        # 列数减少（最大化 → 正常）时，同一张卡片在旧 6 列布局里的 x 可能
        # 远超新视口宽度。若照常 Invert，它会先被放到视口外，动画前段整屏
        # 只剩占位格——用户即见「一小段黑屏空档」。这类卡片改走短淡入
        # （从 _RELAYOUT_FADE_MIN 起步，始终可见），位移仍由旧位置仍在
        # 视口内的卡片承担，动画感不丢。
        vp_w = max(self.scrollArea.viewport().width(), 0)
        y0 = self.scrollArea.verticalScrollBar().value()
        y1 = y0 + self.scrollArea.viewport().height()
        pairs, newcomers = [], []
        for card in targets:
            end = QRect(card.geometry())
            start = old_geo.get(card)
            if (
                start is None
                or start.right() <= 0
                or start.left() >= vp_w
                or start.bottom() <= y0
                or start.top() >= y1
            ):
                newcomers.append(card)  # 列数变化后新进入视口 / 旧位置在视口外
            elif start != end:
                pairs.append((card, start, end))
        if not pairs and not newcomers:
            return
        # 淡入只给「无旧几何」的卡片；有位移的卡片保持完全不透明，让移动
        # 本身成为唯一视觉线索（叠加透明度会让画面发虚）。
        fades = []
        if self.fade_in and newcomers:
            for card in newcomers:
                try:
                    effect = QGraphicsOpacityEffect(card)
                    effect.setOpacity(_RELAYOUT_FADE_MIN)
                    card.setGraphicsEffect(effect)
                    card._fade_effect = effect
                    card._fade_cancelled = False
                    fades.append(card)
                except RuntimeError:
                    continue  # 卡片已被 Qt 销毁
        if not pairs and not fades:
            return
        # Invert：在同一帧把参与位移的卡片放回旧几何，避免先闪一帧新布局。
        # 同时冻结 EvenFlowLayout 的几何写入——播放期间若被任何 LayoutRequest
        # 激活，布局会把卡片瞬间拉回终点（"闪回"根因）；冻结后布局仍返回缓存
        # 高度，滚动条不会跳。解锁统一由 finish / cancel 负责。
        self.gridLayout.set_geometry_locked(True)
        self.scrollArea.setUpdatesEnabled(False)
        try:
            for card, start, _ in pairs:
                try:
                    card.setGeometry(start)
                except RuntimeError:
                    pass
        finally:
            self.scrollArea.setUpdatesEnabled(True)
        pairs_ref, fades_ref = tuple(pairs), tuple(fades)
        anim = QVariantAnimation(self)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setDuration(_RELAYOUT_MOVE_MS)
        anim.setEasingCurve(_RELAYOUT_MOVE_EASING)
        anim.valueChanged.connect(
            lambda v, ps=pairs_ref, fs=fades_ref: self._apply_relayout_frame(ps, fs, float(v))
        )
        anim.finished.connect(lambda: self._finish_relayout_motion(anim))
        self._move_anim = (anim, pairs_ref, fades_ref)
        anim.start()

    def _apply_relayout_frame(self, pairs, fades, t: float):
        "\u5355\u5e27\uff1a\u6279\u91cf\u63d2\u503c x/y/w/h\uff08\u5217\u6570\u53d8\u5316\u4f1a\u540c\u65f6\u6539\u53d8\u4f4d\u7f6e\u4e0e\u5217\u5bbd\uff09\uff0c\n        \u5e76\u540c\u6b65\u8865\u9f50\u65e0\u65e7\u51e0\u4f55\u5361\u7247\u7684\u6de1\u5165\u3002"
        for card, start, end in pairs:
            try:
                card.setGeometry(
                    QRect(
                        round(start.x() + (end.x() - start.x()) * t),
                        round(start.y() + (end.y() - start.y()) * t),
                        round(start.width() + (end.width() - start.width()) * t),
                        round(start.height() + (end.height() - start.height()) * t),
                    )
                )
            except RuntimeError:
                continue  # 卡片已被回收 / 销毁
        if fades:
            opacity = _RELAYOUT_FADE_MIN + (1.0 - _RELAYOUT_FADE_MIN) * t
            for card in fades:
                effect = getattr(card, "_fade_effect", None)
                if effect is not None:
                    try:
                        effect.setOpacity(opacity)
                    except RuntimeError:
                        pass

    def _settle_relayout_motion(self, pairs, fades):
        "\u6536\u655b\u5230\u6700\u7ec8\u72b6\u6001\uff08\u52a8\u753b\u8dd1\u5b8c / \u88ab\u4e2d\u6b62\u65f6\u5171\u7528\uff09\uff1a\u7cbe\u786e\u843d\u5230\u76ee\u6807\u51e0\u4f55\n        \uff08\u6d88\u9664\u63d2\u503c\u53d6\u6574\u8bef\u5dee\uff09\uff0c\u5e76\u5378\u8f7d newcomer \u7684\u900f\u660e\u5ea6\u6548\u679c\u3002"
        for card, _, end in pairs:
            try:
                card.setGeometry(end)
            except RuntimeError:
                pass
        for card in fades:
            self._restore_fade(card)

    def _finish_relayout_motion(self, anim):
        "\u52a8\u753b\u8dd1\u5b8c\uff1a\u4ea4\u8fd8\u5e03\u5c40\u6240\u6709\u6743\uff0c\u5361\u7247\u51e0\u4f55\u4e0e\u7f51\u683c\u5e03\u5c40\u5b8c\u5168\u4e00\u81f4\u3002"
        if self._move_anim is None or self._move_anim[0] is not anim:
            return
        _, pairs, fades = self._move_anim
        self._move_anim = None
        self._settle_relayout_motion(pairs, fades)
        # 交还几何所有权：解锁并按最新视口收敛一次（动画期间窗口可能又
        # 缩放了几十像素），保证落位精确且后续 LayoutRequest 不再被冻结。
        self.gridLayout.set_geometry_locked(False)
        self.gridLayout.activate()
        self._remember_geometry(self._grid_cols)
        # 滚动条 range 在事件循环中异步收敛，补一次物化消除「还原后卡片
        # 卡在上方、滚动一下才恢复」的时序窗口（即时页为空操作）。
        self._settle_lazy_visible()
        anim.deleteLater()

    def _cancel_relayout_motion(self):
        "\u4e2d\u6b62\u5728\u9014\u4f4d\u79fb\uff1a\u8fde\u7eed\u5168\u5c4f\u5207\u6362 / \u6eda\u52a8 / \u91cd\u5efa\u65f6\u7acb\u5373\u6536\u655b\uff0c\u7edd\u4e0d\u8ba9\n        \u5361\u7247\u505c\u5728\u534a\u8def\u6216\u5e26\u7740\u534a\u900f\u660e\u6548\u679c\u8fdb\u5165\u4e0b\u4e00\u8f6e\u5e03\u5c40\u3002"
        if self._move_anim is None:
            return
        anim, pairs, fades = self._move_anim
        self._move_anim = None  # 先置空，防 stop() 触发 finished 重入
        anim.stop()
        self._settle_relayout_motion(pairs, fades)
        # 解锁即可：取消路径后面紧跟重排，重排自己会 activate() 收敛几何。
        self.gridLayout.set_geometry_locked(False)
        anim.deleteLater()

    def _pin_content_height(self, rows: int):
        "\u628a\u6eda\u52a8\u5185\u5bb9\u9ad8\u5ea6\u4e3b\u52a8\u62c9\u5230\u7f51\u683c\u9700\u6c42\uff08rows \u884c \u00d7 \u56fa\u5b9a\u884c\u9ad8\uff09\uff0c\u53ea\u589e\u4e0d\u51cf\u3002\n\n        \u6e10\u8fdb\u586b\u5145/\u91cd\u5efa\u671f\u95f4\uff0cQScrollArea \u5bf9 scrollContent \u7684 resize \u662f\u5f02\u6b65\n        \u7684\uff08LayoutRequest \u9010\u5e27\u8ffd\u8d76\uff09\uff0c\u4f1a\u51fa\u73b0\u300c\u7f51\u683c\u9700\u6c42\u5df2\u6da8\u3001\u5185\u5bb9\u9ad8\u5ea6\u672a\u6da8\u300d\n        \u7684\u7a97\u53e3\u2014\u2014\u5e03\u5c40\u5728\u8fd9\u4e2a\u4e0d\u591f\u7684\u9ad8\u5ea6\u5185\u6fc0\u6d3b\uff0c\u4f1a\u628a\u5404\u884c\u5f3a\u5236\n        \u538b\u7f29\uff08\u5b9e\u6d4b\u884c\u9ad8 64 \u88ab\u538b\u5230 50~59\uff09\uff0c\u5361\u7247\u8d85\u51fa\u683c\u5b50\u76f8\u4e92\u53e0\u538b\uff0c\u89c6\u89c9\u5373\n        \u300c\u5361\u7247\u6324\u538b\u6643\u52a8\u300d\u3002\u8fd9\u91cc\u4e3b\u52a8\u628a\u5185\u5bb9\u62c9\u9ad8\u5230\u9700\u6c42\uff0c\u5e03\u5c40\u6fc0\u6d3b\u65f6\u9ad8\u5ea6\u6c38\u8fdc\n        \u8db3\u591f\uff0c\u538b\u7f29\u5e27\u4e0d\u518d\u51fa\u73b0\u3002\n\n        \u53ea\u589e\u4e0d\u51cf\uff08``sc.resize`` \u4e5f\u9075\u5b88\u6700\u5c0f\u503c\uff0c\u4e0d\u538b\u7f29\u5f53\u524d\u5df2\u66f4\u9ad8\u7684\u5185\u5bb9\uff09\uff1a\n        \u4e0d\u7528 ``setMinimumHeight`` \u5e38\u9a7b\u7ea6\u675f\u2014\u2014\u5b9e\u6d4b\u5b83\u4f1a\u5728 QScrollArea \u7684\n        \u67d0\u4e9b resize \u65f6\u5e8f\u4e0b\u9759\u9ed8\u628a\u6eda\u52a8\u4f4d\u7f6e\u6e05\u96f6\uff08range \u7f29\u5c0f\u65f6 value \u4e0d\u7ecf\n        clamp \u76f4\u63a5\u5f52 0\uff0c\u7834\u574f\u300c\u7b5b\u9009/\u5237\u65b0\u4fdd\u6301\u6eda\u52a8\u4f4d\u7f6e\u300d\u7684\u65e2\u5b9a\u884c\u4e3a\uff09\u3002\n        \u5185\u5bb9\u53d8\u5c11\u7684\u6536\u7f29\u4ea4\u7ed9 QScrollArea \u6309\u81ea\u8eab\u65f6\u5e8f\u5f02\u6b65\u5b8c\u6210\uff0c\u5c4a\u65f6 range\n        \u6b63\u5e38\u7f29\u5c0f\u3001value \u6b63\u5e38 clamp\u3002\u884c\u9ad8\u6309 _ROW_H \u5e38\u91cf\u8ba1\u7b97\uff08\u4e0e\n        TaskCard setFixedHeight(64) \u4e00\u81f4\uff0c\u4e24\u9875\u5171\u7528\uff09\u3002\n"
        h = rows * (_ROW_H + _V_SPACING) - _V_SPACING if rows > 0 else 0
        if self.scrollContent.height() < h:
            self.scrollContent.resize(self.scrollContent.width(), h)
        vp = self.scrollArea.viewport()
        sb = self.scrollArea.verticalScrollBar()
        if _PERF_LOG:
            logger.debug(
                f"[pin] rows={rows} need_h={h} content={self.scrollContent.height()} "
                f"vp={vp.width()}x{vp.height()} sb=({sb.minimum()},{sb.maximum()}) "
                f"cols={self._grid_cols}"
            )

    def _relayout(self):
        "\u6309\u89c6\u53e3\u5bbd\u5ea6\u8ba1\u7b97\u5217\u6570\u5e76\u91cd\u6392\uff08\u5373\u65f6\u9875 / \u4efb\u52a1\u7ba1\u7406\uff09\u3002\n\n        \u4e24\u6761\u6027\u80fd\u7ea6\u675f\uff0c\u5747\u7531 400 \u5361 2\u21924 \u5217\u57fa\u51c6\u5b9e\u6d4b\u5f97\u51fa\uff08\u4f18\u5316\u524d 644~1019ms\uff09\uff1a\n\n        1. **\u5361\u7247\u4e0d\u8131\u79bb parent**\uff1a\u65e7\u7b97\u6cd5 ``takeAt + setParent(None) +\n           addWidget + show`` \u7684\u5f80\u8fd4\u4f1a\u89e6\u53d1 QFluentWidgets \u6837\u5f0f\u4e8b\u4ef6\u8fc7\u6ee4\u5668\n           \u4e0a\u4e07\u6b21\uff08\u5355\u6b21\u91cd\u6392 10824 \u6b21\uff09\uff0c\u4e14\u6bcf\u6b21 parent \u8fc1\u79fb\u90fd\u4f1a hide/show\u3002\n           \u6539\u4e3a\u53ea\u4ece\u5e03\u5c40\u6458\u9664 item\uff0c\u5361\u7247\u4ecd\u662f scrollContent \u5b50\u63a7\u4ef6\u3001\u4fdd\u6301\n           visible\uff0c\u56de\u586b\u65f6 addWidget \u4e0d\u518d\u8fc1\u79fb parent\uff0c\u4e5f\u5c31\u65e0\u9700 show\u3002\n           \u4e0e ``_relayout_lazy`` \u5df2\u9a8c\u8bc1\u7684\u300c116ms \u2192 21ms\uff085.6\u00d7\uff09\u300d\u540c\u6e90\u3002\n        2. **\u5217\u6570\u4e0e\u5361\u7247\u5e8f\u5217\u90fd\u6ca1\u53d8\u5c31\u5b8c\u5168\u77ed\u8def**\uff1a\u5bfc\u822a\u5207\u9875\u3001\u6eda\u52a8\u6761\u663e\u9690\u90fd\u4f1a\n           \u53d1 viewport Resize\uff0c\u65e7\u7b97\u6cd5\u65e0\u6761\u4ef6\u5168\u91cf\u6458\u6302\u4e00\u6b21\uff1b\u73b0\u5728\u53ea\u5237\u65b0\u8ba1\u6570\u3002\n"
        if self.lazy_fill:
            self._relayout_lazy()
            return
        self._sort_cards()
        visible = self._visible_cards()
        # 可用宽 = 滚动区视口宽（视口已排除垂直滚动条宽度；页面左右边距在滚动区之外，
        # 网格内容与工具栏卡片左右对齐）
        available = max(self.scrollArea.viewport().width(), 0)
        # 列数与 EvenFlowLayout._doLayout 共用 calc_cards_per_row，保证基类
        # 以为的列数 == 布局实际摆出的列数（物化/回收行计算、FLIP 都依赖）
        cols = calc_cards_per_row(available, _CARD_MIN_W, _H_SPACING)
        cols_changed = cols != self._grid_cols
        seq = tuple(id(c) for c in visible)
        if not cols_changed and seq == self._last_layout_seq:
            self._update_count()
            return
        # FLIP First：摘布局之前先记下视口卡片的旧几何。首次排布
        # （_grid_cols == 0）与渐进填充期间不快照——没有「上一帧」可移动。
        old_geo = (
            self._snapshot_visible_geometry()
            if cols_changed and self._grid_cols and not self._filling
            else {}
        )

        self.scrollArea.setUpdatesEnabled(False)
        try:
            # 只摘布局项，不 setParent(None)：卡片保持 parent/visible，避免
            # hide→show 往返与样式事件过滤器风暴。takeAt 已在 EvenFlowLayout
            # 覆写为返回 QLayoutItem 且对占位格安全。
            while self.gridLayout.count():
                self.gridLayout.takeAt(0)
            for i, card in enumerate(visible):
                self.gridLayout.insertWidget(i, card)
                if not card.isVisible():
                    # 仅首次建卡（_make_card 的 parent 是页面本身，insertWidget
                    # 会迁移到 scrollContent 并 hide）才需要恢复显示。
                    card.show()
            # EvenFlowLayout 按行均摊 cardWidth 铺满整行，无需 setColumnStretch
            self._grid_cols = cols
            self.gridLayout.activate()
            self._pin_content_height((len(visible) + cols - 1) // cols)
        finally:
            self.scrollArea.setUpdatesEnabled(True)
        self._last_layout_seq = seq
        self._update_count()
        # 缓存本次收敛后的几何，作为下一次列数变化时 FLIP 的可靠 First。
        self._remember_geometry(cols)
        # 全屏/缩放导致列数变化：几何已收敛到 Last，登记 FLIP 的 First
        # 快照；动画等视口尺寸稳定后由两页共用的调度入口播一次，不在
        # 窗口缩放动画中途被切成几段。
        if cols_changed and not self._filling and old_geo:
            self._queue_relayout_motion(old_geo)

    def _relayout_lazy(self):
        "\u61d2\u52a0\u8f7d\u91cd\u6392\uff1a\u5168\u90e8\u6761\u76ee\u94fa\u5360\u4f4d\u683c\uff08\u6eda\u52a8\u6761\u9ad8\u5ea6\u6b63\u786e\uff09\uff0c\u5df2\u5efa\u5361\u7247\u539f\u4f4d\u56de\u586b\u3002\n\n        - \u89c6\u56fe\u4e0e\u5217\u6570\u5747\u672a\u53d8 \u2192 \u8df3\u8fc7\u5168\u90e8\u6458\u6302\uff08\u96f6\u5f00\u9500\uff09\uff0c\u4ec5\u6309\u9700\u7269\u5316\uff1b\n        - \u5426\u5219\u5361\u7247\u4fdd\u7559 parent/visible \u56de\u586b\uff0c\u5360\u4f4d\u683c\u4ece\u6c60\u590d\u7528\uff1b\n        - \u88ab\u7b5b\u6389\u7684\u5361\u7247\u9690\u85cf\u4fdd\u7559\uff0c\u56de\u5230\u89c6\u56fe\u65f6\u76f4\u63a5\u590d\u7528\uff0c\u4e0d\u91cd\u5efa\u3002\n"
        view = self._lazy_filter()
        available = max(self.scrollArea.viewport().width(), 0)
        cols = calc_cards_per_row(available, _CARD_MIN_W, _H_SPACING)
        old_cols = self._grid_cols
        cols_changed = cols != old_cols
        same = cols == old_cols and view == self._last_view
        # FLIP First：_clear_grid() 会摘掉全部布局项，必须在此之前快照。
        # 快照的行范围依赖 _grid_cols，必须在列数改写前抓取——旧实现先写
        # _grid_cols 再快照，拿到的索引区间按新列数计算、几何却是旧列数，
        # 与即时页行为分叉（「两页动画不一致」根因之一）。
        # 懒加载页只对「重排前后都仍是同一张卡片对象」的项做位移——
        # 物化/回收换掉的卡片自动落入 newcomers 走淡入，不会张冠李戴。
        old_geo = (
            self._snapshot_visible_geometry()
            if cols_changed and old_cols and not self._filling
            else {}
        )
        # 列数变化时按「视口中心对应的条目」锚定滚动位置。旧实现保持 value
        # 不变：6 列滚到中部看到 item≈168，切到 2 列同一 value 却落到
        # item≈56，旧缓存卡全部跑到视口外，只能逐帧重建——这正是还原后
        # 黑屏空档与连续切换建卡风暴的共同根源。锚定后同一批条目留在屏上，
        # 缓存直接复用。
        anchor_item = None
        if cols_changed and old_cols and view:
            sb_now = self.scrollArea.verticalScrollBar()
            stride = _ROW_H + _V_SPACING
            center_y = sb_now.value() + self.scrollArea.viewport().height() / 2
            anchor_item = min(int(center_y / stride) * old_cols, len(view) - 1)
        self._grid_cols = cols
        if same:
            # 列表相等 + 列数不变：网格位置本就正确，不摘不挂。
            changing = self._motionTimer.isActive()
            # 尺寸仍在变化：几何与滚动锚定已收敛，但滚动条 range 还在
            # 异步追赶，此刻按视口范围建卡会建到马上被锚定换掉的位置，
            # 逐帧重复即「闪屏 + 卡顿」。物化统一交给 _on_motion_timeout
            # 在尺寸稳定、锚定完成后做一次；由于锚定保留了同一批条目，
            # 视口内旧缓存卡仍可见，等待期不会出现黑屏。
            prev_suppress = self._suppress_materialize_fade
            if changing:
                self._suppress_materialize_fade = True
            try:
                if not changing:
                    self._materialize_visible(budget=len(self._view))
            finally:
                self._suppress_materialize_fade = prev_suppress
            self._update_count()
            return

        self._view = view
        self._pos_of = {it: i for i, it in enumerate(view)}
        detached = self._clear_grid()
        self.scrollArea.setUpdatesEnabled(False)
        try:
            placed = set()
            for i, item in enumerate(view):
                card = self._card_cache.get(item)
                if card is not None:
                    # parent 未变：insertWidget 不迁移、不 hide，故不 show
                    self.gridLayout.insertWidget(i, card)
                    if not card.isVisible():
                        card.show()  # 仅恢复此前被筛掉而隐藏的卡片
                    placed.add(id(card))
                else:
                    sp = self._new_spacer()
                    self._spacer_at[item] = sp
                    self.gridLayout.insertItem(i, sp)
            for card in detached:
                if id(card) not in placed and card.isVisible():
                    card.hide()
            # EvenFlowLayout 按行均摊铺满，无需 setColumnStretch
            self.gridLayout.activate()
            self._pin_content_height((len(view) + cols - 1) // cols)
        finally:
            self.scrollArea.setUpdatesEnabled(True)
        self._last_view = list(view)
        if anchor_item is not None:
            # range 在 _pin_content_height 之后才由 QScrollArea 异步收敛，
            # 直接 setValue 可能被旧 maximum 钳住；投递到下一轮事件循环
            # 再锚定，并在动画稳定后由 _on_motion_timeout 复核一次。
            QTimer.singleShot(0, lambda it=anchor_item, c=cols: self._apply_scroll_anchor(it, c))
        # 列数变化后新进入视口的条目由 FLIP 的 newcomers 统一短淡入；
        # 此刻物化若再排一轮短淡入，会被动画开头的 _cancel_fade_in 掐断，
        # 新卡片瞬间全显——与没有物化步骤的任务页观感不一致。临时抑制后
        # 恢复原标志，刷新 / 内部重建的呈现契约不受影响。
        changing = self._motionTimer.isActive()
        prev_suppress = self._suppress_materialize_fade
        if (cols_changed and old_geo) or changing:
            self._suppress_materialize_fade = True
        try:
            # 系统动画逐帧 Resize 期间不做大预算物化：列数每帧都在变，
            # 锚定后的视口条目也随之变化，此刻建的卡会被下一帧全部作废，
            # 累积成建卡风暴（单次峰值上百毫秒）。稳定后由
            # _on_motion_timeout 一次补齐即可。黑屏问题由「条目锚定」
            # 解决——同一批文件仍在屏上，缓存卡直接复用，无需等待建卡。
            if not changing:
                self._materialize_visible(budget=len(self._view))
        finally:
            self._suppress_materialize_fade = prev_suppress
        sb = self.scrollArea.verticalScrollBar()
        if _PERF_LOG:
            logger.debug(
                f"[relayout_lazy] cols={cols} rows={(len(view) + cols - 1) // cols} "
                f"view={len(view)} sb=({sb.minimum()},{sb.maximum()}) "
                f"cols_changed={cols_changed} filling={self._filling}"
            )
        self._update_count()
        # 缓存本次收敛后的几何（即时页 / 懒加载页同入口，行为一致）
        self._remember_geometry(cols)
        # 物化已完成、几何收敛到 Last，登记 FLIP（与即时页共用同一调度
        # 入口与动画机制，两页时机 / 参数 / 收敛行为不分叉）。
        if cols_changed and not self._filling and old_geo:
            self._queue_relayout_motion(old_geo)

    def _clear_grid(self):
        "\u6458\u9664\u7f51\u683c\u5185\u5168\u90e8 item\uff08\u5361\u7247\u4fdd\u7559 parent\uff0c\u5360\u4f4d\u683c\u56de\u6536\u8fdb\u6c60\uff09\u3002\n\n        \u61d2\u52a0\u8f7d\u91cd\u6392\u7684\u5173\u952e\u4f18\u5316\uff1a\u5361\u7247**\u4e0d\u8131\u79bb parent**\uff08\u4ecd\u662f scrollContent\n        \u5b50\u63a7\u4ef6\u3001\u4fdd\u6301 visible\uff09\uff0c\u53ea\u4ece\u5e03\u5c40\u6458\u9664\u3002\u5b9e\u6d4b ``setParent(None)`` \u2192\n        ``addWidget`` \u2192 ``show`` \u7684\u5f80\u8fd4\u4f1a\u89e6\u53d1 Fluent style_sheet \u4e8b\u4ef6\u8fc7\u6ee4\u5668\n        \u6570\u5343\u6b21\uff0c\u5360\u4e00\u6b21\u91cd\u6392\u7ea6 80% \u8017\u65f6\uff1b\u4fdd\u7559 parent \u540e 116ms \u2192 21ms\uff085.6\u00d7\uff09\u3002\n\n        \u8fd4\u56de\u6458\u4e0b\u7684 widget\uff0c\u4f9b ``_relayout_lazy`` \u628a\u300c\u672a\u53c2\u4e0e\u65b0\u89c6\u56fe\u300d\u7684\u5361\u7247\n        \u9690\u85cf\uff08\u4e0d\u9500\u6bc1\uff0c\u56de\u5230\u89c6\u56fe\u65f6\u76f4\u63a5\u590d\u7528\uff09\u3002QSpacerItem \u662f\u7eaf\u51e0\u4f55\u5bf9\u8c61\uff0c\n        \u8fdb\u6c60\u590d\u7528\uff0c\u907f\u514d\u6bcf\u6b21\u91cd\u6392\u65b0\u5efa N \u4e2a\u3002\n"
        detached = []
        while self.gridLayout.count():
            item = self.gridLayout.takeAt(0)
            w = item.widget()
            if w is not None:
                detached.append(w)
            else:
                self._spacer_pool.append(item)
        self._spacer_at.clear()
        # 网格已被外部清空：强制下次重排走全量路径，不能短路
        self._last_view = None
        # 视图即将改变：作废可见集合，确保物化后重新通知子类提权
        # （否则分类/搜索切换后，新屏幕上的条目可能仍排在普通队列末尾）
        self._last_visible_items = None
        return detached

    def _new_spacer(self):
        "\u4ece\u6c60\u53d6\u5360\u4f4d\u683c\uff08\u4e0d\u8db3\u624d\u65b0\u5efa\uff09\uff0c\u9ad8\u5ea6\u7edf\u4e00 _SPACER_H \u4fdd\u8bc1\u884c\u7b49\u8ddd\u3002"
        if self._spacer_pool:
            return self._spacer_pool.pop()
        return QSpacerItem(_CARD_MIN_W, _SPACER_H, QSizePolicy.Expanding, QSizePolicy.Fixed)

    # ------------------------------------------------------------ 瀑布流入场
    def _cancel_fade_in(self):
        "\u4e2d\u6b62\u5168\u90e8\u6de1\u5165\u52a8\u753b\u3001\u6062\u590d\u539f\u751f\u7ed8\u5236\uff08\u91cd\u5efa\u5217\u8868\u524d\u8c03\u7528\uff09\u3002\n\n        ``_schedule_fade_in`` / ``_pulse_fade_in`` \u90fd\u4f1a\u5148\u7ed9\u5361\u7247\u6302\u4e0a\u8d77\u59cb\n        \u900f\u660e\u5ea6\u7684\u6548\u679c\uff0c\u518d\u4ea4\u7531\u5bf9\u5e94\u65f6\u95f4\u8f74\u9a71\u52a8\uff1b\u4e2d\u6b62\u65f6\u82e5\u4e0d\u5378\u8f7d\u8fd9\u4e9b\u5361\u7247\u7684\n        \u6548\u679c\uff0c\u5b83\u4eec\u4f1a\u6c38\u4e45\u505c\u5728\u534a\u900f\u660e\uff08\u5b9e\u6d4b\u5237\u65b0\u91cd\u5efa\u540e\u6b8b\u7559\u591a\u5f20\uff09\uff0c\u6eda\u52a8\u8fc7\u53bb\n        \u5c31\u80fd\u770b\u5230\u3002\u9519\u5cf0\u65f6\u95f4\u8f74 / \u6279\u91cf\u77ed\u6de1\u5165 / \u540c\u6b65\u8109\u51b2 / FLIP \u4f4d\u79fb\u90fd\u5728\u6b64\n        \u7edf\u4e00\u6536\u655b\uff0c\u5361\u7247\u5fc5\u987b\u5148\u56de\u5230\u76ee\u6807\u51e0\u4f55\uff0c\u5426\u5219\u4e0b\u4e00\u8f6e\u5e03\u5c40\u4f1a\u57fa\u4e8e\u534a\u8def\u7684\n        \u4f4d\u7f6e\u8ba1\u7b97\uff0c\u51fa\u73b0\u9519\u4f4d\u6216\u6b8b\u7559\u3002\n"
        self._cancel_relayout_motion()
        self._cancel_stagger_fade()
        self._fade_scheduled = 0
        self._fade_min_opacity = 0.0
        self._cancel_batch_fade()
        self._cancel_pulse_fade()

    def _forget_fade(self, card):
        "\u5355\u5361\u88ab\u79fb\u9664\u65f6\u6e05\u7406\u6de1\u5165\u72b6\u6001\uff1b\u65f6\u95f4\u8f74/\u6279\u91cf\u52a8\u753b\u91cc\u7684\u6b8b\u7559\u9010\u5e27\u8df3\u8fc7\u3002"
        card._fade_cancelled = True
        self._restore_fade(card)

    def _restore_fade(self, card):
        "\u5378\u8f7d\u900f\u660e\u5ea6\u6548\u679c\uff0c\u5361\u7247\u56de\u5230\u539f\u751f\u7ed8\u5236\uff08\u5706\u89d2 / \u80cc\u666f\u52a8\u753b / \u5b50\u63a7\u4ef6\uff09\u3002"
        try:
            card.setGraphicsEffect(None)
            card._fade_effect = None
        except RuntimeError:
            pass  # 卡片已被 Qt 销毁，无需恢复

    def _schedule_fade_in(
        self, cards, stagger: bool = True, budget: int = _FADE_MAX_CARDS, min_opacity: float = 0.0
    ):
        "\u628a\u65b0\u5efa\u5361\u7247\u6392\u5165\u5355\u65f6\u95f4\u8f74\u9a71\u52a8\u7684\u9519\u5cf0\u6de1\u5165\uff08\u884c\u7ea7\u8282\u62cd\uff0c\u4e00\u6392\u63a5\u4e00\u6392\uff09\u3002\n\n        \u6240\u6709\u5f85\u6de1\u5165\u5361\u7247\u5728\u540c\u4e00\u5e27\u5148\u6302 ``min_opacity`` \u7684\u6548\u679c\uff08\u53ea\u6539\u7ed8\u5236\u3001\n        \u4e0d\u6539\u51e0\u4f55\uff0c\u5b9e\u6d4b\u4e0d\u6295\u9012 LayoutRequest\uff09\uff0c\u968f\u540e\u7531**\u4e00\u4e2a** PreciseTimer\n        \u65f6\u95f4\u8f74\u9010\u5e27\u6279\u91cf\u63d2\u503c\uff1a\u5361\u7247\u6309\u7f51\u683c\u884c\u5206\u7ec4\uff0c\u540c\u6392\u540c\u523b\u542f\u52a8\uff08\u884c\u8ddd\n        ``_FADE_STAGGER_MS``\uff09\uff0c\u5355\u5361\u5728\u5176\u540e ``_FADE_DURATION_MS`` \u5185\u6309\n        OutQuart \u4ece\u8d77\u59cb\u900f\u660e\u5ea6\u6de1\u6ee1\u3002\u6574\u6279\u9a71\u52a8\u5bf9\u8c61\u6052\u4e3a 1 \u4e2a\uff0c\u66ff\u4ee3\u65e7\u7684\n        \u300c\u961f\u5217 + \u8282\u62cd\u5668 + \u6bcf\u5361\u4e00\u4e2a QPropertyAnimation\u300d\uff0840 \u5f20\u5373 40 \u4e2a\n        \u52a8\u753b\u5bf9\u8c61\u62a2\u4e8b\u4ef6\u5faa\u73af\uff0c\u5165\u573a\u987f\u632b\u6765\u6e90\uff09\uff1b\u6309\u884c\u9519\u5cf0\u4e5f\u8ba9\u6574\u5c4f\u94fa\u5f00\u65f6\u957f\n        \u6bd4\u6309\u5f20\u51cf\u534a\uff0840 \u5f20 10 \u6392\u4ece ~1s \u7f29\u5230 ~0.5s\uff09\u3002\u9996\u6b21\u5165\u573a\u7528 0.0\n        \uff08\u771f\u6b63\u7684\u4ece\u65e0\u5230\u6709\uff09\uff1b\u5237\u65b0\u91cd\u5efa\u7528 ``_REPLAY_SWEEP_MIN_OPACITY``\uff0c\n        \u4fdd\u8bc1\u5237\u65b0\u8fc7\u7a0b\u4e2d\u5361\u7247\u59cb\u7ec8\u53ef\u89c1\u3002\u8d85\u8fc7\u9884\u7b97\uff08\u9ed8\u8ba4 _FADE_MAX_CARDS\uff09\u7684\n        \u5361\u7247\u76f4\u63a5\u5b8c\u5168\u663e\u793a\uff0c\u907f\u514d\u957f\u5217\u8868\u628a\u52a8\u753b\u62d6\u5230\u6570\u79d2\uff1b``budget`` \u53ef\u7531\u8c03\u7528\u65b9\n        \u653e\u5927\u4ee5\u8986\u76d6\u66f4\u5927\u7684\u9996\u5c4f\u3002\n"
        if not self.fade_in or not cards:
            return
        self._fade_min_opacity = min_opacity
        # 一次重建只让预算内张卡片错峰淡入：渐进填充会分多轮建卡，
        # 若每轮各放 40 张，长列表会把动画拖到数秒。滚动新物化走
        # 短淡入，不受该预算限制（每次滚动都该有呈现反馈）。
        if stagger:
            limit = max(budget - self._fade_scheduled, 0)
        else:
            limit = budget
        prepared = []
        for card in list(cards)[:limit]:
            try:
                effect = QGraphicsOpacityEffect(card)
                effect.setOpacity(min_opacity)
                card.setGraphicsEffect(effect)
                card._fade_effect = effect
                card._fade_cancelled = False
                prepared.append(card)
            except RuntimeError:
                continue  # 排入前卡片已被销毁
        if not prepared:
            return
        if not stagger:
            # 滚动新物化：整批共用一个 QVariantAnimation 短淡入（沿用既有
            # 机制，与错峰时间轴互不干扰）。
            self._cancel_batch_fade()
            cards_ref = tuple(prepared)
            anim = QVariantAnimation(self)
            anim.setStartValue(0.0)
            anim.setEndValue(1.0)
            anim.setDuration(_FADE_SCROLL_MS)
            anim.setEasingCurve(_FADE_EASING)
            anim.valueChanged.connect(lambda v, cs=cards_ref: self._apply_batch_opacity(cs, v))
            anim.finished.connect(lambda: self._finish_batch_fade(anim))
            self._batch_fade = (anim, cards_ref)
            anim.start()
            return
        self._fade_scheduled += len(prepared)
        self._extend_stagger_fade(prepared)

    def _extend_stagger_fade(self, prepared):
        "\u628a\u4e00\u6279\u5361\u7247\u5e76\u5165\u9519\u5cf0\u65f6\u95f4\u8f74\uff1b\u5df2\u5728\u8dd1\u5219\u76f4\u63a5\u7eed\u6392\u5c3e\u90e8\uff08\u4e0d\u65ad\u62cd\uff09\u3002\n\n        \u6bcf\u5361\u8d77\u59cb\u504f\u79fb\u6309\u300c\u884c\u300d\u8ba1\uff1a``\u884c\u53f7 = \u672c\u6b21\u91cd\u5efa\u5df2\u6392\u5165\u5f20\u6570 // \u5f53\u524d\u5217\u6570``\uff0c\n        \u540c\u6392\u5361\u7247\u62ff\u5230\u540c\u4e00\u504f\u79fb\u3001\u540c\u523b\u542f\u52a8\u3002``_fade_scheduled`` \u5728\u8c03\u7528\u524d\u5df2\u7d2f\u52a0\n        \u672c\u6279\u5f20\u6570\uff0c\u4f5c\u5168\u5c40\u6e38\u6807\u4fdd\u8bc1\u6e10\u8fdb\u586b\u5145\u591a\u8f6e\u5efa\u5361\u65f6\u884c\u53f7\u8fde\u7eed\u9012\u589e\u3001\u94fa\u5f00\u987a\u5e8f\n        \u59cb\u7ec8\u81ea\u4e0a\u800c\u4e0b\uff08stagger=True \u7684\u8c03\u7528\u65b9\u2014\u2014\u9996\u5c4f\u7269\u5316 / \u6e10\u8fdb\u586b\u5145 /\n        replay_from_top\u2014\u2014\u4f20\u5165\u987a\u5e8f\u90fd\u662f\u7f51\u683c\u987a\u5e8f\uff09\u3002\n"
        cols = self._grid_cols or 1
        base = self._fade_scheduled - len(prepared)
        new_starts = [((base + i) // cols) * _FADE_STAGGER_MS for i in range(len(prepared))]
        if self._stagger_fade is None:
            self._stagger_fade = (list(prepared), new_starts)
            self._stagger_start = time.monotonic()
            self._staggerTimer.start()
        else:
            cards, starts = self._stagger_fade
            cards.extend(prepared)
            starts.extend(new_starts)

    def _on_stagger_tick(self):
        "\u65f6\u95f4\u8f74\u5e27\u56de\u8c03\uff1a\u6309\u7edd\u5bf9\u65f6\u949f\u9010\u5361\u63d2\u503c\uff08\u884c\u7ea7\u9519\u5cf0 + OutQuart \u624b\u5de5\u8ba1\u7b97\uff09\u3002\n\n        \u5e27\u5ef6\u8fdf\u7531\u5355\u8c03\u65f6\u949f\u8865\u507f\u2014\u2014\u6bcf\u5361\u6309\u81ea\u5df1\u7684 (start, start+\u65f6\u957f) \u7a97\u53e3\u76f4\u63a5\n        \u7b97\u5230\u5f53\u524d\u65f6\u523b\u7684\u8fdb\u5ea6\uff0c\u665a\u5230\u7684\u5e27\u4e00\u6b21\u8ffd\u5e73\u3001\u4e0d\u9010\u5e27\u7d2f\u79ef\uff1b\u6de1\u6ee1\u7684\u5361\u7247\u5f53\u573a\n        \u5378\u8f7d\u900f\u660e\u5ea6\u6548\u679c\u5e76\u6807\u8bb0\u8df3\u8fc7\uff0c\u65f6\u95f4\u8f74\u5c3e\u90e8\u9010\u5e27\u5f00\u9500\u968f\u5b8c\u6210\u6570\u9012\u51cf\u3002\u5168\u90e8\n        \u6de1\u6ee1\u540e\u505c\u8868\u6e05\u6001\uff08\u51e0\u4f55/\u7ed8\u5236\u4e0e\u65e7\u5b9e\u73b0\u5b8c\u5168\u4e00\u81f4\uff1a\u7a33\u6001\u96f6\u5408\u6210\u5f00\u9500\uff09\u3002\n"
        fade = self._stagger_fade
        if fade is None:
            self._staggerTimer.stop()
            return
        cards, starts = fade
        elapsed = (time.monotonic() - self._stagger_start) * 1000
        lo = self._fade_min_opacity
        done = True
        for card, st in zip(cards, starts, strict=True):
            if getattr(card, "_fade_cancelled", False):
                continue
            p = (elapsed - st) / _FADE_DURATION_MS
            if p >= 1.0:
                try:
                    card._fade_cancelled = True
                except RuntimeError:
                    continue  # 卡片已被 Qt 销毁，无需恢复
                self._restore_fade(card)  # 淡满即卸载效果
            elif p > 0.0:
                done = False
                effect = getattr(card, "_fade_effect", None)
                if effect is not None:
                    try:
                        effect.setOpacity(lo + (1.0 - lo) * _out_quart(p))
                    except RuntimeError:
                        pass
            else:
                done = False  # 未到启动点：保持起始透明度
        if done:
            self._staggerTimer.stop()
            self._stagger_fade = None

    def _cancel_stagger_fade(self):
        "\u4e2d\u6b62\u9519\u5cf0\u65f6\u95f4\u8f74\uff1a\u5361\u7247\u5168\u90e8\u6062\u590d\u539f\u751f\u5b8c\u5168\u663e\u793a\uff08\u91cd\u5efa/\u6eda\u52a8\u6536\u655b\u7528\uff09\u3002"
        fade = self._stagger_fade
        if fade is None:
            return
        self._stagger_fade = None
        self._staggerTimer.stop()
        for card in fade[0]:
            try:
                card._fade_cancelled = True
            except RuntimeError:
                pass
            self._restore_fade(card)

    def _apply_batch_opacity(self, cards, value):
        "\u6279\u91cf\u77ed\u6de1\u5165\uff1a\u5355\u52a8\u753b\u9010\u5361\u5237\u540c\u4e00 opacity\uff08\u5361\u7247\u53ef\u80fd\u5df2\u88ab\u56de\u6536\uff09\u3002"
        v = float(value)
        for card in cards:
            effect = getattr(card, "_fade_effect", None)
            if effect is not None:
                try:
                    effect.setOpacity(v)
                except RuntimeError:
                    pass

    def _finish_batch_fade(self, anim):
        "\u6279\u91cf\u77ed\u6de1\u5165\u7ed3\u675f\uff1a\u5378\u8f7d\u5168\u90e8 effect\uff0c\u56de\u5230\u539f\u751f\u7ed8\u5236\u3002"
        if self._batch_fade is None or self._batch_fade[0] is not anim:
            return
        _, cards = self._batch_fade
        self._batch_fade = None
        for card in cards:
            self._restore_fade(card)
        anim.deleteLater()

    def _cancel_batch_fade(self):
        "\u4e2d\u6b62\u6279\u91cf\u77ed\u6de1\u5165\uff08\u91cd\u5efa / \u6eda\u52a8\u6536\u655b\u524d\u8c03\u7528\uff09\u3002"
        if self._batch_fade is None:
            return
        anim, cards = self._batch_fade
        self._batch_fade = None  # 先置空，防 stop() 触发 finished 重入
        anim.stop()
        for card in cards:
            self._restore_fade(card)
        anim.deleteLater()

    def replay_from_top(self):
        "\u5237\u65b0\u5448\u73b0\uff08\u5f53\u524d\u5951\u7ea6\uff09\uff1a\u6eda\u56de\u5217\u8868\u9876\u90e8 + \u5361\u7247\u4ece\u7b2c\u4e00\u5f20\u8d77\u81ea\u4e0a\u800c\u4e0b\u9010\u5f20\u5237\u65b0\u3002\n\n        \u7528\u6237 2026-11-09 \u660e\u786e\u8981\u6c42\u300c\u5237\u65b0\u540e\u5217\u8868\u4ece\u9876\u90e8\u5f00\u59cb\u5f80\u4e0b\u5237\u65b0\u300d\uff0c\u53d6\u4ee3\n        11-06 \u7684\u300c\u539f\u5730\u540c\u6b65\u8109\u51b2\u300d\u5951\u7ea6\u3002\u8fd9\u91cc\u590d\u7528\u521d\u6b21\u52a0\u8f7d\u7684\u9519\u5cf0\u6de1\u5165\u673a\u5236\n        \uff08``_schedule_fade_in``\uff09\uff0c\u4f46\u987a\u5e8f\u6309\u7f51\u683c\u884c\u5217\u3001\u8303\u56f4\u9650\u5b9a\u56de\u9876\u90e8\u540e\u7684\n        \u9996\u5c4f\uff1a\u6240\u6709\u53c2\u4e0e\u5361\u7247\u540c\u5e27\u6302 opacity=0\uff0c\u518d\u6309 16ms \u8282\u62cd\u9010\u5f20\u6de1\u5165\uff0c\n        \u89c6\u89c9\u5373\u300c\u4ece\u9876\u90e8\u5f00\u59cb\u5f80\u4e0b\u5237\u4e00\u904d\u300d\u3002\u53ea\u6539\u7ed8\u5236\uff0c\u4e0d\u6458\u6302\u7f51\u683c\u3001\u4e0d\u6539\u884c\u9ad8\u3002\n\n        \u7a7a\u5217\u8868\u6ca1\u6709\u5361\u7247\u53ef\u6de1\u5165\uff0c\u6539\u4e3a\u8ba9\u7a7a\u72b6\u6001\u6d6e\u5c42\u540c\u6b65\u8109\u51b2\u4e00\u6b21\uff0c\u4fdd\u8bc1\u300c\u70b9\u5237\u65b0\n        \u5fc5\u6709\u53cd\u9988\u300d\uff08\u5b9e\u6d4b\u7a7a\u5217\u8868\u66fe\u56e0 ``_card_cache`` \u4e3a\u7a7a\u800c\u5b8c\u5168\u65e0\u53cd\u9988\uff09\u3002\n"
        # 回顶部放在取消动画之前：valueChanged 可能物化顶部占位格并排入
        # 短淡入，随后统一取消，避免两套动画叠加
        sb = self.scrollArea.verticalScrollBar()
        if sb.value() != 0:
            sb.setValue(0)
        self._cancel_fade_in()
        self._fade_scheduled = 0
        y1 = self.scrollArea.viewport().height()
        cols = self._grid_cols or 1
        rows = []
        # 只扫首屏 + 一行余量对应的索引区间；千级列表不再为每个刷新整表遍历
        stride = _ROW_H + _V_SPACING
        max_row = int((y1 + _ROW_H) // stride) + 2
        stop = min(max_row * cols, self.gridLayout.count())
        for i in range(stop):
            item = self.gridLayout.itemAt(i)
            w = item.widget() if item is not None else None
            if w is None or not w.isVisible():
                continue
            if w.y() < y1 + _ROW_H:  # 首屏 + 一行余量，向下衔接自然
                rows.append((i // cols, i % cols, w))
        rows.sort(key=lambda t: (t[0], t[1]))
        cards = [w for _, _, w in rows]
        if cards:
            # 视口内全部参与（默认 40 张预算在宽屏首屏可能不够）。
            # 起始透明度不能为 0：否则点击刷新的一瞬间整屏卡片全透明，
            # 用户看到的就是白屏；连点则每次都清零，变成「全白」。
            self._schedule_fade_in(
                cards,
                stagger=True,
                budget=max(_FADE_MAX_CARDS, len(cards)),
                min_opacity=_REPLAY_SWEEP_MIN_OPACITY,
            )
        elif self._empty_shown:
            self._pulse_fade_in([self.emptyHint])

    def replay_fade_in(self):
        "\u975e\u5237\u65b0\u573a\u666f\u7684\u539f\u5730\u53cd\u9988\uff1a\u5f53\u524d\u53ef\u89c1\u5361\u7247\u6574\u5c4f\u540c\u6b65\u95ea\u4e00\u6b21\uff08\u53ea\u6539\u7ed8\u5236\uff09\u3002\n\n        \u300c\u5f00\u59cb\u89e3\u5bc6\u300d\u7b49\u5185\u90e8\u626b\u63cf\u4f1a\u89e6\u53d1\u91cd\u5efa\uff0c\u4f46\u4e0d\u5e94\u628a\u7528\u6237\u89c6\u70b9\u62c9\u56de\u9876\u90e8\uff0c\n        \u4ecd\u6cbf\u7528 11-06 \u7684\u540c\u6b65\u8109\u51b2\uff1b\u7528\u6237\u4e3b\u52a8 / \u81ea\u52a8\u5237\u65b0\u4e00\u5f8b\u8d70\n        ``replay_from_top()``\u3002\u5360\u4f4d\u683c\u6ca1\u6709 widget\uff0c\u81ea\u52a8\u8df3\u8fc7\uff1b\u51e0\u4f55\u96f6\u4f4d\u79fb\u3002\n"
        self._cancel_fade_in()
        self._fade_scheduled = 0
        # 卡片 y 是 scrollContent 坐标系，与滚动条 value 同一坐标系
        sb = self.scrollArea.verticalScrollBar()
        y0 = sb.value()
        y1 = y0 + self.scrollArea.viewport().height()
        cols = self._grid_cols or 1
        in_view = []
        # 视口行范围对应的索引区间即可覆盖全部可见卡片（千级列表零整表扫描）
        stride = _ROW_H + _V_SPACING
        first = max(int(y0 // stride) - 1, 0)
        last = int(y1 // stride) + 1
        count = self.gridLayout.count()
        for i in range(first * cols, min((last + 1) * cols, count)):
            item = self.gridLayout.itemAt(i)
            w = item.widget() if item is not None else None
            if w is None or not w.isVisible():
                continue
            top = w.y()
            if top < y1 and top + w.height() > y0:
                in_view.append(w)
        self._pulse_fade_in(in_view)

    def _pulse_fade_in(self, cards):
        "\u6574\u5c4f\u540c\u6b65\u8109\u51b2\uff1a\u6240\u6709\u5361\u7247\u540c\u65f6\u4ece _REPLAY_MIN_OPACITY \u56de\u5230 1.0\u3002\n\n        \u4e0e ``_schedule_fade_in`` \u7684\u7011\u5e03\u6d41\u523b\u610f\u5206\u5f00\uff1a\u4e0d\u8d70\u9519\u5cf0\u65f6\u95f4\u8f74\u3001\u4e0d\u5403\n        40 \u5f20\u9884\u7b97\u3001\u4e0d\u6392\u89c6\u53e3\u5916\u5361\u7247\u3002\u6574\u6279\u5171\u7528**\u4e00\u4e2a** QVariantAnimation\n        \u9010\u5e27\u5237\u5168\u90e8\u6548\u679c\uff08\u65e7\u5b9e\u73b0\u6bcf\u5361\u4e00\u4e2a QPropertyAnimation\uff0c\u89c6\u53e3\u51e0\u5341\u5f20\u5373\n        \u51e0\u5341\u4e2a\u52a8\u753b\u5bf9\u8c61\u62a2\u4e8b\u4ef6\u5faa\u73af\uff09\uff1b\u7ed3\u675f\u65f6\u7edf\u4e00\u5378\u8f7d\u6548\u679c\u3001\u6062\u590d\u539f\u751f\u7ed8\u5236\u3002\n        \u52a8\u753b\u767b\u8bb0\u8fdb ``_pulse_anim``\uff0c\u7531 ``_cancel_fade_in`` \u5728\u91cd\u5efa\u524d\u7edf\u4e00\n        \u6536\u5c3e\uff0c\u907f\u514d\u52a8\u753b\u56de\u8c03\u89e6\u78b0\u5df2\u5220\u9664\u7684\u5361\u7247\u3002\n"
        prepared = []
        for card in cards:
            try:
                effect = QGraphicsOpacityEffect(card)
                effect.setOpacity(_REPLAY_MIN_OPACITY)
                card.setGraphicsEffect(effect)
                card._fade_effect = effect
                card._fade_cancelled = False
                prepared.append((card, effect))
            except RuntimeError:
                continue  # 排入前卡片已被销毁
        if not prepared:
            return
        self._cancel_pulse_fade()
        pairs_ref = tuple(prepared)
        anim = QVariantAnimation(self)
        anim.setStartValue(_REPLAY_MIN_OPACITY)
        anim.setEndValue(1.0)
        anim.setDuration(_REPLAY_PULSE_MS)
        anim.setEasingCurve(_FADE_EASING)
        anim.valueChanged.connect(lambda v, ps=pairs_ref: self._apply_pulse_frame(ps, v))
        anim.finished.connect(lambda a=anim: self._finish_pulse_fade(a))
        self._pulse_anim = (anim, pairs_ref)
        anim.start()

    def _apply_pulse_frame(self, pairs, value):
        "\u8109\u51b2\u5e27\u56de\u8c03\uff1a\u628a\u5f53\u524d\u900f\u660e\u5ea6\u5237\u5230\u5168\u90e8\u6548\u679c\uff08\u5361\u7247\u53ef\u80fd\u5df2\u88ab\u9500\u6bc1\uff09\u3002"
        v = float(value)
        for _card, effect in pairs:
            try:
                effect.setOpacity(v)
            except RuntimeError:
                pass

    def _finish_pulse_fade(self, anim):
        "\u8109\u51b2\u7ed3\u675f\uff1a\u5378\u8f7d\u5168\u90e8\u6548\u679c\uff0c\u56de\u5230\u539f\u751f\u7ed8\u5236\u3002"
        pulse = self._pulse_anim
        if pulse is None or pulse[0] is not anim:
            return  # 已被 _cancel_fade_in / _cancel_pulse_fade 接管
        self._pulse_anim = None
        for card, _ in pulse[1]:
            self._restore_fade(card)
        anim.deleteLater()

    def _cancel_pulse_fade(self):
        "\u4e2d\u6b62\u540c\u6b65\u8109\u51b2\uff08\u91cd\u5efa / \u6536\u655b\u524d\u8c03\u7528\uff09\uff1a\u6062\u590d\u539f\u751f\u5b8c\u5168\u663e\u793a\u3002"
        pulse = self._pulse_anim
        if pulse is None:
            return
        self._pulse_anim = None  # 先置空，防 stop() 触发 finished 重入
        anim, pairs = pulse
        anim.stop()
        for card, _ in pairs:
            self._restore_fade(card)
        anim.deleteLater()

    # ------------------------------------------------------------ 懒加载物化
    def _on_lazy_scroll(self, _value):
        "\u6eda\u52a8\u6761\u79fb\u52a8 \u2192 \u6536\u655b\u5728\u9014\u6de1\u5165 + \u7269\u5316\u89c6\u53e3\u5185\u5360\u4f4d\u683c\uff08\u5373\u65f6\u9875\u4e3a\u7a7a\u64cd\u4f5c\uff09\u3002"
        if self.lazy_fill:
            # 滚动时几十个 QGraphicsOpacityEffect 参与每帧离屏合成、时间轴
            # 又与滚动事件抢事件循环，是掉帧主因。滚动本身是连续视觉变化，
            # 直接让瀑布流卡片完全显示比叠加淡入更顺滑。
            if self._stagger_fade is not None or self._batch_fade is not None:
                self._cancel_fade_in()
            # 滚动期间物化/回收会 activate() 布局，必须先把位移动画收敛，
            # 否则布局会覆盖逐帧插值，或把停在半路的卡片重新排布。
            # 列数切换后的锚定 setValue 也走这里，但它属于重排的一部分，
            # 不是用户滚动，不应打断刚登记的 FLIP。
            if not self._anchor_in_progress:
                self._cancel_relayout_motion()
            self._materialize_visible(stagger=False)

    def _continue_materialize(self, stagger: bool, budget):
        "\u5206\u5e27\u7269\u5316\u7eed\u4f20\u5165\u53e3\uff1a\u6e05\u6389\u6392\u961f\u6807\u8bb0\u540e\u4ece\u65ad\u70b9\u7ee7\u7eed\u3002"
        self._materialize_queued = False
        self._materialize_visible(stagger, budget)

    def _apply_scroll_anchor(self, item_index: int, cols: int):
        "\u5217\u6570\u53d8\u5316\u540e\u628a\u951a\u5b9a\u6761\u76ee\u5e26\u56de\u89c6\u53e3\u4e2d\u5fc3\uff08QScrollArea range \u6536\u655b\u540e\u8c03\u7528\uff09\u3002"
        if cols <= 0 or not self._view:
            return
        sb = self.scrollArea.verticalScrollBar()
        stride = _ROW_H + _V_SPACING
        target = int((item_index // cols) * stride - self.scrollArea.viewport().height() / 2)
        target = max(0, min(target, sb.maximum()))
        if sb.value() != target:
            self._anchor_in_progress = True
            try:
                sb.setValue(target)
            finally:
                # QScrollArea 的 range / value 会在事件循环里再收敛一次，
                # 那次 valueChanged 同属锚定余波，不能让它打断 FLIP。
                QTimer.singleShot(0, self._clear_anchor_flag)

    def _clear_anchor_flag(self):
        self._anchor_in_progress = False

    def _materialize_visible(self, stagger: bool = True, budget=None):
        "\u628a\u89c6\u53e3\u8986\u76d6\u884c\uff08\u4e0a\u4e0b\u5404\u9884\u8f7d _LAZY_PRELOAD_ROWS \u884c\uff09\u7684\u5360\u4f4d\u683c\u66ff\u6362\u4e3a\u771f\u5b9e\u5361\u7247\u3002\n\n        \u672a\u8fdb\u8fc7\u89c6\u53e3\u7684\u6761\u76ee\u59cb\u7ec8\u4fdd\u6301\u5360\u4f4d\u683c\u2014\u2014\u5343\u7ea7\u6587\u4ef6\u4e5f\u53ea\u7ef4\u62a4\u51e0\u5341\u5f20\u771f\u5b9e\u5361\u7247\uff0c\n        \u5185\u5b58\u4e0e\u6784\u5efa\u5f00\u9500\u90fd\u53ea\u4e0e\u53ef\u89c1\u8303\u56f4\u76f8\u5173\u3002\u5237\u65b0\u91cd\u5efa\u671f\u95f4\u7531\n        ``_suppress_materialize_fade`` \u5173\u6389\u5165\u573a\u52a8\u753b\uff1a\u51e0\u4f55\u6536\u655b\u7167\u505a\uff0c\u6539\u7531\n        ``replay_fade_in`` \u7edf\u4e00\u505a\u6574\u5c4f\u540c\u6b65\u8109\u51b2\uff08\u907f\u514d\u91cd\u5efa\u540e\u7684\u5361\u7247\u53c8\u81ea\u4e0a\u800c\u4e0b\n        \u94fa\u5f00\u4e00\u904d\uff09\u3002\u6807\u5fd7\u5fc5\u987b\u8986\u76d6**\u5168\u90e8**\u7269\u5316\u5165\u53e3\u2014\u2014``_relayout_lazy`` \u5185\u90e8\n        \u4e5f\u4f1a\u8c03\u7528\u672c\u65b9\u6cd5\uff0c\u53ea\u6539 ``_replace_cards`` \u91cc\u7684\u663e\u5f0f\u8c03\u7528\u4f1a\u6f0f\u6389\u5b83\u3002\n\n        ``budget`` \u63a7\u5236\u5355\u5e27\u65b0\u5efa\u5361\u7247\u9884\u7b97\uff1a``None``\uff08\u9ed8\u8ba4\uff09\u6309**\u81ea\u9002\u5e94\u6eda\u52a8\u9884\u7b97**\n        \uff08``_MATERIALIZE_FRAME_BUDGET_MS / \u6700\u8fd1\u5355\u5361\u8017\u65f6``\uff0c\u4e0b\u9650 1\u3001\u4e0a\u9650\n        ``_MATERIALIZE_MAX_NEW``\uff09\uff0c\u9ad8\u901f\u6eda\u52a8\u9010\u6279\u7eed\u4f20\u4fdd\u5e27\u7387\u2014\u2014\u6162\u673a\u4e0a\u5355\u5361\n        9.5ms \u65f6\u81ea\u52a8\u964d\u4e3a 1~2 \u5f20/\u5e27\uff0c\u7f29\u7565\u56fe\u7f13\u5b58\u547d\u4e2d\u53d8\u5feb\u540e\u81ea\u52a8\u653e\u5bbd\uff1b\u663e\u5f0f\n        \u4f20\u5165\u4e0d\u5c0f\u4e8e\u89c6\u56fe\u957f\u5ea6\u7684\u9884\u7b97\u8868\u793a**\u4e00\u6b21\u586b\u6ee1\u89c6\u53e3**\uff0c\u7528\u4e8e\u6700\u5927\u5316/\u8fd8\u539f\u8fd9\u7c7b\n        \u9759\u6001\u5207\u6362\u2014\u2014\u4e0d\u7559\u6570\u767e\u6beb\u79d2\u7a7a\u767d\uff08\u65e7\u5b9e\u73b0\u6cbf\u7528\u6eda\u52a8\u9884\u7b97\uff0c84 \u683c\u8981\u5206 14 \u5e27\n        \u624d\u8865\u9f50\uff0c\u7528\u6237\u5373\u89c1\u300c\u5207\u6362\u7a97\u53e3\u540e\u5361\u7247\u5361\u4f4f\u4e0d\u52a8\u300d\uff09\u3002\n"
        if not self._view or not self._grid_cols:
            return
        t0 = time.perf_counter()
        cols = self._grid_cols
        stride = _ROW_H + _V_SPACING
        y0 = self.scrollArea.verticalScrollBar().value()
        y1 = y0 + self.scrollArea.viewport().height()
        first_row = max(int(y0 // stride) - _LAZY_PRELOAD_ROWS, 0)
        last_row = min(
            int(y1 // stride) + _LAZY_PRELOAD_ROWS,
            (len(self._view) - 1) // cols,
        )
        changed = False
        new_cards = []
        if budget is None:
            # 自适应单帧预算：把每帧物化开销压进帧预算。除数下限 0.1ms 防零；
            # 上限封顶防复用路径的极快测量值把单帧建卡数放大到失控。
            budget_left = max(
                1,
                min(
                    int(_MATERIALIZE_FRAME_BUDGET_MS / max(self._card_build_ema_ms, 0.1)),
                    _MATERIALIZE_MAX_NEW,
                ),
            )
        else:
            budget_left = budget
        for pos in range(first_row * cols, (last_row + 1) * cols):
            if pos >= len(self._view):
                break
            item = self._view[pos]
            if item in self._card_cache:
                continue
            if budget_left is not None and budget_left <= 0:
                # 单帧建卡预算用尽：余下行下帧续传（本方法重入时已物化
                # 条目自然跳过，从断点继续）。滚动每帧建卡开销被压进
                # 帧预算，长列表高速滚动不再逐批顿挫。尺寸变化期间每帧
                # 都会重入，必须防重入，否则堆积多条续传链又变成建卡风暴。
                if not self._materialize_queued:
                    self._materialize_queued = True
                    QTimer.singleShot(0, lambda: self._continue_materialize(stagger, budget))
                break
            if budget_left is not None:
                budget_left -= 1
            self._spacer_at.pop(item, None)
            t_card = time.perf_counter()
            card = self._reuse_card(item)  # 优先复用回收卡片
            if card is None:
                card = self._make_card(item)
            # 采样单卡耗时（复用/新建两条路径都计入：字节缓存命中的解码
            # 约 16ms、纯复用亚毫秒），0.7/0.3 指数平滑避免单次波动让
            # 预算来回跳，供下一帧自适应预算取数。
            self._card_build_ema_ms = (
                time.perf_counter() - t_card
            ) * 1000 * 0.3 + self._card_build_ema_ms * 0.7
            card._lazy_item = item  # 反向映射：移除时由卡片找回条目
            self._card_cache[item] = card
            # 原位替换：占位格→卡片，同索引同尺寸（64 高、列宽均分），
            # replace_item 复用旧几何、不触发全量 _doLayout——这是滚动
            # 卡顿的根因修复（原版 takeAt+insertWidget 每次都 O(n) 全量重排）。
            old = self.gridLayout.replace_item(pos, QWidgetItem(card))
            if old is not None:
                self._spacer_pool.append(old)
            # reparent（首次建卡）/ 回收复用都会让卡片处于隐藏态，必须显式 show
            card.show()
            new_cards.append((pos, card))
            changed = True
        # 视口外卡片回收为占位格：常驻卡片数始终与可见范围相当
        # 尺寸变化期间列数在几帧内连续跳变（6→4→2），此刻回收会把刚
        # 按旧列缓存的卡片逐个 replace_item 并触发全量布局，单次峰值
        # 上百毫秒；缓存多留几帧无妨，稳定后 _on_motion_timeout 的补齐
        # 会统一回收到正确范围。
        recycled = (
            False if self._motionTimer.isActive() else self._recycle_offscreen(first_row, last_row)
        )
        if changed or recycled:
            # replace_item 通常不置脏（几何未变），activate 短路返回近乎零开销；
            # 仅当旧几何无效（初始化铺格前）被标脏时才全量收敛，保证任意时刻
            # 网格几何已是最终值（后续 LayoutRequest 零位移）。
            self.gridLayout.activate()
            if _PERF_LOG:
                logger.debug(
                    f"[materialize] rows={first_row}-{last_row} changed={changed} "
                    f"recycled={recycled} new={len(new_cards)} "
                    f"cache={len(self._card_cache)} "
                    f"dirty={self.gridLayout._geo_dirty} "
                    f"dt={(time.perf_counter() - t0) * 1000:.1f}ms"
                )
            if not self._suppress_materialize_fade and new_cards:
                # 几何收敛后再挂透明度效果：新建卡片错峰淡入。
                # 顺序以「当前可见区域」为起点（区内仍自上而下），视口外上下
                # 各 2 行的预载卡片排到最后——否则滚到中部刷新时，用户会先等
                # 一批看不见的卡片淡完，可见区域才迟迟开始铺开。
                in_view, preload = [], []
                for pos, card in new_cards:
                    row_top = (pos // cols) * stride
                    (in_view if y0 <= row_top <= y1 else preload).append(card)
                self._schedule_fade_in(in_view + preload, stagger=stagger)
        # 通知子类「当前屏幕上真正可见的条目」：按视口 y 范围算，**不含**
        # 上下各 2 行的预载行。可见内容变化才通知（行内小幅滚动零开销），
        # 子类据此把封面等后台探测优先分给当前屏幕而非整份列表顺序。
        vis_first = max(int(y0 // stride), 0)
        vis_last = min(int(y1 // stride), (len(self._view) - 1) // cols)
        visible_items = (
            tuple(self._view[vis_first * cols : (vis_last + 1) * cols])
            if vis_last >= vis_first
            else ()
        )
        if visible_items != self._last_visible_items:
            self._last_visible_items = visible_items
            self._on_visible_items(visible_items)

    def _recycle_offscreen(self, first_row: int, last_row: int) -> bool:
        "\u628a\u8fdc\u79bb\u89c6\u53e3\u7684\u771f\u5b9e\u5361\u7247\u56de\u6536\u4e3a\u5360\u4f4d\u683c\uff08\u61d2\u52a0\u8f7d\u9875\u7684\u7b97\u6cd5\u6838\u5fc3\uff09\u3002\n\n        \u5b9e\u6d4b\uff1a\u4e0d\u56de\u6536\u65f6\u6eda\u8fc7\u5343\u7ea7\u5217\u8868\u4f1a\u7d2f\u79ef 876 \u5f20\u771f\u5b9e\u5361\u7247\uff0c\u6b64\u540e\u4e00\u6b21\n        ``_relayout_lazy`` \u8017\u65f6 2676ms\uff08\u8fd1 3 \u79d2\u5047\u6b7b\uff09\uff1b\u56de\u6536\u540e\u5e38\u9a7b\u5361\u7247\n        \u7a33\u5b9a\u5728\u51e0\u5341\u5f20\u3002\u4fdd\u7559\u7a97\u53e3\uff08\u00b1_LAZY_KEEP_ROWS \u884c\uff09\u523b\u610f\u5927\u4e8e\u7269\u5316\u9884\u8f7d\n        \u7a97\u53e3\uff08\u00b12 \u884c\uff09\uff0c\u907f\u514d\u4e34\u754c\u5904\u5c0f\u5e45\u6765\u56de\u6eda\u52a8\u53cd\u590d\u5efa\u5361 / \u62c6\u5361\u3002\n"
        if not self._card_cache or not self._view:
            return False
        cols = self._grid_cols
        total_rows = (len(self._view) - 1) // cols
        keep_first = max(first_row - _LAZY_KEEP_ROWS, 0)
        keep_last = min(last_row + _LAZY_KEEP_ROWS, total_rows)
        recycled = False
        for item, card in list(self._card_cache.items()):
            pos = self._pos_of.get(item)
            if pos is None:
                # 已被筛出当前视图：卡片已隐藏且不在网格中，回收进池
                self._forget_fade(card)
                self._card_cache.pop(item, None)
                self._park_card(card)
                recycled = True
                continue
            row = pos // cols
            if keep_first <= row <= keep_last:
                continue
            self._forget_fade(card)
            sp = self._new_spacer()
            # 原位替换：卡片→占位格，同索引同尺寸，replace_item 复用旧几何、
            # 不触发全量 _doLayout（滚动卡顿根因修复）。
            self.gridLayout.replace_item(pos, sp)
            self._card_cache.pop(item, None)
            self._park_card(card)  # 隐藏入池，不销毁
            self._spacer_at[item] = sp
            recycled = True
        return recycled

    # ------------------------------------------------------------ 卡片管理
    def pending_items(self) -> list:
        "\u6e10\u8fdb\u586b\u5145\u4e2d\u5c1a\u672a\u5efa\u5361\u7684\u5728\u9014\u6761\u76ee\uff08\u4f9b\u5b50\u7c7b\u505a\u53bb\u91cd\u65f6\u5408\u5e76\uff0c\u907f\u514d\u8bbf\u95ee\u5185\u90e8\u72b6\u6001\uff09\u3002"
        return list(self._pending_paths)

    def _add_cards(self, cards, relayout: bool = True):
        "\u8ffd\u52a0\u4e00\u6279\u5df2\u6784\u5efa\u597d\u7684\u5361\u7247\u3002"
        if not cards:
            return
        self._cards.extend(cards)
        # 追加是一次独立的呈现事件：重置入场预算，让新增卡片同样淡入
        self._fade_scheduled = 0
        self._schedule_fade_in(cards)
        if relayout:
            self._relayout()

    def _replace_cards(self, paths, progressive: bool = False, refresh: bool = False):
        "\u7528\u4e00\u7ec4\u6761\u76ee\u91cd\u5efa\u5361\u7247\u5217\u8868\uff08``progressive=True`` \u65f6\u5206\u6279\u6e10\u8fdb\u586b\u5145\uff09\u3002\n\n        \u6761\u76ee\u5185\u5bb9\u5bf9\u57fa\u7c7b\u4e0d\u900f\u660e\uff1a\u76f4\u63a5\u4f20\u7ed9\u5b50\u7c7b ``_make_card``\u2014\u2014\u53ef\u4ee5\u662f\u8def\u5f84\n        \u5b57\u7b26\u4e32\uff0c\u4e5f\u53ef\u4ee5\u662f\u643a\u5e26\u9884\u53d6\u5143\u6570\u636e\u7684\u5143\u7ec4\uff08\u907f\u514d\u5efa\u5361\u65f6\u518d\u8bbf\u95ee\u78c1\u76d8\uff09\u3002\n        ``refresh=True`` \u8868\u793a\u7531\u300c\u5237\u65b0\u300d\u89e6\u53d1\uff1a\u91cd\u5efa\u540e\u56de\u5230\u5217\u8868\u9876\u90e8\u5e76\u81ea\u4e0a\u800c\u4e0b\n        \u9010\u5f20\u5237\u65b0\uff08\u5f53\u524d\u5448\u73b0\u5951\u7ea6\uff09\uff1b\u5185\u90e8\u626b\u63cf\u89e6\u53d1\u7684\u91cd\u5efa\u4fdd\u6301\u539f\u89c6\u70b9\u4e0e\u539f\u5730\u53cd\u9988\u3002\n"
        # 重建前按子类规则预排序条目：渐进填充路径直接按此顺序逐张补格，
        # 不会再走 _sort_cards()，因此初始显示顺序必须在这里定好。
        # 稳定排序保证同状态内维持目录扫描/手工添加的相对次序。
        paths = self._sort_items(paths)
        # 旧列表即将销毁：先中止其淡入动画，避免动画回调触碰已删除卡片
        self._cancel_fade_in()
        # 作废尚未播放的 FLIP First（其键是即将销毁的旧卡片对象）：否则
        # 计时器到期后新卡片全部落入 newcomers，只做极淡的补位淡入，
        # 没有任何位移，观感即「刷新后最大化没有动画」。
        self._motionTimer.stop()
        self._pending_motion_geo = None
        self._settled_geo = {}
        self._settled_cols = 0
        self._fill_refresh = refresh
        # 连点刷新：上一轮渐进填充可能仍冻结着绘制，先收尾再开始新一轮
        # （都在同一同步段内完成，不会产生可见中间帧）
        self._unfreeze_fill(replay_fade=False)
        if self.lazy_fill:
            # 懒加载路径：只记条目 + 铺占位格，真实卡片滚动到视口才创建。
            #
            # 重建必须「原子化」：清空网格会让滚动条最大值骤降为 0，其
            # valueChanged 会用尚未更新的 _view 误物化卡片；滚动条显隐又
            # 触发视口 Resize → 40ms 后二次全量重排。两者叠加就是刷新时
            # 卡片上下晃动。这里阻断滚动条信号、关闭绘制、隐藏旧卡片，
            # 结束后恢复滚动位置并取消期间排队的防抖重排。
            sb = self.scrollArea.verticalScrollBar()
            saved_value = sb.value()
            # 首次进入页面（缓存为空、非刷新）保留瀑布流入场；刷新重建
            # 一律不排物化入场，改由 replay_from_top() 从顶部统一铺开，
            # 避免两套淡入叠加成不可控的逐行刷新。
            had_cards = bool(self._card_cache)
            self._suppress_materialize_fade = had_cards or refresh
            # 只断 valueChanged：重建期间 range 骤降/回顶会触发误物化，
            # 但「rangeChanged→SmoothScrollBar.setRange」的同步链必须保持
            # 畅通——QSignalBlocker 会连 rangeChanged 一起吞掉，浮动滚动条
            # 从此停在 (0,0)：delegate 误判「已滚到底」吃掉滚轮事件、滚动
            # 条也不显示，直到全屏触发列数变化才恢复（真机实测）。
            sb.valueChanged.disconnect(self._on_lazy_scroll)
            self.scrollArea.setUpdatesEnabled(False)
            try:
                self._pending_paths = deque()
                # 回收池里的卡片不在 _card_cache 中，重建时一并销毁
                for c in list(self._card_cache.values()) + self._card_pool:
                    # 先隐藏再 deleteLater：可见且被摘掉父控件的 QWidget
                    # 会短暂成为顶层窗口，在下一帧闪现成「跳出的卡片」
                    c.hide()
                    c.deleteLater()
                self._card_pool.clear()
                self._card_cache.clear()
                self._clear_grid()
                self._items = list(paths)
                self._filling = True  # 铺格完成前抑制空提示
                self._relayout()
                self._filling = False
                self._update_count()
                # 刷新回顶部；内部重建恢复原滚动位置（超出时自动钳制）。
                # 信号被阻断，故由下方显式按新视口物化一次
                sb.setValue(0 if refresh else saved_value)
                self._materialize_visible()
            finally:
                self._suppress_materialize_fade = False
                sb.valueChanged.connect(self._on_lazy_scroll)
                self.scrollArea.setUpdatesEnabled(True)
            # 重建期间因滚动条显隐排队的 resize 重排已无必要（列数按最终
            # 视口宽度算过），取消它以免 40ms 后再摘挂一次全部卡片
            self._relayoutTimer.stop()
            if refresh:
                # 用户 / 自动刷新：回顶部 + 自上而下逐张刷新（当前契约）
                self.replay_from_top()
            elif had_cards:
                # 非刷新的内部重建：原地脉冲，不拉走视点
                self.replay_fade_in()
            return
        self._pending_paths = deque()  # 取消在途的分批填充，避免旧批次串扰新列表
        # 区分「启动首扫」与「已有列表的刷新重建」：只有后者才需要隐藏
        # 中间态，启动时的流式入场（窗口先出、卡片渐次出现）应保留
        had_cards = bool(self._cards)
        for c in self._cards:
            # 同上：脱离布局前先隐藏，避免 deleteLater 生效前闪现
            c.hide()
            c.deleteLater()
        self._cards.clear()
        if progressive:
            # 填充期间抑制空提示：避免"清空→首批建完"之间闪现居中的空状态
            self._filling = True
            self._fill_restore_value = self.scrollArea.verticalScrollBar().value()
            if had_cards:
                # 清空网格后 range 骤降、value 被 clamp 到 0，随后卡片从
                # 第 0 张逐批补格——不受控的中间态会变成一帧一帧的「从
                # 顶部涌现」。冻结整页绘制让中间态完全不可见：完成后一次性
                # 解冻，再由 replay_from_top() 统一呈现受控的「回顶部 +
                # 自上而下逐张刷新」（刷新）或原地脉冲（内部重建）。
                # 布局计算 / resize 不受 updatesEnabled 影响，填充照常跑。
                # 空列表没有「逐批补格」的中间态，冻结毫无意义且会漏掉
                # 完成分支（_fill_next_chunk 直接早退），故不冻结
                if paths:
                    self._fill_frozen = True
                    self.setUpdatesEnabled(False)
        self._relayout()  # 先空排一次，确定当前列数供分批补格使用
        if progressive:
            self._pending_paths = deque(paths)
            self._fill_next_chunk()
        else:
            new_cards = [self._make_card(p) for p in paths]
            self._cards.extend(new_cards)
            self._filling = False
            # 先挂透明度再入网格，避免首帧闪现完整卡片
            self._schedule_fade_in(new_cards)
            self._relayout()
            if refresh:
                self.replay_from_top()

    def _unfreeze_fill(self, replay_fade: bool = True):
        "\u6e10\u8fdb\u91cd\u5efa\u6536\u5c3e\uff1a\u4e00\u6b21\u6027\u6062\u590d\u7ed8\u5236\uff0c\u53ef\u9009\u8ba9\u53ef\u89c1\u533a\u6574\u5c4f\u95ea\u4e00\u6b21\u3002\n\n        \u96c6\u4e2d\u5904\u7406\u662f\u4e3a\u4e86\u8ba9\u300c\u6b63\u5e38\u5b8c\u6210\u300d\u300c\u7a7a\u5217\u8868\u65e9\u9000\u300d\u300c\u8fde\u70b9\u5237\u65b0\u6536\u5c3e\u300d\u4e09\u6761\n        \u8def\u5f84\u90fd\u80fd\u53ef\u9760\u89e3\u51bb\u2014\u2014\u4efb\u4f55\u4e00\u6761\u6f0f\u6389\u90fd\u4f1a\u628a\u9875\u9762\u6c38\u4e45\u7559\u5728\u4e0d\u7ed8\u5236\u72b6\u6001\u3002\n"
        if not self._fill_frozen:
            return
        self._fill_frozen = False
        self.setUpdatesEnabled(True)
        self.update()
        if replay_fade:
            if self._fill_refresh:
                self.replay_from_top()
            else:
                self.replay_fade_in()

    def _fill_next_chunk(self):
        "\u65f6\u95f4\u7247\u5206\u6279\u5efa\u5361\uff1a\u5355\u5e27\u6784\u5efa\u6ee1 _FILL_BUDGET_MS \u6beb\u79d2\u5373\u8ba9\u51fa\u4e8b\u4ef6\u5faa\u73af\u3002\n\n        \u9875\u9762\u5148\u51fa\u3001\u5361\u7247\u6e10\u8fdb\u586b\u5145\u4e0d\u5047\u6b7b\uff1b\u65f6\u95f4\u5207\u7247\u8ba9\u6bcf\u5e27\u5f00\u9500\u53ef\u63a7\u4e14\u7a33\u5b9a\uff0c\n        \u586b\u5145\u671f\u95f4\u6eda\u52a8 / \u60ac\u505c\u7b49\u4ea4\u4e92\u4e0d\u6389\u5e27\u3002\n"
        if not self._pending_paths:
            # 队列清空：填充结束，恢复空提示判定。
            # 兜底解冻：走完最后一批的链会先进 else 完成分支解冻，此处
            # 对连点刷新残留的 timer 是 no-op；而「空列表 / 队列被外部
            # 清空」没有完成分支，必须在这里收尾，否则页面会永久停在
            # 不绘制状态（实测清空目录后点刷新即触发）。
            self._filling = False
            self._update_count()
            self._unfreeze_fill(replay_fade=False)
            # 空列表刷新没有「最后一批」完成分支，反馈在这里补一次
            # （replay_from_top 会让空状态浮层同步脉冲，按钮不会像失灵）
            if self._fill_refresh and not self._cards:
                self.replay_from_top()
            return
        start = len(self._cards)
        t0 = time.monotonic()
        while self._pending_paths:
            self._cards.append(self._make_card(self._pending_paths.popleft()))
            # time.monotonic() 单位为秒，预算常量以毫秒定义，必须换算
            if time.monotonic() - t0 >= _FILL_BUDGET_MS / 1000:
                break
        # 只把本时间片新增卡片补进网格末尾（列数未变时与全量重排等价，避免 O(n²) 重排）
        cols = self._grid_cols or 1
        chunk = self._cards[start:]
        # 本批卡片接在上批淡入队列之后，保证整页自上而下的出现顺序。
        # 冻结重建期间不排淡入：动画会在不可见状态下跑完，白费；
        # 解冻后由 _unfreeze_fill() 按 _fill_refresh 选择「回顶部 +
        # 自上而下逐张刷新」或原地脉冲。
        if not self._fill_frozen:
            self._schedule_fade_in(chunk)
        for i, card in enumerate(chunk):
            self._grid_add_widget(card, start + i)
        # 每批补格后立即钉住内容最小高度：QScrollArea 的异步 resize 滞后于
        # 网格增长，追赶期间布局会在不够的高度内激活、把行高压扁（卡片叠压）
        self._pin_content_height((len(self._cards) + cols - 1) // cols)
        self._update_count()
        if self._pending_paths:
            QTimer.singleShot(0, self._fill_next_chunk)
        else:
            # 全部填充完成：解除空提示抑制（目录为空时正确显示空状态）
            self._filling = False
            self._update_count()
            # 刷新回到顶部；内部重建把刷新前的滚动位置找回来（超出时钳制）
            restore = getattr(self, "_fill_restore_value", None)
            if restore is not None:
                self._fill_restore_value = None
                self.scrollArea.verticalScrollBar().setValue(0 if self._fill_refresh else restore)
            # 一次性解冻：刷新由 replay_from_top() 呈现「回顶部 + 自上而下
            # 逐张刷新」；内部重建保持原视点并原地同步闪一次
            self._unfreeze_fill()

    def _remove_cards(self, cards):
        "\u6279\u91cf\u79fb\u9664\u5361\u7247\u5e76\u91cd\u6392\u4e00\u6b21\u3002"
        if self.lazy_fill:
            removed_items = []
            for c in cards:
                self._forget_fade(c)
                item = getattr(c, "_lazy_item", None)
                if item is None or item not in self._items:
                    continue
                self._card_cache.pop(item, None)
                self._on_card_removed(c)
                c.hide()  # 脱离布局前隐藏，避免 deleteLater 生效前闪现
                c.deleteLater()
                removed_items.append(item)
            if not removed_items:
                return
            for it in removed_items:
                try:
                    self._items.remove(it)
                except ValueError:
                    pass
            self._relayout()
            return
        cards = [c for c in cards if c in self._cards]
        if not cards:
            return
        for c in cards:
            self._forget_fade(c)
            self._cards.remove(c)
            self._on_card_removed(c)
            c.hide()
            c.deleteLater()
        self._relayout()

    def _remove_card(self, card):
        "\u79fb\u9664\u5355\u4e2a\u5361\u7247\u5e76\u91cd\u6392\u3002"
        self._remove_cards([card])

    def _clear_cards(self):
        "\u6e05\u7a7a\u5168\u90e8\u5361\u7247\u5e76\u91cd\u6392\uff08\u9010\u5361\u89e6\u53d1 ``_on_card_removed`` \u8054\u52a8\u94a9\u5b50\uff09\u3002"
        self._remove_cards(list(self._cards))

    # ------------------------------------------------------------ 空状态浮层
    def _set_empty_visible(self, visible: bool):
        '\u663e\u793a/\u9690\u85cf\u7a7a\u72b6\u6001\u63d0\u793a\u6d6e\u5c42\uff08\u663e\u793a\u524d\u540c\u6b65\u51e0\u4f55\u5e76\u7f6e\u9876\uff09\u3002\n\n        \u6e10\u8fdb\u586b\u5145\u8fdb\u884c\u4e2d\u5f3a\u5236\u9690\u85cf\uff1a\u9875\u9762\u521a\u6253\u5f00\u3001\u9996\u6279\u5361\u7247\u5c1a\u672a\u5efa\u5b8c\u65f6\uff0c\n        \u4f1a\u77ed\u6682\u51fa\u73b0"0 \u4e2a\u6587\u4ef6"\u7684\u5047\u8c61\uff0c\u95ea\u73b0\u5c45\u4e2d\u7a7a\u63d0\u793a\u540e\u53c8\u6d88\u5931\u3002\n'
        if self._filling:
            visible = False
        if visible == self._empty_shown:
            # 状态未变时直接返回：重复 setVisible / setText 会向 Qt 投递
            # LayoutRequest，进而触发整页布局补算（滚动网格可能被重排）
            return
        self._empty_shown = visible
        if visible:
            self._sync_overlay_geometry()
            self.emptyHint.raise_()
        self.emptyHint.setVisible(visible)

    def _sync_overlay_geometry(self):
        # 浮层几何跟随滚动区视口（geometry() 已是 scrollArea 坐标系）
        self.emptyHint.setGeometry(self.scrollArea.viewport().geometry())
