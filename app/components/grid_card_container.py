# coding: utf-8
"""卡片网格容器基类 —— 固定工具栏 + 独立滚动卡片网格双区骨架。

页面结构（任务管理 / 已解密两页共用）：
- 上侧：工具栏卡片固定，不随列表滚动；
- 下侧：独立滚动区域，内部是自适应列数的卡片网格——滚动条在滚动区内部，
  不再贴着窗口右缘贯穿工具栏高度。

子类钩子：
- ``_make_card(item)``：由条目构建单张卡片（必选）；
- ``_sort_items(items)``：重建前对条目预排序（默认保持原顺序）——渐进填充路径
  直接按此顺序逐张补格、不走 ``_sort_cards()``，故需在此保证初始顺序；
- ``_sort_cards()``：重排前对 ``_cards`` 排序（默认保持既有顺序，仅即时页）；
- ``_visible_cards()``：返回参与排布的卡片（默认全部，供搜索/过滤页覆写，仅即时页）；
- ``_lazy_filter()``：懒加载页的条目过滤（默认全部条目）；
- ``_update_count()``：刷新工具栏计数与空状态提示（必选）；
- ``_on_card_removed(card)``：卡片被移除时的联动（默认无操作）。

两种填充模式：
- 即时模式（默认）：条目逐个建卡入网格，时间片分批防假死；
- 懒加载模式（类属性 ``lazy_fill = True``）：先为全部条目铺 QSpacerItem
  占位格（纯几何对象而非控件，千级条目铺格也只花几毫秒），真实卡片
  滚动到视口内（上下各预载 2 行）才按需创建——首屏与滚动均不卡顿，
  滚动条高度始终正确。

入场呈现（类属性 ``fade_in = True``）：新建卡片先在同一帧挂 opacity=0
的透明度效果，再由**单个 QVariantAnimation 时间轴**按「行级错峰」驱动
整批淡入——同排卡片同刻启动，一排接一排铺开，形成瀑布流「逐行浮现」。
整批只有一个动画对象逐帧批量刷透明度（替代旧的每卡一个 QPropertyAnimation），
透明度只改绘制、不改几何，结束时立即卸载效果恢复原生绘制，
因此不会触发 Qt 布局补算（不产生卡片位移）。

列数切换呈现（类属性 ``relayout_motion = True``）：全屏 / 最大化导致
2 列 ↔ 4 列（或更多）时走 FLIP 动画——重排前快照视口卡片旧几何（First），
布局收敛到新几何（Last）后把卡片放回旧位置（Invert），再用单个
QVariantAnimation 逐帧插值 x/y/w/h 播放到新位置（Play）。列数变化会同时
改变位置和列宽，因此插值的是完整 QRect 而非仅 move()。无旧几何的新进
视口卡片同步短淡入，与位移共用一个动画对象，不增加并发动画。

几何重排与动画播放刻意解耦：列数跳变时**立即**重排（滚动条/物化按新列数
计算，不出现"无滚动条 / 滚不动"的中间态），但 FLIP 延后到视口尺寸稳定后
才播一次；窗口最大化 / 还原自带约 250ms 的系统动画，期间 Resize 每隔
几十毫秒就来一次，若列数一变就立即播 300ms 动画，会被后续 Resize 的收敛
逻辑切成几段，表现为"闪一下再跳到位置"。动画播放期间冻结布局几何写入，
避免任何 LayoutRequest 把卡片拉回终点；两页共用同一调度入口，确保任务页
与已解密页动画时机、参数、收敛行为完全一致。
"""

from collections import deque
import time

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
    """OutQuart 缓动 ``1-(1-t)^4``（淡入插值手工计算，不建动画对象）。"""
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
    """固定工具栏 + 滚动卡片网格的页面骨架（消除两页约 60% 的重复代码）。"""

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
        self._filling = False     # 渐进填充进行中：抑制空状态提示闪现
        self._fill_restore_value = None  # 渐进重建前的滚动位置（填充完成时恢复）
        self._fill_frozen = False    # 渐进重建期间冻结页面绘制（隐藏中间态）
        self._fill_refresh = False   # 本轮重建是否来自「刷新」（决定回顶部 / 恢复视点）

        # 懒加载状态（lazy_fill=True 的页面使用）
        self._items = []        # 全量数据条目（对基类不透明：路径或元组）
        self._view = []         # 过滤排序后的展示条目
        self._card_cache = {}   # 已物化卡片：item → card
        self._spacer_at = {}    # 未物化占位格：item → QSpacerItem
        self._spacer_pool = []  # 可复用占位格池（重排时零新建）
        self._card_pool = []    # 回收可复用的卡片（子类决定如何重新绑定）
        self._pos_of = {}       # item → 当前 _view 中的位置（回收定位）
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
        self._stagger_start = 0.0        # 时间轴起始单调时钟（绝对时间插值）
        self._staggerTimer = QTimer(self)
        self._staggerTimer.setInterval(_FADE_TICK_MS)
        self._staggerTimer.setTimerType(Qt.PreciseTimer)
        self._staggerTimer.timeout.connect(self._on_stagger_tick)
        self._fade_scheduled = 0  # 本次重建已排入淡入的累计张数（上限 40）
        self._batch_fade = None   # 滚动短淡入：(QVariantAnimation, cards)
        self._pulse_anim = None   # 同步脉冲：(QVariantAnimation, [(card, effect)])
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
        self.scrollArea.verticalScrollBar().valueChanged.connect(
            self._on_lazy_scroll
        )

        # 空状态提示：叠加在滚动区中央的浮层（表情卡片 + 提示文字，
        # 对鼠标透明，不拦卡片操作）
        self.emptyHint = EmptyStatusWidget(
            "暂无内容", self.scrollArea, image_name="task_complete.png"
        )
        self.emptyHint.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.emptyHint.hide()
        self._empty_shown = False   # 记录显隐状态，避免重复 setVisible 触发布局

    # ------------------------------------------------------------ 钩子（子类实现）
    def _make_card(self, path: str):
        """由路径构建单张卡片（子类必须实现）。"""
        raise NotImplementedError

    def _sort_items(self, items: list) -> list:
        """重建前对条目预排序（默认保持原顺序）。

        渐进填充路径（``_replace_cards(progressive=True)``）直接按条目顺序
        逐张建卡补格，事后不再调用 ``_sort_cards()``；因此初始顺序必须在此
        决定。子类按业务规则覆写（如任务页「未解密在上、已解密沉底」）。
        """
        return items

    def _sort_cards(self):
        """重排前排序钩子（默认保持既有顺序）。"""

    def _visible_cards(self) -> list:
        """参与排布的卡片（默认全部；搜索/过滤页覆写，仅即时页）。"""
        return self._cards

    def _lazy_filter(self) -> list:
        """懒加载页的条目过滤钩子（默认全部条目；搜索/分类页覆写）。"""
        return list(self._items)

    def _reuse_card(self, item):
        """从回收池取卡片并重新绑定条目；默认不复用（返回 None）。"""
        return None

    def _park_card(self, card):
        """回收卡片：默认销毁；懒加载页覆写为放入池复用。"""
        card.hide()
        card.deleteLater()

    def visible_items(self) -> tuple:
        """当前视口内**实际可见**的展示条目（自上而下、自左而右）。

        不含上下预载行——子类据此把有限的后台资源（封面 / 元数据探测）
        只分给当前屏幕，而不是按整份列表顺序排队。封装成方法是为了不把
        内部缓存直接暴露给 view 层。
        """
        return self._last_visible_items or ()

    def _on_visible_items(self, items):
        """屏幕内可见条目发生变化时的钩子（默认无操作，懒加载页可覆写）。

        仅在可见内容真正变化时触发（滚动未跨行、视图短路重排均为零开销）。
        ``items`` 顺序即网格展示顺序，供子类按「当前界面优先」调度任务。
        """

    def _update_count(self):
        """刷新工具栏计数与空状态提示（子类必须实现）。"""
        raise NotImplementedError

    def _on_card_removed(self, card):
        """卡片被移除时的联动钩子（默认无操作）。"""

    # ------------------------------------------------------------ 事件
    def _on_relayout_timeout(self):
        """防抖到期：页面已隐藏就只记 pending，绝不为看不见的页面做全量摘挂。

        可见性判断刻意放在这里而非 ``_relayout()`` 内部：业务主动触发的
        重排（后台重建列表、增删卡片）必须同步执行以保证几何正确，不能
        因为页面当时隐藏就被跳过；只有「尺寸变化」这类纯视觉重排才该省。
        """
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
                if (self._stagger_fade is not None
                        or self._batch_fade is not None):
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
        """顶层窗口是否处于最小化 / 隐藏（纯查询，不投递事件）。"""
        try:
            w = self.window()
            return bool(w.isMinimized() or w.isHidden())
        except RuntimeError:
            return False

    def _on_motion_timeout(self):
        """视口尺寸稳定后补齐视口并播放列数切换 FLIP（两页共用入口）。"""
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
        """FLIP 收敛后补齐懒加载页的视口物化（即时页为空操作）。

        列数切换时 scrollContent 高度从「全屏少数行」变为「正常多数行」，
        QScrollArea 的滚动条 range / value 在事件循环里异步收敛；重排当帧
        的 ``_materialize_visible()`` 依据的是收敛前的滚动状态，视口下半部
        会留下未物化的占位格——用户即见「还原后卡片卡在上方一大片空白，
        滚动一下滚轮才恢复」（滚动触发 ``_on_lazy_scroll`` 重新物化）。
        动画收敛 / 被跳过后主动做一次等价补齐，消除这个时序窗口。

        传入``budget=len(self._view)`` 表示不按滚动的自适应分帧预算截断：
        窗口切换是一次性静态重排，视口内可能有几十上百个占位格；沿用滚动
        预算会让补齐分多帧拖到数百毫秒，期间大片空白——正是「切换窗口
        卡住」的成因。
        本方法只在尺寸落定后调用，连续 Resize 期间由 ``_relayout_lazy``
        刻意跳过物化，避免反复建卡形成闪屏与卡顿。
        """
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
        """登记 FLIP 的 First 快照，等窗口尺寸稳定后统一播放一次。

        即时页与懒加载页的重排都走这里，保证两页动画时机、参数、收敛行为
        完全一致；几何本身已在 ``_relayout`` 里立即收敛，延迟只影响观感。
        """
        if not old_geo:
            self._pending_motion_geo = None
            self._motionTimer.stop()
            return
        self._pending_motion_geo = old_geo
        self._motionTimer.start()

    def _on_viewport_resized(self):
        """视口尺寸变化后的子类钩子（基类空操作）。"""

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
        """卡片入格（扁平索引）+ 立即显示。

        必须显式 show：``_make_card`` 建卡的 parent 是页面本身，addWidget
        时 Qt 会把卡片迁移到布局容器（scrollContent），**setParent 迁移
        即 hide**。hidden 的 widget 在布局 sizeHint() 中贡献为 0，QScrollArea
        据此把内容高度压小 → 网格各行被强制压缩、卡片挤到错误位置；卡片
        稍后被显示后高度恢复、卡片又弹回原位——两帧之间的大幅位移就是
        「点刷新后卡片上下晃动」。淡入模式下 show 由 opacity=0 效果遮蔽，
        不会闪现。

        注意：``_relayout``（即时页）**不走这里**——它摘布局项时不脱离
        parent，卡片始终 visible，回填 addWidget 不迁移也就不需 show；
        本入口仅供 ``_add_cards`` / ``_materialize_visible`` 等新建卡片路径。
        """
        self.gridLayout.insertWidget(pos, card)
        card.show()

    def _visible_grid_cards(self) -> list:
        """视口当前覆盖行内的已物化卡片（全屏重排后柔和过渡的作用域）。

        只取视口上下各一行——全屏切换时真正被看到的就是这些卡片，
        对它们挂 opacity 效果开销可控（几十张），视口外卡片保持原生绘制。
        与懒加载的预载行数（上下各 2 行）刻意不同：过渡只需覆盖可见区。
        """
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
        """列数变化前快照视口附近卡片几何（FLIP 的 First）。

        只取当前视口上下各一行：全屏切换时用户真正看到的就是这些卡片，
        且其 QRect 与重排后同属 ``scrollContent`` 坐标系，可直接插值。
        首次排布（``_grid_cols == 0``）返回空字典，不触发动画。

        抓取前先收敛在途动画：业务主动重排（转换结束、增删卡片）可能撞在
        上一轮位移播放中途，若直接快照会拿到插值半路的几何，新一轮动画
        就会从「半路」倒退着起步。收敛后 First 始终是稳定几何。

        优先取上一次稳定布局的缓存几何：Resize 事件与 QScrollArea 自动布局
        的先后顺序不保证，实时快照有时已经是新列几何，First==Last 时 FLIP
        直接退化成硬切（表现为「第一次有动画，第二次没有」）。缓存的几何
        由每次布局收敛后写入，与事件顺序无关。
        """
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
        """记录本次布局收敛后的可见卡片几何（供下一次 FLIP 作 First）。"""
        try:
            self._settled_geo = {
                card: QRect(card.geometry())
                for card in self._visible_grid_cards()
            }
            self._settled_cols = cols
        except RuntimeError:
            self._settled_geo = {}
            self._settled_cols = 0

    def _play_relayout_motion(self, old_geo: dict):
        """列数变化后的 FLIP 动画：Invert 回旧几何 → Play 插值到新几何。

        ``old_geo`` 来自 ``_snapshot_visible_geometry()``；为空时（首次排布 /
        动画关闭）退化为原来的硬切，不额外挂任何效果。

        整批只用一个 ``QVariantAnimation``：视口几十张卡片若各挂一个
        QPropertyAnimation，会在切换瞬间并发几十个动画抢事件循环——正是
        全屏顿挫的成因。单动画逐帧批量刷 ``setGeometry``，帧开销只与可见
        卡片数线性相关，与列表总量无关。
        """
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
            if (start is None
                    or start.right() <= 0 or start.left() >= vp_w
                    or start.bottom() <= y0 or start.top() >= y1):
                newcomers.append(card)      # 列数变化后新进入视口 / 旧位置在视口外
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
            lambda v, ps=pairs_ref, fs=fades_ref:
                self._apply_relayout_frame(ps, fs, float(v))
        )
        anim.finished.connect(lambda: self._finish_relayout_motion(anim))
        self._move_anim = (anim, pairs_ref, fades_ref)
        anim.start()

    def _apply_relayout_frame(self, pairs, fades, t: float):
        """单帧：批量插值 x/y/w/h（列数变化会同时改变位置与列宽），
        并同步补齐无旧几何卡片的淡入。"""
        for card, start, end in pairs:
            try:
                card.setGeometry(QRect(
                    round(start.x() + (end.x() - start.x()) * t),
                    round(start.y() + (end.y() - start.y()) * t),
                    round(start.width() + (end.width() - start.width()) * t),
                    round(start.height() + (end.height() - start.height()) * t),
                ))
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
        """收敛到最终状态（动画跑完 / 被中止时共用）：精确落到目标几何
        （消除插值取整误差），并卸载 newcomer 的透明度效果。"""
        for card, _, end in pairs:
            try:
                card.setGeometry(end)
            except RuntimeError:
                pass
        for card in fades:
            self._restore_fade(card)

    def _finish_relayout_motion(self, anim):
        """动画跑完：交还布局所有权，卡片几何与网格布局完全一致。"""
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
        """中止在途位移：连续全屏切换 / 滚动 / 重建时立即收敛，绝不让
        卡片停在半路或带着半透明效果进入下一轮布局。"""
        if self._move_anim is None:
            return
        anim, pairs, fades = self._move_anim
        self._move_anim = None   # 先置空，防 stop() 触发 finished 重入
        anim.stop()
        self._settle_relayout_motion(pairs, fades)
        # 解锁即可：取消路径后面紧跟重排，重排自己会 activate() 收敛几何。
        self.gridLayout.set_geometry_locked(False)
        anim.deleteLater()

    def _pin_content_height(self, rows: int):
        """把滚动内容高度主动拉到网格需求（rows 行 × 固定行高），只增不减。

        渐进填充/重建期间，QScrollArea 对 scrollContent 的 resize 是异步
        的（LayoutRequest 逐帧追赶），会出现「网格需求已涨、内容高度未涨」
        的窗口——布局在这个不够的高度内激活，会把各行强制
        压缩（实测行高 64 被压到 50~59），卡片超出格子相互叠压，视觉即
        「卡片挤压晃动」。这里主动把内容拉高到需求，布局激活时高度永远
        足够，压缩帧不再出现。

        只增不减（``sc.resize`` 也遵守最小值，不压缩当前已更高的内容）：
        不用 ``setMinimumHeight`` 常驻约束——实测它会在 QScrollArea 的
        某些 resize 时序下静默把滚动位置清零（range 缩小时 value 不经
        clamp 直接归 0，破坏「筛选/刷新保持滚动位置」的既定行为）。
        内容变少的收缩交给 QScrollArea 按自身时序异步完成，届时 range
        正常缩小、value 正常 clamp。行高按 _ROW_H 常量计算（与
        TaskCard setFixedHeight(64) 一致，两页共用）。
        """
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
        """按视口宽度计算列数并重排（即时页 / 任务管理）。

        两条性能约束，均由 400 卡 2→4 列基准实测得出（优化前 644~1019ms）：

        1. **卡片不脱离 parent**：旧算法 ``takeAt + setParent(None) +
           addWidget + show`` 的往返会触发 QFluentWidgets 样式事件过滤器
           上万次（单次重排 10824 次），且每次 parent 迁移都会 hide/show。
           改为只从布局摘除 item，卡片仍是 scrollContent 子控件、保持
           visible，回填时 addWidget 不再迁移 parent，也就无需 show。
           与 ``_relayout_lazy`` 已验证的「116ms → 21ms（5.6×）」同源。
        2. **列数与卡片序列都没变就完全短路**：导航切页、滚动条显隐都会
           发 viewport Resize，旧算法无条件全量摘挂一次；现在只刷新计数。
        """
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
        old_geo = (self._snapshot_visible_geometry()
                   if cols_changed and self._grid_cols and not self._filling
                   else {})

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
        """懒加载重排：全部条目铺占位格（滚动条高度正确），已建卡片原位回填。

        - 视图与列数均未变 → 跳过全部摘挂（零开销），仅按需物化；
        - 否则卡片保留 parent/visible 回填，占位格从池复用；
        - 被筛掉的卡片隐藏保留，回到视图时直接复用，不重建。
        """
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
        old_geo = (self._snapshot_visible_geometry()
                   if cols_changed and old_cols and not self._filling
                   else {})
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
                        card.show()   # 仅恢复此前被筛掉而隐藏的卡片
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
            QTimer.singleShot(
                0, lambda it=anchor_item, c=cols: self._apply_scroll_anchor(it, c)
            )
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
                f"[relayout_lazy] cols={cols} rows={(len(view)+cols-1)//cols} "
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
        """摘除网格内全部 item（卡片保留 parent，占位格回收进池）。

        懒加载重排的关键优化：卡片**不脱离 parent**（仍是 scrollContent
        子控件、保持 visible），只从布局摘除。实测 ``setParent(None)`` →
        ``addWidget`` → ``show`` 的往返会触发 Fluent style_sheet 事件过滤器
        数千次，占一次重排约 80% 耗时；保留 parent 后 116ms → 21ms（5.6×）。

        返回摘下的 widget，供 ``_relayout_lazy`` 把「未参与新视图」的卡片
        隐藏（不销毁，回到视图时直接复用）。QSpacerItem 是纯几何对象，
        进池复用，避免每次重排新建 N 个。
        """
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
        """从池取占位格（不足才新建），高度统一 _SPACER_H 保证行等距。"""
        if self._spacer_pool:
            return self._spacer_pool.pop()
        return QSpacerItem(
            _CARD_MIN_W, _SPACER_H, QSizePolicy.Expanding, QSizePolicy.Fixed
        )

    # ------------------------------------------------------------ 瀑布流入场
    def _cancel_fade_in(self):
        """中止全部淡入动画、恢复原生绘制（重建列表前调用）。

        ``_schedule_fade_in`` / ``_pulse_fade_in`` 都会先给卡片挂上起始
        透明度的效果，再交由对应时间轴驱动；中止时若不卸载这些卡片的
        效果，它们会永久停在半透明（实测刷新重建后残留多张），滚动过去
        就能看到。错峰时间轴 / 批量短淡入 / 同步脉冲 / FLIP 位移都在此
        统一收敛，卡片必须先回到目标几何，否则下一轮布局会基于半路的
        位置计算，出现错位或残留。
        """
        self._cancel_relayout_motion()
        self._cancel_stagger_fade()
        self._fade_scheduled = 0
        self._fade_min_opacity = 0.0
        self._cancel_batch_fade()
        self._cancel_pulse_fade()

    def _forget_fade(self, card):
        """单卡被移除时清理淡入状态；时间轴/批量动画里的残留逐帧跳过。"""
        card._fade_cancelled = True
        self._restore_fade(card)

    def _restore_fade(self, card):
        """卸载透明度效果，卡片回到原生绘制（圆角 / 背景动画 / 子控件）。"""
        try:
            card.setGraphicsEffect(None)
            card._fade_effect = None
        except RuntimeError:
            pass  # 卡片已被 Qt 销毁，无需恢复

    def _schedule_fade_in(self, cards, stagger: bool = True,
                          budget: int = _FADE_MAX_CARDS,
                          min_opacity: float = 0.0):
        """把新建卡片排入单时间轴驱动的错峰淡入（行级节拍，一排接一排）。

        所有待淡入卡片在同一帧先挂 ``min_opacity`` 的效果（只改绘制、
        不改几何，实测不投递 LayoutRequest），随后由**一个** PreciseTimer
        时间轴逐帧批量插值：卡片按网格行分组，同排同刻启动（行距
        ``_FADE_STAGGER_MS``），单卡在其后 ``_FADE_DURATION_MS`` 内按
        OutQuart 从起始透明度淡满。整批驱动对象恒为 1 个，替代旧的
        「队列 + 节拍器 + 每卡一个 QPropertyAnimation」（40 张即 40 个
        动画对象抢事件循环，入场顿挫来源）；按行错峰也让整屏铺开时长
        比按张减半（40 张 10 排从 ~1s 缩到 ~0.5s）。首次入场用 0.0
        （真正的从无到有）；刷新重建用 ``_REPLAY_SWEEP_MIN_OPACITY``，
        保证刷新过程中卡片始终可见。超过预算（默认 _FADE_MAX_CARDS）的
        卡片直接完全显示，避免长列表把动画拖到数秒；``budget`` 可由调用方
        放大以覆盖更大的首屏。
        """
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
            anim.valueChanged.connect(
                lambda v, cs=cards_ref: self._apply_batch_opacity(cs, v)
            )
            anim.finished.connect(lambda: self._finish_batch_fade(anim))
            self._batch_fade = (anim, cards_ref)
            anim.start()
            return
        self._fade_scheduled += len(prepared)
        self._extend_stagger_fade(prepared)

    def _extend_stagger_fade(self, prepared):
        """把一批卡片并入错峰时间轴；已在跑则直接续排尾部（不断拍）。

        每卡起始偏移按「行」计：``行号 = 本次重建已排入张数 // 当前列数``，
        同排卡片拿到同一偏移、同刻启动。``_fade_scheduled`` 在调用前已累加
        本批张数，作全局游标保证渐进填充多轮建卡时行号连续递增、铺开顺序
        始终自上而下（stagger=True 的调用方——首屏物化 / 渐进填充 /
        replay_from_top——传入顺序都是网格顺序）。
        """
        cols = self._grid_cols or 1
        base = self._fade_scheduled - len(prepared)
        new_starts = [((base + i) // cols) * _FADE_STAGGER_MS
                      for i in range(len(prepared))]
        if self._stagger_fade is None:
            self._stagger_fade = (list(prepared), new_starts)
            self._stagger_start = time.monotonic()
            self._staggerTimer.start()
        else:
            cards, starts = self._stagger_fade
            cards.extend(prepared)
            starts.extend(new_starts)

    def _on_stagger_tick(self):
        """时间轴帧回调：按绝对时钟逐卡插值（行级错峰 + OutQuart 手工计算）。

        帧延迟由单调时钟补偿——每卡按自己的 (start, start+时长) 窗口直接
        算到当前时刻的进度，晚到的帧一次追平、不逐帧累积；淡满的卡片当场
        卸载透明度效果并标记跳过，时间轴尾部逐帧开销随完成数递减。全部
        淡满后停表清态（几何/绘制与旧实现完全一致：稳态零合成开销）。
        """
        fade = self._stagger_fade
        if fade is None:
            self._staggerTimer.stop()
            return
        cards, starts = fade
        elapsed = (time.monotonic() - self._stagger_start) * 1000
        lo = self._fade_min_opacity
        done = True
        for card, st in zip(cards, starts):
            if getattr(card, "_fade_cancelled", False):
                continue
            p = (elapsed - st) / _FADE_DURATION_MS
            if p >= 1.0:
                try:
                    card._fade_cancelled = True
                except RuntimeError:
                    continue   # 卡片已被 Qt 销毁，无需恢复
                self._restore_fade(card)   # 淡满即卸载效果
            elif p > 0.0:
                done = False
                effect = getattr(card, "_fade_effect", None)
                if effect is not None:
                    try:
                        effect.setOpacity(lo + (1.0 - lo) * _out_quart(p))
                    except RuntimeError:
                        pass
            else:
                done = False               # 未到启动点：保持起始透明度
        if done:
            self._staggerTimer.stop()
            self._stagger_fade = None

    def _cancel_stagger_fade(self):
        """中止错峰时间轴：卡片全部恢复原生完全显示（重建/滚动收敛用）。"""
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
        """批量短淡入：单动画逐卡刷同一 opacity（卡片可能已被回收）。"""
        v = float(value)
        for card in cards:
            effect = getattr(card, "_fade_effect", None)
            if effect is not None:
                try:
                    effect.setOpacity(v)
                except RuntimeError:
                    pass

    def _finish_batch_fade(self, anim):
        """批量短淡入结束：卸载全部 effect，回到原生绘制。"""
        if self._batch_fade is None or self._batch_fade[0] is not anim:
            return
        _, cards = self._batch_fade
        self._batch_fade = None
        for card in cards:
            self._restore_fade(card)
        anim.deleteLater()

    def _cancel_batch_fade(self):
        """中止批量短淡入（重建 / 滚动收敛前调用）。"""
        if self._batch_fade is None:
            return
        anim, cards = self._batch_fade
        self._batch_fade = None   # 先置空，防 stop() 触发 finished 重入
        anim.stop()
        for card in cards:
            self._restore_fade(card)
        anim.deleteLater()

    def replay_from_top(self):
        """刷新呈现（当前契约）：滚回列表顶部 + 卡片从第一张起自上而下逐张刷新。

        用户 2026-11-09 明确要求「刷新后列表从顶部开始往下刷新」，取代
        11-06 的「原地同步脉冲」契约。这里复用初次加载的错峰淡入机制
        （``_schedule_fade_in``），但顺序按网格行列、范围限定回顶部后的
        首屏：所有参与卡片同帧挂 opacity=0，再按 16ms 节拍逐张淡入，
        视觉即「从顶部开始往下刷一遍」。只改绘制，不摘挂网格、不改行高。

        空列表没有卡片可淡入，改为让空状态浮层同步脉冲一次，保证「点刷新
        必有反馈」（实测空列表曾因 ``_card_cache`` 为空而完全无反馈）。
        """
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
                cards, stagger=True, budget=max(_FADE_MAX_CARDS, len(cards)),
                min_opacity=_REPLAY_SWEEP_MIN_OPACITY,
            )
        elif self._empty_shown:
            self._pulse_fade_in([self.emptyHint])

    def replay_fade_in(self):
        """非刷新场景的原地反馈：当前可见卡片整屏同步闪一次（只改绘制）。

        「开始解密」等内部扫描会触发重建，但不应把用户视点拉回顶部，
        仍沿用 11-06 的同步脉冲；用户主动 / 自动刷新一律走
        ``replay_from_top()``。占位格没有 widget，自动跳过；几何零位移。
        """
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
        """整屏同步脉冲：所有卡片同时从 _REPLAY_MIN_OPACITY 回到 1.0。

        与 ``_schedule_fade_in`` 的瀑布流刻意分开：不走错峰时间轴、不吃
        40 张预算、不排视口外卡片。整批共用**一个** QVariantAnimation
        逐帧刷全部效果（旧实现每卡一个 QPropertyAnimation，视口几十张即
        几十个动画对象抢事件循环）；结束时统一卸载效果、恢复原生绘制。
        动画登记进 ``_pulse_anim``，由 ``_cancel_fade_in`` 在重建前统一
        收尾，避免动画回调触碰已删除的卡片。
        """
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
        anim.valueChanged.connect(
            lambda v, ps=pairs_ref: self._apply_pulse_frame(ps, v)
        )
        anim.finished.connect(lambda a=anim: self._finish_pulse_fade(a))
        self._pulse_anim = (anim, pairs_ref)
        anim.start()

    def _apply_pulse_frame(self, pairs, value):
        """脉冲帧回调：把当前透明度刷到全部效果（卡片可能已被销毁）。"""
        v = float(value)
        for _card, effect in pairs:
            try:
                effect.setOpacity(v)
            except RuntimeError:
                pass

    def _finish_pulse_fade(self, anim):
        """脉冲结束：卸载全部效果，回到原生绘制。"""
        pulse = self._pulse_anim
        if pulse is None or pulse[0] is not anim:
            return  # 已被 _cancel_fade_in / _cancel_pulse_fade 接管
        self._pulse_anim = None
        for card, _ in pulse[1]:
            self._restore_fade(card)
        anim.deleteLater()

    def _cancel_pulse_fade(self):
        """中止同步脉冲（重建 / 收敛前调用）：恢复原生完全显示。"""
        pulse = self._pulse_anim
        if pulse is None:
            return
        self._pulse_anim = None   # 先置空，防 stop() 触发 finished 重入
        anim, pairs = pulse
        anim.stop()
        for card, _ in pairs:
            self._restore_fade(card)
        anim.deleteLater()

    # ------------------------------------------------------------ 懒加载物化
    def _on_lazy_scroll(self, _value):
        """滚动条移动 → 收敛在途淡入 + 物化视口内占位格（即时页为空操作）。"""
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
        """分帧物化续传入口：清掉排队标记后从断点继续。"""
        self._materialize_queued = False
        self._materialize_visible(stagger, budget)

    def _apply_scroll_anchor(self, item_index: int, cols: int):
        """列数变化后把锚定条目带回视口中心（QScrollArea range 收敛后调用）。"""
        if cols <= 0 or not self._view:
            return
        sb = self.scrollArea.verticalScrollBar()
        stride = _ROW_H + _V_SPACING
        target = int(
            (item_index // cols) * stride
            - self.scrollArea.viewport().height() / 2
        )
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
        """把视口覆盖行（上下各预载 _LAZY_PRELOAD_ROWS 行）的占位格替换为真实卡片。

        未进过视口的条目始终保持占位格——千级文件也只维护几十张真实卡片，
        内存与构建开销都只与可见范围相关。刷新重建期间由
        ``_suppress_materialize_fade`` 关掉入场动画：几何收敛照做，改由
        ``replay_fade_in`` 统一做整屏同步脉冲（避免重建后的卡片又自上而下
        铺开一遍）。标志必须覆盖**全部**物化入口——``_relayout_lazy`` 内部
        也会调用本方法，只改 ``_replace_cards`` 里的显式调用会漏掉它。

        ``budget`` 控制单帧新建卡片预算：``None``（默认）按**自适应滚动预算**
        （``_MATERIALIZE_FRAME_BUDGET_MS / 最近单卡耗时``，下限 1、上限
        ``_MATERIALIZE_MAX_NEW``），高速滚动逐批续传保帧率——慢机上单卡
        9.5ms 时自动降为 1~2 张/帧，缩略图缓存命中变快后自动放宽；显式
        传入不小于视图长度的预算表示**一次填满视口**，用于最大化/还原这类
        静态切换——不留数百毫秒空白（旧实现沿用滚动预算，84 格要分 14 帧
        才补齐，用户即见「切换窗口后卡片卡住不动」）。
        """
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
            budget_left = max(1, min(
                int(_MATERIALIZE_FRAME_BUDGET_MS
                    / max(self._card_build_ema_ms, 0.1)),
                _MATERIALIZE_MAX_NEW,
            ))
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
                    QTimer.singleShot(
                        0, lambda: self._continue_materialize(stagger, budget)
                    )
                break
            if budget_left is not None:
                budget_left -= 1
            self._spacer_at.pop(item, None)
            t_card = time.perf_counter()
            card = self._reuse_card(item)   # 优先复用回收卡片
            if card is None:
                card = self._make_card(item)
            # 采样单卡耗时（复用/新建两条路径都计入：字节缓存命中的解码
            # 约 16ms、纯复用亚毫秒），0.7/0.3 指数平滑避免单次波动让
            # 预算来回跳，供下一帧自适应预算取数。
            self._card_build_ema_ms = (
                (time.perf_counter() - t_card) * 1000 * 0.3
                + self._card_build_ema_ms * 0.7
            )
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
        recycled = (False if self._motionTimer.isActive()
                    else self._recycle_offscreen(first_row, last_row))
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
                    f"dt={(time.perf_counter()-t0)*1000:.1f}ms"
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
            tuple(self._view[vis_first * cols: (vis_last + 1) * cols])
            if vis_last >= vis_first else ()
        )
        if visible_items != self._last_visible_items:
            self._last_visible_items = visible_items
            self._on_visible_items(visible_items)

    def _recycle_offscreen(self, first_row: int, last_row: int) -> bool:
        """把远离视口的真实卡片回收为占位格（懒加载页的算法核心）。

        实测：不回收时滚过千级列表会累积 876 张真实卡片，此后一次
        ``_relayout_lazy`` 耗时 2676ms（近 3 秒假死）；回收后常驻卡片
        稳定在几十张。保留窗口（±_LAZY_KEEP_ROWS 行）刻意大于物化预载
        窗口（±2 行），避免临界处小幅来回滚动反复建卡 / 拆卡。
        """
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
            self._park_card(card)          # 隐藏入池，不销毁
            self._spacer_at[item] = sp
            recycled = True
        return recycled

    # ------------------------------------------------------------ 卡片管理
    def pending_items(self) -> list:
        """渐进填充中尚未建卡的在途条目（供子类做去重时合并，避免访问内部状态）。"""
        return list(self._pending_paths)

    def _add_cards(self, cards, relayout: bool = True):
        """追加一批已构建好的卡片。"""
        if not cards:
            return
        self._cards.extend(cards)
        # 追加是一次独立的呈现事件：重置入场预算，让新增卡片同样淡入
        self._fade_scheduled = 0
        self._schedule_fade_in(cards)
        if relayout:
            self._relayout()

    def _replace_cards(self, paths, progressive: bool = False,
                       refresh: bool = False):
        """用一组条目重建卡片列表（``progressive=True`` 时分批渐进填充）。

        条目内容对基类不透明：直接传给子类 ``_make_card``——可以是路径
        字符串，也可以是携带预取元数据的元组（避免建卡时再访问磁盘）。
        ``refresh=True`` 表示由「刷新」触发：重建后回到列表顶部并自上而下
        逐张刷新（当前呈现契约）；内部扫描触发的重建保持原视点与原地反馈。
        """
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
        """渐进重建收尾：一次性恢复绘制，可选让可见区整屏闪一次。

        集中处理是为了让「正常完成」「空列表早退」「连点刷新收尾」三条
        路径都能可靠解冻——任何一条漏掉都会把页面永久留在不绘制状态。
        """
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
        """时间片分批建卡：单帧构建满 _FILL_BUDGET_MS 毫秒即让出事件循环。

        页面先出、卡片渐进填充不假死；时间切片让每帧开销可控且稳定，
        填充期间滚动 / 悬停等交互不掉帧。
        """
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
                self.scrollArea.verticalScrollBar().setValue(
                    0 if self._fill_refresh else restore
                )
            # 一次性解冻：刷新由 replay_from_top() 呈现「回顶部 + 自上而下
            # 逐张刷新」；内部重建保持原视点并原地同步闪一次
            self._unfreeze_fill()

    def _remove_cards(self, cards):
        """批量移除卡片并重排一次。"""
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
        """移除单个卡片并重排。"""
        self._remove_cards([card])

    def _clear_cards(self):
        """清空全部卡片并重排（逐卡触发 ``_on_card_removed`` 联动钩子）。"""
        self._remove_cards(list(self._cards))

    # ------------------------------------------------------------ 空状态浮层
    def _set_empty_visible(self, visible: bool):
        """显示/隐藏空状态提示浮层（显示前同步几何并置顶）。

        渐进填充进行中强制隐藏：页面刚打开、首批卡片尚未建完时，
        会短暂出现"0 个文件"的假象，闪现居中空提示后又消失。
        """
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
