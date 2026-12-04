"\u5df2\u89e3\u5bc6\u6587\u4ef6\u9875\u9762 \u2014\u2014 \u5361\u7247\u7f51\u683c\u5c55\u793a\u8f93\u51fa\u76ee\u5f55\u4e2d\u7684\u97f3\u4e50\u6587\u4ef6\u3002\n\n\u6309\u6765\u6e90\u6253\u6807\u7b7e\uff1a\u7531\u672c\u5de5\u5177\u4ece\u52a0\u5bc6\u8f93\u5165\u89e3\u5bc6\u4ea7\u751f \u2192 \u300c\u5df2\u89e3\u5bc6\u300d\uff08\u7eff\uff09\uff1b\u8f93\u51fa\u76ee\u5f55\u539f\u672c\u5c31\u6709\u3001\n\u4e0d\u5bf9\u5e94\u4efb\u4f55\u52a0\u5bc6\u8f93\u5165 \u2192 \u300c\u5df2\u6dfb\u52a0\u300d\uff08\u9ec4\uff09\u3002\u53ea\u626b\u63cf\u5e38\u89c1\u97f3\u4e50\u6587\u4ef6\u7c7b\u578b\u3002\n\u652f\u6301\uff1a\u9876\u90e8\u5206\u7c7b\u4e0b\u62c9\u6846\uff08\u5168\u90e8/\u5df2\u89e3\u5bc6/\u5df2\u6dfb\u52a0/\u6b4c\u624b\u540d/\u4e13\u8f91\u540d\uff09\u4e0e\u641c\u7d22\u680f\u8fc7\u6ee4\u3001\n\u53f3\u952e\u5361\u7247\u67e5\u770b\u4fe1\u606f / \u64ad\u653e\u97f3\u4e50 / \u6253\u5f00\u8def\u5f84 / \u5220\u9664\u6587\u4ef6\uff08\u5220\u9664\u5e26\u786e\u8ba4\uff09\u3001\n\u5237\u65b0 / \u6253\u5f00\u76ee\u5f55\u3002\u300c\u6253\u5f00\u8def\u5f84\u300d\u5728\u6587\u4ef6\u7ba1\u7406\u5668\u4e2d\u6253\u5f00\u6587\u4ef6\u6240\u5728\u76ee\u5f55\u5e76**\u81ea\u52a8\n\u9009\u4e2d\u8be5\u6587\u4ef6**\uff08Windows ``explorer /select``\uff09\uff0c\u4fbf\u4e8e\u7acb\u5373\u770b\u5230\u843d\u76d8\u4f4d\u7f6e\u3002\n\u300c\u4fdd\u5b58\u5c01\u9762\u300d\u5165\u53e3\u5728**\u67e5\u770b\u4fe1\u606f\u5bf9\u8bdd\u6846\u5e95\u90e8\u53f3\u4fa7**\uff082026-11-23 \u8d77\u53f3\u952e\u83dc\u5355\u4e0d\u518d\n\u63d0\u4f9b\uff09\uff1a\u4e00\u952e\u5bfc\u51fa\u5230**\u97f3\u4e50\u6587\u4ef6\u540c\u76ee\u5f55**\uff0c\u4e0d\u5f39\u4fdd\u5b58\u5bf9\u8bdd\u6846\uff1b\u76ee\u6807\u56fa\u5b9a\u4e3a\u540c\u76ee\u5f55\n\u540c\u540d ``.png``\uff0c\u91cd\u590d\u4fdd\u5b58\u76f4\u63a5\u8986\u76d6\u3001\u4e0d\u52a0\u5e8f\u53f7\u3002\u4fdd\u5b58\u6210\u529f\u8d70 ``toast_requested``\n\u7684\u9ed8\u8ba4\u6210\u529f\u63d0\u793a\uff08\u65e0\u300c\u67e5\u770b\u300d\u6309\u94ae\uff09\u3002\u300c\u6b4c\u624b\u540d\u300d\u300c\u4e13\u8f91\u540d\u300d\u4e3a\u5f52\u7c7b\u6392\u5e8f\uff08\u540c\u503c\n\u76f8\u90bb\u3001\u65e0\u4fe1\u606f\u6392\u672b\u5c3e\uff09\uff0c\u6807\u7b7e\u7ecf\u5185\u7f6e ffmpeg \u540e\u53f0\u6279\u91cf\u63a2\u6d4b\u5e76\u7f13\u5b58\u3002\n"

import os
import queue
from collections import deque

from PySide6.QtCore import QRunnable, Qt, QThreadPool, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QApplication
from qfluentwidgets import (
    Action,
    CaptionLabel,
    ComboBox,
    FluentIcon,
    MessageBox,
    RoundMenu,
    SearchLineEdit,
    ToolTipFilter,
    ToolTipPosition,
    TransparentPushButton,
    qconfig,
)

from ..common.config import cfg
from ..common.cover_loader import (
    CoverCache,
    cover_bytes_to_png,
    extract_cover_bytes,
)
from ..common.decrypt_scanner import build_input_basenames, output_source_label
from ..common.i18n import translate_ui
from ..common.logger import logger
from ..common.media_info import guess_artist_from_name, probe_audio_info, probe_media
from ..common.signal_bus import signalBus
from ..common.utils import format_size, is_music_file, open_file_location
from ..components.cover_thumb_cache import CoverThumbCache
from ..components.file_info_dialog import FileInfoDialog
from ..components.grid_card_container import GridCardContainer
from ..components.task_card import TaskCard

# 搜索输入防抖（毫秒）：逐字符触发全量铺格实测 6 字符 526ms，合并后只重排一次
_SEARCH_DEBOUNCE_MS = 120
# 视口宽度下限：低于此值视为「尚未获得真实尺寸」（未布局时 QScrollArea
# 视口为默认 100×30）。此时若扫描已完成，不能按错误尺寸建卡——暂存结果，
# 等布局稳定（showEvent / viewport Resize）后再应用，避免首次进入布局错乱。
_MIN_LAYOUT_VP_W = 120
# 媒体探测同时在途上限：ffmpeg 是 CPU/IO 密集进程，不能占满全局线程。
# 探测任务**不再一次性全量塞进线程池**（QThreadPool 队列是 FIFO，会让
# 当前屏幕的封面排在几千个文件之后），改由主线程按「当前视口可见优先」
# 的双队列按需喂入，见 _ensure_media / _pump_media。
_MEDIA_MAX_THREADS = 2
# 页面切换动画期间暂缓提交媒体探测（毫秒）：动画约 300ms，主线程正在做
# 整窗重绘，此时起 ffmpeg 子进程会争 CPU/IO（实测最慢帧 147ms → 59ms）。
# 队列只攒不丢，动画收尾后按「可见优先」恢复喂入，封面晚约 0.2s 出现。
_MEDIA_RESUME_MS = 240
# 首次切页的首扫延迟（毫秒）：与 _MEDIA_RESUME_MS 同思路——切屏 pop-in
# 动画约 300ms，旧实现切页瞬间（singleShot(0)）就启动「扫描→铺格→物化」，
# 主线程建卡工作直接撞进动画帧窗口（P1：切屏掉帧主因）。延后到动画收尾
# 后再扫，页面滑入时占位格几何已就绪（由布局保证），动画结束后卡片以
# 瀑布流入场，观感是「页先稳稳停住、内容随即铺开」。若用户在延迟期内
# 又切走，扫描在隐藏页照常完成，应用路径已有可见性/视口守卫兜底。
_FIRST_SCAN_DELAY_MS = 320
# 空状态提示：与任务管理页同一套表情卡片样式，文案按本页动作调整
_EMPTY_HINT = "No decrypted files yet. Click Refresh list, or set the output folder in Settings"


def _cover_path(music_path: str) -> str:
    '\u5c01\u9762\u5bfc\u51fa\u76ee\u6807\uff1a\u97f3\u4e50\u6587\u4ef6\u540c\u76ee\u5f55\u3001\u540c\u540d ``.png``\uff08\u7eaf\u51fd\u6570\uff09\u3002\n\n    \u56fa\u5b9a\u6587\u4ef6\u540d\uff0c**\u4e0d\u52a0 ``_2/_3`` \u5e8f\u53f7**\uff1b\u91cd\u590d\u4fdd\u5b58\u7531 ``_save_cover`` \u4ee5\n    ``"wb"`` \u76f4\u63a5\u8986\u76d6\u540c\u540d\u6587\u4ef6\uff08\u7528\u6237 2026-11-23 \u660e\u786e\u5708\u5b9a\uff09\u3002\u8fd9\u91cc\u4e0d\u505a\n    ``os.path.exists`` \u9884\u68c0\uff1a\u8986\u76d6\u5199\u672c\u8eab\u5c31\u662f\u4e00\u6b21\u5199\u5165\u5c1d\u8bd5\uff0c\u5148\u67e5\u518d\u5199\u53ea\u4f1a\u5f15\u5165\n    TOCTOU \u7ade\u6001\uff0c\u80fd\u5426\u5199\u5165\u4ea4\u7ed9 ``open()`` \u7684 OSError \u5206\u652f\u7edf\u4e00\u53cd\u9988\u3002\n'
    return os.path.splitext(music_path)[0] + ".png"


def _scan_output(out_dir: str, input_dir: str):
    "\u626b\u63cf\u8f93\u51fa\u76ee\u5f55\u97f3\u4e50\u6587\u4ef6\uff08\u542b stat \u5143\u6570\u636e\uff09\u4e0e\u8f93\u5165\u57fa\u540d\u96c6\u5408\uff08\u7eaf\u51fd\u6570\uff0c\u53ef\u5728\u540e\u53f0\u7ebf\u7a0b\u6267\u884c\uff09\u3002\n\n    \u8fd4\u56de ``(items, input_basenames, empty_msg, scan_error)``\uff1aitems \u4e3a\n    ``(path, size, mtime)`` \u5143\u7ec4\u5217\u8868\uff0c\u6309\u4fee\u6539\u65f6\u95f4\u5012\u5e8f\u2014\u2014stat \u7ed3\u679c\u968f\u626b\u63cf\n    \u4e00\u6b21\u53d6\u9f50\uff0c\u5efa\u5361\u65f6\u4e0d\u518d\u9010\u5361\u8bbf\u95ee\u78c1\u76d8\uff08scandir \u5355\u7cfb\u7edf\u8c03\u7528\u53d6 is_file + stat\uff09\u3002\n    ``scan_error`` \u4e3a True \u8868\u793a\u76ee\u5f55\u8bfb\u53d6\u5931\u8d25\uff08\u6743\u9650 / \u6389\u7ebf\uff09\uff0c\u8c03\u7528\u65b9\u5e94\u4fdd\u7559\n    \u65e7\u5217\u8868\uff0c\u800c\u4e0d\u662f\u628a\u5df2\u6709\u5361\u7247\u6e05\u7a7a\u540e\u8bef\u62a5\u300c\u6682\u65e0\u97f3\u4e50\u6587\u4ef6\u300d\u3002\n"
    input_basenames = build_input_basenames(input_dir)
    items = []
    if not out_dir:
        return items, input_basenames, translate_ui(_EMPTY_HINT), False
    if not os.path.isdir(out_dir):
        return items, input_basenames, translate_ui("Output folder does not exist"), False
    try:
        with os.scandir(out_dir) as it:
            for entry in it:
                try:
                    if entry.is_file() and is_music_file(entry.path):
                        st = entry.stat()
                        items.append((entry.path, st.st_size, st.st_mtime))
                except OSError:
                    continue
    except OSError:
        return (
            [],
            input_basenames,
            translate_ui(
                "Cannot read the output folder. Check the path or permissions (previous list kept)."
            ),
            True,
        )
    items.sort(key=lambda t: t[2], reverse=True)
    return items, input_basenames, translate_ui(_EMPTY_HINT), False


class _ScanRunnable(QRunnable):
    "\u540e\u53f0\u626b\u63cf\u4efb\u52a1\uff1a\u7ed3\u679c\u5199\u5165\u7ebf\u7a0b\u5b89\u5168\u961f\u5217\uff0c\u518d\u53d1\u65e0\u53c2\u901a\u77e5\u8ba9\u4e3b\u7ebf\u7a0b\u53d6\u4ef6\u3002\n\n    \u539f\u5b9e\u73b0\u7531 QRunnable \u76f4\u63a5\u6301\u6709 ``Signal(object)`` \u5e76\u8de8\u7ebf\u7a0b emit \u4e00\u4e2a\n    payload \u5143\u7ec4\uff0c\u6253\u5305\u8fd0\u884c\u65f6\u8be5 SignalInstance \u4f1a\u9000\u5316\u4e3a\u300c0 \u53c2\u7b7e\u540d\u300d\u5e76\u629b\n    ``TypeError: only accepts 0 argument(s), 1 given!``\uff0c\u9875\u9762\u6c38\u4e45\u505c\u5728\u65e7\u5217\u8868\u3002\n    \u6539\u4e3a\u6570\u636e\u8d70 ``queue.SimpleQueue``\uff08\u7eaf Python\u3001\u7ebf\u7a0b\u5b89\u5168\uff09\uff0c\u4fe1\u53f7\u53ea\u8868\u8fbe\n    \u300c\u6709\u7ed3\u679c\u5230\u8fbe\u300d\u2014\u2014\u4e0d\u518d\u4f9d\u8d56 Qt \u5bf9 Python \u5bf9\u8c61\u53c2\u6570\u7684\u8de8\u7ebf\u7a0b\u5c01\u9001\u3002\n"

    def __init__(
        self, out_dir: str, input_dir: str, gen: int, results: "queue.SimpleQueue", notify
    ):
        super().__init__()
        self._out_dir = out_dir
        self._input_dir = input_dir
        self._gen = gen
        self._results = results
        self._notify = notify

    def run(self):
        try:
            items, input_basenames, empty_msg, scan_error = _scan_output(
                self._out_dir, self._input_dir
            )
        except Exception as exc:  # noqa: BLE001
            # 扫描本身异常也要回包，否则页面会永久停在旧状态 / 「检测中」
            logger.warning(translate_ui("Output folder scan failed: %1").replace("%1", str(exc)))
            items, input_basenames, empty_msg, scan_error = (
                [],
                set(),
                translate_ui("Error scanning the output folder"),
                True,
            )
        # 先入队再通知：主线程收到通知时结果一定已可见
        self._results.put((self._gen, items, input_basenames, empty_msg, scan_error))
        try:
            self._notify.emit()
        except Exception as exc:  # noqa: BLE001
            # 退出竞态（Signal source deleted）或运行时信号异常都不得让
            # QRunnable::run() 抛出，否则 PySide 会打印整段 override traceback
            logger.debug(
                translate_ui("Output directory scan notification failed: generation %1, %2")
                .replace("%1", str(self._gen))
                .replace("%2", str(exc))
            )


class _MediaRunnable(QRunnable):
    "\u540e\u53f0\u4e00\u6b21\u63a2\u6d4b\u5355\u6587\u4ef6\u5c01\u9762 + \u5b8c\u6574\u6807\u7b7e\uff1a\u7ed3\u679c\u5165\u961f\uff0c\u65e0\u53c2\u4fe1\u53f7\u901a\u77e5\u4e3b\u7ebf\u7a0b\u3002\n\n    \u5c01\u9762\u4e0e\u5143\u6570\u636e\u539f\u672c\u5404\u8d77\u4e00\u4e2a ffmpeg \u8fdb\u7a0b\uff08\u540c\u4e00\u6587\u4ef6\u8bfb\u4e24\u904d\uff09\uff1b``probe_media``\n    \u7528\u4e00\u6b21\u8c03\u7528\u540c\u65f6\u62ff stdout \u5c01\u9762 PNG + stderr \u5143\u6570\u636e\uff0c\u8fdb\u7a0b\u6570\u51cf\u534a\u3002\u6570\u636e\u4ecd\u8d70\n    ``queue.SimpleQueue``\uff0c\u4fe1\u53f7\u53ea\u8868\u8fbe\u5230\u8fbe\u2014\u2014\u907f\u5f00\u8de8\u7ebf\u7a0b emit Python \u5bf9\u8c61\u7684\u5751\u3002\n    \u65e0\u5185\u5d4c\u6b4c\u624b\u6807\u7b7e\u65f6\u56de\u9000\u6309\u6587\u4ef6\u540d\u300c\u6b4c\u540d - \u6b4c\u624b\u300d\u89e3\u6790\uff08\u7f51\u7edc\u4e0b\u8f7d\u5e38\u89c1\u683c\u5f0f\uff09\u3002\n"

    def __init__(self, item, results: "queue.SimpleQueue", notify):
        super().__init__()
        self._item = item
        self._results = results
        self._notify = notify

    def run(self):
        cover = None
        info = {}
        tags = {"artist": "", "album": ""}
        try:
            cover, info = probe_media(cfg.ffmpeg_path.value, self._item[0])
            artist = (info.get("artist") or "").strip()
            album = (info.get("album") or "").strip()
            if not artist:
                artist = guess_artist_from_name(self._item[0])
            tags = {"artist": artist, "album": album}
        except Exception as exc:  # noqa: BLE001
            logger.debug(
                translate_ui("Media probe exception: %1 (%2)")
                .replace("%1", str(self._item[0]))
                .replace("%2", str(exc))
            )
        self._results.put((self._item, cover, tags, info))
        try:
            self._notify.emit()
        except Exception as exc:  # noqa: BLE001
            logger.debug(
                translate_ui("Media-ready notification failed: %1").replace("%1", str(exc))
            )


class DecryptedInterface(GridCardContainer):
    "\u5df2\u89e3\u5bc6\u6587\u4ef6\u7ba1\u7406\u9875\u9762\uff08\u56fa\u5b9a\u5de5\u5177\u680f + \u6eda\u52a8\u5361\u7247\u7f51\u683c\uff09\u3002\n\n    \u61d2\u52a0\u8f7d\u9875\uff1a\u8f93\u51fa\u76ee\u5f55\u53ef\u80fd\u79ef\u7d2f\u5343\u7ea7\u6587\u4ef6\uff0c\u5168\u90e8\u9884\u5efa\u5361\u7247\u4f1a\u62d6\u6162\u9996\u5c4f\u4e0e\u6eda\u52a8\u2014\u2014\n    \u6539\u4e3a\u5360\u4f4d\u683c + \u89c6\u53e3\u5185\u6309\u9700\u7269\u5316\uff0c\u771f\u5b9e\u5361\u7247\u6570\u91cf\u59cb\u7ec8\u4e0e\u53ef\u89c1\u8303\u56f4\u76f8\u5f53\u3002\n"

    # 懒加载开关：仅创建视口内可见卡片
    lazy_fill = True

    # 后台扫描完成通知（后台线程 emit，自动队列连接回主线程）。
    # 无参：payload 从 _scan_results 队列取，避免跨线程封送 Python 对象
    scanDone = Signal()
    # 媒体探测完成通知（无参，payload 走 _media_results 队列）
    # 封面 + 标签一次 ffmpeg 调用搞定，两处回填共用同一批结果
    mediaDone = Signal()

    def __init__(self, parent=None):
        super().__init__("DecryptedInterface", parent)
        self._filter = ""
        self._empty_msg = translate_ui(_EMPTY_HINT)
        self._input_basenames = set()  # 输入目录加密文件基名集合（建卡时判定来源）
        self._scan_gen = 0  # 扫描代次号：丢弃过期结果（连点刷新时旧扫描作废）
        self._scan_results = queue.SimpleQueue()  # 后台扫描结果（线程安全）
        self._sources = {}  # 条目 → 来源标签缓存（纯字符串计算，懒求解）
        self._refresh_mode = False  # 本次扫描是否由「刷新」触发（决定呈现契约）
        # 媒体探测统一状态：一次 ffmpeg 同时产出封面 + 标签，共用结果队列/在途集合
        self._cover_cache = CoverCache()  # 原始 PNG 字节 LRU（按 (路径,mtime) 失效）
        # 已显示封面的 44×44 圆角缩略图 LRU：命中即直接 setPixmap，跳过解码裁剪。
        # 两级缓存分工：字节缓存挡住重复 ffmpeg，缩略图缓存挡住重复 QImage 解码。
        self._cover_thumbs = CoverThumbCache()
        # 「标签已探测、但封面缓存被淘汰」而需要重新取封面的条目集合：
        # _ensure_media 默认按 _tags 判重，这个集合让封面重载任务不被误判为已完成。
        self._cover_recheck = set()
        self._tags = {}  # item → {'artist','album'}（含空串，避免重复探测）
        self._media_info = {}  # item → 完整 info（供「查看信息」复用，免重复起进程）
        self._media_results = queue.SimpleQueue()
        self._media_pool = QThreadPool(self)  # 专用：密集探测不占满全局线程
        self._media_pool.setMaxThreadCount(_MEDIA_MAX_THREADS)
        self._media_paused = False  # 切换动画 / 页面隐藏期间暂停提交 ffmpeg
        # 探测调度：两条队列 + 三组状态，让「当前屏幕可见」的封面不必等
        # 整份列表按序跑完。一次性 start() 千级文件时，可见项在 FIFO 队列
        # 里永远排在队尾，屏幕上会长时间停留在占位图。
        self._media_urgent = deque()  # 视口可见项：appendleft → 队首最优先
        self._media_normal = deque()  # 全量补探测（归类排序需要所有标签）
        self._media_queued = set()  # 仍在队列中、尚未提交
        self._media_urgent_set = set()  # 已在 urgent（防止重复提权）
        self._media_inflight = set()  # 已提交、结果未回填（不可抢占）
        self._name_lower = {}  # path → basename.lower()（搜索缓存）
        # 搜索防抖：连续输入合并成一次重排
        self._searchTimer = QTimer(self)
        self._searchTimer.setSingleShot(True)
        self._searchTimer.setInterval(_SEARCH_DEBOUNCE_MS)
        self._searchTimer.timeout.connect(self._apply_search)
        self._tag_relayoutTimer = QTimer(self)  # 归类回填后防抖重排（批量归类）
        self._tag_relayoutTimer.setSingleShot(True)
        self._tag_relayoutTimer.setInterval(120)
        self._tag_relayoutTimer.timeout.connect(self._relayout)

        # 工具栏：计数 + 文件总大小 + 搜索 + 分类下拉 + 刷新 / 打开目录
        self.countLabel = CaptionLabel(self.tr("0 music files"), self)
        self.sizeLabel = CaptionLabel("", self)
        self.searchEdit = SearchLineEdit(self)
        self.searchEdit.setPlaceholderText(self.tr("Search music files"))
        self.searchEdit.setFixedWidth(240)
        # 分类下拉框：全部 / 已解密 / 已添加 / 歌手名 / 专辑名（后两项为归类排序）
        self.filterCombo = ComboBox(self)
        # 显示文案会被翻译，筛选逻辑一律用 userData 里的中文键，避免英文化后失效
        for text, key in (
            (self.tr("All"), "all"),
            (self.tr("Decrypted"), "decrypted"),
            (self.tr("Added"), "added"),
            (self.tr("Artist name"), "artist"),
            (self.tr("Album name"), "album"),
        ):
            self.filterCombo.addItem(text, userData=key)
        self.filterCombo.setFixedWidth(112)
        self.btnRefresh = TransparentPushButton(FluentIcon.SYNC, self.tr("Refresh list"), self)
        self.btnOpenDir = TransparentPushButton(FluentIcon.FOLDER, self.tr("Open folder"), self)

        self.toolbarLayout.addWidget(self.countLabel)
        self.toolbarLayout.addWidget(self.sizeLabel)
        self.toolbarLayout.addStretch(1)
        self.toolbarLayout.addWidget(self.searchEdit)
        self.toolbarLayout.addWidget(self.filterCombo)
        self.toolbarLayout.addWidget(self.btnRefresh)
        self.toolbarLayout.addWidget(self.btnOpenDir)

        # 工具栏按钮提示：Fluent ToolTip（与任务页一致，进入 300ms 显示）
        self._buttonTips = []
        for btn, tip in (
            (
                self.btnRefresh,
                self.tr(
                    "<b>Refresh list</b><br/>Rescan the output folder and update the file list"
                ),
            ),
            (
                self.btnOpenDir,
                self.tr("<b>Open folder</b><br/>Open the output folder in File Explorer"),
            ),
        ):
            btn.setToolTip(tip)
            btn.setToolTipDuration(-1)  # 鼠标移开才隐藏
            tip_filter = ToolTipFilter(btn, showDelay=300, position=ToolTipPosition.TOP)
            btn.installEventFilter(tip_filter)
            self._buttonTips.append(tip_filter)

        # 信号连接
        self.btnRefresh.clicked.connect(self.refresh)
        self.btnOpenDir.clicked.connect(self._open_output_dir)
        self.searchEdit.textChanged.connect(self._on_search)
        self.filterCombo.currentIndexChanged.connect(self._on_filter_changed)
        self.scanDone.connect(self._on_scan_done)
        self.mediaDone.connect(self._on_media_done)
        # 主题 / 强调色切换 → 重绘仍显示占位图的封面（真实封面不受影响）
        qconfig.themeChanged.connect(self._on_theme_changed_for_cover)
        qconfig.themeColorChanged.connect(self._on_theme_changed_for_cover)
        # 输出目录变更 / 一批解密结束 → 后台扫描刷新已解密列表
        signalBus.paths_changed.connect(self.refresh)
        signalBus.conversion_finished.connect(lambda *_: self.refresh())

        # 不在构造时建卡：本页不在首页，首次切进来再分批渐进填充——
        # 启动阶段省掉这数百张卡的构建；期间 paths_changed 触发的 refresh 会
        # 同步建卡并置位 _filled_once，避免首次显示时重复劳动
        self._filled_once = False
        # 首次填充完成前抑制空提示（防止"0 个文件"假象闪现在页面中部）
        self._filling = True
        # 视口未稳定时暂存的扫描结果：首次进入若后台扫描在布局完成前结束，
        # 先缓存，等 showEvent / viewport Resize 布局稳定后再应用。
        self._pending_scan_payload = None

    def showEvent(self, e):
        super().showEvent(e)
        self._pause_media_during_transition()
        # 布局稳定后补用被暂存的扫描结果（首次进入兜底）
        self._flush_pending_scan()
        if not self._filled_once:
            self._filled_once = True
            self._refresh_mode = False
            # 首扫延后到切屏动画收尾（见 _FIRST_SCAN_DELAY_MS）：扫描→铺格
            # →物化都是主线程工作，撞进 300ms pop-in 动画窗口就是切屏掉帧。
            QTimer.singleShot(_FIRST_SCAN_DELAY_MS, self._start_scan)

    def hideEvent(self, e):
        # 页面看不见了就不再喂新任务；在途 ffmpeg 跑完结果仍会入队，
        # 下次显示时由 showEvent 统一恢复，不丢任务也不做无用 IO。
        self._media_paused = True
        super().hideEvent(e)

    def _pause_media_during_transition(self):
        "\u5207\u5165\u672c\u9875\u65f6\u6682\u7f13\u5a92\u4f53\u63a2\u6d4b\uff0c\u7b49\u5207\u6362\u52a8\u753b\u6536\u5c3e\u518d\u63d0\u4ea4 ffmpeg\u3002"
        self._media_paused = True
        QTimer.singleShot(_MEDIA_RESUME_MS, self._resume_media)

    def _resume_media(self):
        if not self.isVisible():
            return  # 期间又切走了：保持 paused，等下一次 showEvent 恢复
        self._media_paused = False
        self._pump_media()

    # ------------------------------------------------------------ 基类钩子
    def _make_card(self, item) -> TaskCard:
        "\u6784\u5efa\u5355\u5f20\u6587\u4ef6\u5361\u7247\uff08\u9884\u53d6\u5143\u6570\u636e + \u6765\u6e90\u5fbd\u7ae0\uff0c\u4e0d\u56de\u9000\u8bbf\u95ee\u78c1\u76d8\uff09\u3002\n\n        \u5c01\u9762\u4ec5\u5728\u7269\u5316\uff08\u8fdb\u5165\u89c6\u53e3\uff09\u65f6\u6309\u9700\u53d6\uff1a\u547d\u4e2d\u7f13\u5b58\u76f4\u63a5\u8bbe\u56fe\uff0c\u672a\u547d\u4e2d\u5219\u63d0\u4ea4\n        \u540e\u53f0 ffmpeg \u8bfb\u53d6\uff1b\u5361\u7247\u5148\u663e\u793a\u4e3b\u9898\u8272\u5360\u4f4d\u56fe\uff0c\u8bfb\u53d6\u5b8c\u6210\u518d\u56de\u586b\u3002\n"
        path, size, mtime = item
        label = self._item_source(item)
        card = TaskCard(
            path,
            self,
            meta=(size, mtime),
            badge=(self._source_display(label), "success" if label == "decrypted" else "warning"),
            cover=True,
        )
        card._source = label
        # 右键菜单：查看信息 / 播放音乐 / 打开路径 / 删除（保存封面已移到信息对话框内）
        card.setContextMenuPolicy(Qt.CustomContextMenu)
        card.customContextMenuRequested.connect(lambda pos, c=card: self._show_card_menu(c, pos))
        self._apply_cover(item, card)
        return card

    # ------------------------------------------------------------ 卡片复用（滚动流畅性）
    def _park_card(self, card):
        "\u56de\u6536\uff1a\u9690\u85cf\u5165\u6c60\u3001\u4e0d\u9500\u6bc1\uff08\u7701\u53bb\u6eda\u52a8\u65f6 Fluent \u63a7\u4ef6\u53cd\u590d\u91cd\u5efa\uff09\u3002"
        card.hide()
        if len(self._card_pool) < self.card_pool_max:
            self._card_pool.append(card)
        else:
            card.deleteLater()

    def _reuse_card(self, item):
        "\u4ece\u6c60\u53d6\u4e00\u5f20\u5361\u7247\u91cd\u65b0\u7ed1\u5b9a\u6761\u76ee\uff1b\u547d\u4e2d\u5373\u7701\u6389\u7ea6 3.5ms \u7684\u63a7\u4ef6\u6784\u5efa\u3002\n\n        \u5b9e\u6d4b\u6eda\u5b8c\u5343\u7ea7\u5217\u8868\u539f\u672c\u89e6\u53d1 956 \u6b21 ``_make_card``\uff08\u7d2f\u8ba1\u7ea6 3.3s\uff09\uff0c\n        \u590d\u7528\u540e\u53ea\u6709\u9996\u6b21\u8fdb\u5165\u89c6\u53e3\u7684\u6761\u76ee\u9700\u8981\u771f\u6b63\u5efa\u5361\u3002\u53f3\u952e\u83dc\u5355\u8fde\u63a5\u7ed1\u5b9a\u5728\n        \u5361\u7247\u5bf9\u8c61\u4e0a\uff08``c=card`` \u9ed8\u8ba4\u53c2\u6570\uff09\uff0c\u590d\u7528\u65f6\u65e0\u9700\u91cd\u8fde\u4e5f\u4e0d\u4f1a\u91cd\u590d\u8fde\u3002\n"
        if not self._card_pool:
            return None
        card = self._card_pool.pop()
        path, size, mtime = item
        label = self._item_source(item)
        card.file_path = path
        card._lazy_item = item
        card._source = label
        card.nameLabel.set_hovered(False)  # 清掉上一文件的悬停滚动状态
        card.nameLabel.setText(os.path.basename(path))
        card.update_meta(size, mtime)
        card.set_badge(
            self._source_display(label), "success" if label == "decrypted" else "warning"
        )
        # 不再无条件清占位图：缩略图缓存命中时 _apply_cover 会直接贴真实封面，
        # 中间那次占位图重绘纯属浪费（40 张约 18ms）。确实未命中时由
        # _apply_cover 清掉上一文件残留的封面，语义不变。
        self._apply_cover(item, card)
        return card

    # ------------------------------------------------------------ 媒体探测（封面 + 标签一次完成）
    def _apply_cover(self, item, card: TaskCard):
        "\u4e09\u7ea7\u7f13\u5b58\uff1a\u7f29\u7565\u56fe \u2192 \u5b57\u8282 \u2192 ffmpeg\uff0c\u5df2\u663e\u793a\u8fc7\u7684\u5c01\u9762\u96f6\u89e3\u7801\u300c\u79d2\u52a0\u8f7d\u300d\u3002\n\n        1) 44\u00d744 \u7f29\u7565\u56fe\u547d\u4e2d\uff1a\u76f4\u63a5 setPixmap\uff0c\u5b9e\u6d4b 40 \u5f20\u4ec5 0.17ms\uff1b\n        2) \u539f\u59cb\u5b57\u8282\u547d\u4e2d\uff1a\u89e3\u7801\u88c1\u526a\u4e00\u6b21\uff08\u771f\u5b9e\u5c01\u9762\u7ea6 16ms\uff09\uff0c\u7ed3\u679c\u5199\u56de\u7f29\u7565\u56fe\u7f13\u5b58\uff1b\n        3) \u4e24\u7ea7\u90fd\u672a\u547d\u4e2d\uff1a\u6e05\u6389\u590d\u7528\u5361\u7247\u4e0a\u7684\u65e7\u5c01\u9762\uff0c\u767b\u8bb0 ffmpeg \u63a2\u6d4b\uff08\u7ea6 254ms\uff09\u3002\n"
        path, _size, mtime = item
        thumb = self._cover_thumbs.get(path, mtime)
        if thumb is not CoverThumbCache.MISS:
            card.set_cover_pixmap(thumb)  # None 表示确认无封面，走占位图
            return
        cached = self._cover_cache.get(path, mtime)
        if cached is not CoverCache.MISS:
            pixmap = card.set_cover(cached)  # 唯一一次解码，None 也走占位图
            self._cover_thumbs.put(path, mtime, pixmap)
            return
        # 卡片可能刚被复用，左侧位还留着上一首歌的封面 → 清成占位图。
        # 新建卡片本来就是占位图，跳过这次重绘。
        if card._has_real_cover:
            card.set_cover_pixmap(None)
        # 物化范围含上下预载行，这里只按普通优先级登记；真正「屏幕上可见」
        # 的条目由 _on_visible_items / _prioritize_visible_items 提权。
        # for_cover=True：字节缓存若已被 LRU 淘汰，即使标签早已探测过也必须
        # 重新登记，否则封面会永久停在占位图（旧实现按 _tags 判重的缺陷）。
        self._ensure_media(item, for_cover=True)

    # ------------------------------------------------------------ 基类钩子：当前屏幕优先
    def _on_visible_items(self, items):
        "\u89c6\u53e3\u53ef\u89c1\u6761\u76ee\u53d8\u5316 \u2192 \u628a\u5b83\u4eec\u7684\u5c01\u9762\u63a2\u6d4b\u63d2\u5230\u961f\u5217\u6700\u524d\u3002\n\n        ``items`` \u662f\u7f51\u683c\u81ea\u4e0a\u800c\u4e0b\u7684\u5c55\u793a\u987a\u5e8f\uff1b\u7528 reversed + appendleft \u8ba9\n        \u6700\u4e0a\u65b9\u7684\u5361\u7247\u6392\u5728 urgent \u961f\u9996\uff0c\u5c4f\u5e55\u5185\u4ecd\u81ea\u4e0a\u800c\u4e0b\u51fa\u56fe\u3002\u5df2\u5728\u8fd0\u884c\u7684\n        \u4efb\u52a1\u65e0\u6cd5\u62a2\u5360\u4e5f\u4e0d\u91cd\u590d\u63d0\u4ea4\uff0c\u8fd8\u6392\u5728\u540e\u65b9\u7684\u6761\u76ee\u5219\u76f4\u63a5\u63d0\u6743\uff0c\u4e0d\u518d\u6309\n        \u6574\u4efd\u5217\u8868\u7684\u987a\u5e8f\u7b49\u5f85\u3002\n"
        for it in reversed(items):
            self._ensure_media(it, priority=True, pump=False)
        self._pump_media()

    def _prioritize_visible_items(self):
        "\u628a\u5f53\u524d\u89c6\u53e3\u7684\u53ef\u89c1\u9879\u63d0\u6743\uff08\u4f9b\u5168\u91cf\u8865\u63a2\u6d4b\u524d\u8c03\u7528\uff0c\u515c\u5e95\u94a9\u5b50\u672a\u89e6\u53d1\u7684\u60c5\u5f62\uff09\u3002"
        for it in reversed(self.visible_items()):
            self._ensure_media(it, priority=True, pump=False)

    def _ensure_media(
        self, item, priority: bool = False, pump: bool = True, for_cover: bool = False
    ):
        "\u767b\u8bb0\u4e00\u6b21\u5a92\u4f53\u63a2\u6d4b\uff08\u5c01\u9762 + \u6807\u7b7e\u5171\u7528\u4e00\u6b21 ffmpeg\uff09\u3002\n\n        ``priority=True`` \u8868\u793a\u300c\u5f53\u524d\u5c4f\u5e55\u53ef\u89c1\u300d\uff1a\u82e5\u8be5\u6761\u76ee\u8fd8\u5728\u666e\u901a\u961f\u5217\u91cc\u6392\u961f\uff0c\n        \u5c31\u590d\u5236\u4e00\u4efd\u63d2\u5230 urgent \u961f\u9996\uff08\u539f\u4f4d\u7f6e\u7684\u6761\u76ee\u51fa\u961f\u65f6\u6309 ``_media_queued``\n        \u5224\u91cd\u81ea\u52a8\u4f5c\u5e9f\uff09\uff1b\u5df2\u5728 ffmpeg \u4e2d\u8fd0\u884c\u7684\u65e0\u6cd5\u62a2\u5360\uff0c\u6700\u591a\u7b49\u4e00\u4e2a\u4efb\u52a1\u5b8c\u6210\n        \uff08\u7ea6\u51e0\u5341\u6beb\u79d2\uff09\u5373\u53ef\u8f6e\u5230\u3002``pump=False`` \u4f9b\u6279\u91cf\u767b\u8bb0\u65f6\u6700\u540e\u7edf\u4e00\u5582\u5165\u3002\n\n        ``for_cover=True`` \u7531 ``_apply_cover`` \u5728\u4e24\u7ea7\u5c01\u9762\u7f13\u5b58\u90fd MISS \u65f6\u53d1\u8d77\uff1a\n        \u65e7\u5b9e\u73b0\u53ea\u6309 ``_tags`` \u5224\u91cd\uff0c\u5b57\u8282 LRU \u4e00\u65e6\u628a\u5c01\u9762\u6324\u6389\uff0c\u6807\u7b7e\u4ecd\u5728\u5c31\u6c38\u8fdc\n        \u4e0d\u518d\u767b\u8bb0\u63a2\u6d4b\uff0c\u5361\u7247\u6c38\u4e45\u505c\u5728\u5360\u4f4d\u56fe\u3002\u8fd9\u91cc\u6539\u4e3a\u628a item \u8bb0\u5165\n        ``_cover_recheck``\uff0c\u4f7f ``_take_media_item`` \u4e0d\u628a\u5b83\u5f53\u4f5c\u5df2\u5b8c\u6210\u800c\u4e22\u5f03\uff1b\n        \u5f52\u7c7b\u7528\u7684\u5168\u91cf\u8865\u63a2\u6d4b\u4ecd\u8d70 ``_tags`` \u5224\u91cd\uff0c\u907f\u514d\u5bf9\u5df2\u6709\u6807\u7b7e\u7684\u6587\u4ef6\u91cd\u8dd1 ffmpeg\u3002\n"
        if for_cover:
            self._cover_recheck.add(item)
        elif item in self._tags:
            return
        if item in self._media_inflight:
            return
        if priority:
            if item in self._media_urgent_set:
                return
            if item not in self._media_queued:
                self._media_queued.add(item)
            self._media_urgent_set.add(item)
            self._media_urgent.appendleft(item)
        else:
            if item in self._media_queued or item in self._media_urgent_set:
                return
            self._media_queued.add(item)
            self._media_normal.append(item)
        if pump:
            self._pump_media()

    def _pump_media(self):
        "\u6309\u300c\u53ef\u89c1\u4f18\u5148\u300d\u628a\u961f\u5217\u5582\u7ed9\u7ebf\u7a0b\u6c60\uff0c\u59cb\u7ec8\u53ea\u4fdd\u6301\u6700\u591a 2 \u4e2a\u5728\u9014\u4efb\u52a1\u3002\n\n        \u4e0d\u8ba9 QThreadPool \u81ea\u5df1\u6392\u957f\u961f\uff1a\u6bcf\u6b21\u767b\u8bb0 / \u6bcf\u6b21\u7ed3\u679c\u56de\u586b\u90fd\u8865\u5582\u4e00\u6b21\uff0c\n        \u6eda\u52a8\u3001\u641c\u7d22\u3001\u5207\u5206\u7c7b\u540e\u65b0\u51fa\u73b0\u7684\u53ef\u89c1\u9879\u5c31\u80fd\u7acb\u523b\u63d2\u961f\uff0c\u800c\u4e0d\u662f\u7b49\u524d\u9762\n        \u51e0\u767e\u4e0a\u5343\u4e2a ffmpeg \u8dd1\u5b8c\u3002\u5207\u6362\u52a8\u753b / \u9875\u9762\u9690\u85cf\u671f\u95f4 ``_media_paused``\n        \u4e3a\u771f\u65f6\u53ea\u6512\u961f\u5217\u4e0d\u63d0\u4ea4\uff0c\u7531 ``_resume_media`` \u6062\u590d\u3002\n"
        if self._media_paused:
            return
        while len(self._media_inflight) < _MEDIA_MAX_THREADS:
            item = self._take_media_item()
            if item is None:
                return
            self._media_queued.discard(item)
            self._media_inflight.add(item)
            self._media_pool.start(_MediaRunnable(item, self._media_results, self.mediaDone))

    def _take_media_item(self):
        "\u53d6\u4e0b\u4e00\u4e2a\u5f85\u63a2\u6d4b\u6761\u76ee\uff1a\u5148 urgent \u540e normal\uff0c\u8df3\u8fc7\u5df2\u63d0\u6743/\u56de\u586b\u7684\u5931\u6548\u9879\u3002\n\n        \u300c\u5df2\u5b8c\u6210\u300d\u5224\u636e\u662f ``_tags`` \u547d\u4e2d\uff0c\u4f46 ``_cover_recheck`` \u91cc\u7684\u6761\u76ee\u5c5e\u4e8e\n        \u300c\u6807\u7b7e\u5df2\u6709\u3001\u5c01\u9762\u7f13\u5b58\u88ab\u6dd8\u6c70\u300d\uff0c\u5fc5\u987b\u653e\u884c\u91cd\u65b0\u63a2\u6d4b\uff0c\u4e0d\u80fd\u5f53\u5931\u6548\u9879\u4e22\u6389\u3002\n"
        while self._media_urgent:
            cand = self._media_urgent.popleft()
            self._media_urgent_set.discard(cand)
            if (
                cand in self._media_queued
                and cand not in self._media_inflight
                and (cand not in self._tags or cand in self._cover_recheck)
            ):
                return cand
        while self._media_normal:
            cand = self._media_normal.popleft()
            if (
                cand in self._media_queued
                and cand not in self._media_inflight
                and (cand not in self._tags or cand in self._cover_recheck)
            ):
                return cand
        return None

    def _ensure_all_media(self):
        "\u4e3a\u6240\u6709\u6761\u76ee\u8865\u63a2\u6d4b\uff08\u4ec5\u300c\u6b4c\u624b\u540d/\u4e13\u8f91\u540d\u300d\u5f52\u7c7b\u65f6\u8c03\u7528\uff09\u3002\n\n        \u5f52\u7c7b\u6392\u5e8f\u9700\u8981\u6bcf\u9996\u6b4c\u7684\u6807\u7b7e\uff0c\u6b64\u65f6\u624d\u503c\u5f97\u4ed8\u5168\u91cf ffmpeg \u7684\u6210\u672c\uff1b\u5df2\u63a2\u6d4b\n        \u7684\u547d\u4e2d\u7f13\u5b58\u76f4\u63a5\u8df3\u8fc7\u3002\u5168\u91cf\u53ea\u6309\u666e\u901a\u4f18\u5148\u7ea7\u6392\u961f\uff0c\u4e0d\u62a2\u5f53\u524d\u5c4f\u5e55\u7684\u5e26\u5bbd\u3002\n"
        for it in self._items:
            self._ensure_media(it, pump=False)
        # 再提权一次可见项：列表刚重建、物化钩子可能尚未触发时兜底，
        # 确保「可见优先」不依赖钩子时序。
        self._prioritize_visible_items()
        self._pump_media()

    def _ensure_visible_media(self):
        "\u5217\u8868\u91cd\u5efa\u540e\u53ea\u767b\u8bb0\u5f53\u524d\u89c6\u53e3\u6761\u76ee\uff08\u61d2\u52a0\u8f7d\u8def\u5f84\u7684\u9ed8\u8ba4\u7b56\u7565\uff09\u3002\n\n        \u65e7\u5b9e\u73b0\u5728\u8fd9\u91cc\u76f4\u63a5\u5168\u91cf\u6392\u961f\uff0c3000 \u9996\u6309\u5355\u6587\u4ef6\u7ea6 254ms / 2 \u7ebf\u7a0b\u8981\u8dd1\u6570\n        \u5206\u949f\uff0c\u671f\u95f4 CPU/IO \u4e00\u76f4\u88ab\u5360\uff1b\u800c\u6807\u7b7e\u53ea\u6709\u5207\u6362\u5f52\u7c7b\u624d\u7528\u5f97\u5230\uff0c\u5c01\u9762\u7531\n        _on_visible_items / _apply_cover \u5728\u6eda\u5230\u65f6\u6309\u9700\u8865\u9f50\u3002\u89c6\u53e3\u6761\u76ee\u7528\u5f53\u524d\n        _view \u8fc7\u6ee4\uff0c\u907f\u514d\u65e7\u5e03\u5c40\u6b8b\u7559\u7684\u6761\u76ee\uff08\u5df2\u5220\u9664\u6587\u4ef6\uff09\u88ab\u91cd\u65b0\u767b\u8bb0\u3002\n"
        valid = set(getattr(self, "_view", ()) or ())
        for it in reversed(self.visible_items()):
            if it in valid:
                self._ensure_media(it, priority=True, pump=False)
        self._pump_media()

    def _prune_media_queue(self):
        "\u5217\u8868\u91cd\u5efa\u540e\u4e22\u5f03\u5df2\u4e0d\u5728\u65b0\u5217\u8868\u91cc\u7684\u6392\u961f\u9879\uff08\u5728\u9014\u4efb\u52a1\u8dd1\u5b8c\u81ea\u7136\u4f5c\u5e9f\uff09\u3002"
        valid = set(self._items)
        self._media_urgent = deque(it for it in self._media_urgent if it in valid)
        self._media_normal = deque(it for it in self._media_normal if it in valid)
        self._media_urgent_set.intersection_update(valid)
        self._media_queued.intersection_update(valid)
        self._cover_recheck.intersection_update(valid)

    def _on_media_done(self):
        "\u53d6\u7a7a\u7ed3\u679c\u961f\u5217\uff1a\u4e00\u6b21\u56de\u586b\u5c01\u9762 LRU + \u6807\u7b7e\u7f13\u5b58 + \u5b58\u6d3b\u5361\u7247\uff1b\u5f52\u7c7b\u65f6\u9632\u6296\u91cd\u6392\u3002"
        got = False
        while True:
            try:
                item, cover, tags, info = self._media_results.get_nowait()
            except queue.Empty:
                break
            got = True
            self._media_inflight.discard(item)
            self._cover_recheck.discard(item)
            self._cover_cache.put(item[0], item[2], cover)
            self._tags[item] = tags
            self._media_info[item] = info
            card = self._card_cache.get(item)
            # 仅回填当前 item 对应的存活卡片：重建 / 移除后 item 不在缓存，
            # 或 mtime 已变（新条目），旧封面不会被贴到错误文件上。
            # 首次显示就把裁剪结果存入缩略图缓存，之后滚动回来 / 切页回来
            # 零解码直接贴；卡片已回收时只留字节缓存，物化时再解码一次。
            if card is not None and not self._is_card_stale(card, item):
                self._cover_thumbs.put(item[0], item[2], card.set_cover(cover))
        if got:
            # 有线程空出：立即按当前优先级补喂，可见项始终先出图
            self._pump_media()
            if self._filter_key() in ("artist", "album"):
                self._tag_relayoutTimer.start()

    def _is_card_stale(self, card: TaskCard, item) -> bool:
        "\u5361\u7247\u662f\u5426\u5df2\u8131\u79bb\u5f53\u524d\u5c55\u793a\u6761\u76ee\uff08\u91cd\u5efa/\u79fb\u9664\u540e item \u4e0d\u518d\u5339\u914d\uff09\u3002"
        return getattr(card, "_lazy_item", None) != item

    def _on_theme_changed_for_cover(self, *_):
        "\u4e3b\u9898 / \u5f3a\u8c03\u8272\u5207\u6362\uff1a\u91cd\u7ed8\u6240\u6709\u4ecd\u663e\u793a\u5360\u4f4d\u56fe\u7684\u5c01\u9762\u4f4d\u3002"
        for card in self._card_cache.values():
            card.refresh_cover_placeholder()

    def _item_source(self, item) -> str:
        "\u6761\u76ee\u6765\u6e90\u6807\u7b7e\uff08\u5df2\u89e3\u5bc6 / \u5df2\u6dfb\u52a0\uff09\uff0c\u7eaf\u5b57\u7b26\u4e32\u8ba1\u7b97 + \u7f13\u5b58\u3002"
        src = self._sources.get(item)
        if src is None:
            src = output_source_label(item[0], self._input_basenames)
            self._sources[item] = src
        return src

    def _source_display(self, label: str) -> str:
        "\u6765\u6e90\u6807\u7b7e\u7684\u663e\u793a\u6587\u6848\uff1b\u5185\u90e8\u6bd4\u8f83 / \u7b5b\u9009\u4ecd\u7528\u4e2d\u6587\u539f\u503c\u3002"
        if label == "decrypted":
            return self.tr("Decrypted")
        if label == "added":
            return self.tr("Added")
        return label

    # ------------------------------------------------------------ 歌手/专辑归类
    def _tag_of(self, item, field: str) -> str:
        "\u53d6\u6761\u76ee\u7684\u6b4c\u624b / \u4e13\u8f91\u503c\uff08\u672a\u63a2\u6d4b\u5230\u8fd4\u56de\u7a7a\u4e32\uff0c\u5f52\u7c7b\u65f6\u6392\u672b\u5c3e\uff09\u3002"
        tags = self._tags.get(item)
        return (tags.get(field) or "") if tags else ""

    def _filter_key(self) -> str:
        "\u7b5b\u9009\u952e\uff08\u4e2d\u6587\u5185\u90e8\u503c\uff09\uff0c\u4e0d\u53d7\u663e\u793a\u6587\u6848\u7ffb\u8bd1\u5f71\u54cd\u3002"
        return self.filterCombo.currentData() or "all"

    def _on_filter_changed(self, *_):
        "\u5207\u6362\u5206\u7c7b\uff1a\u6b4c\u624b\u540d / \u4e13\u8f91\u540d\u9700\u5148\u786e\u4fdd\u6807\u7b7e\u63a2\u6d4b\uff0c\u518d\u6309\u6807\u7b7e\u5f52\u7c7b\u91cd\u6392\u3002"
        if self._filter_key() in ("artist", "album"):
            # 顺序关键：先重排 → 物化触发可见项提权并立即开跑，再补齐全量
            # 标签。反序会让千级全量任务先占满 2 个线程，当前屏幕的封面
            # 被压到队尾，屏幕上迟迟还是占位图。
            self._relayout()
            self._ensure_all_media()
        else:
            self._relayout()

    def _lazy_filter(self) -> list:
        "\u6309\u5206\u7c7b\u4e0b\u62c9 + \u641c\u7d22\u8bcd\u8fc7\u6ee4/\u6392\u5217\u6761\u76ee\uff08\u672a\u5efa\u5361\u4e5f\u7b97\u6570\uff09\u3002\n\n        - \u5168\u90e8\uff1a\u4ec5\u6309\u641c\u7d22\u8bcd\u8fc7\u6ee4\uff0c\u4fdd\u6301 mtime \u5012\u5e8f\uff1b\n        - \u5df2\u89e3\u5bc6 / \u5df2\u6dfb\u52a0\uff1a\u6309\u6765\u6e90\u8fc7\u6ee4\uff1b\n        - \u6b4c\u624b\u540d / \u4e13\u8f91\u540d\uff1a\u6309\u6807\u7b7e\u5f52\u7c7b\u6392\u5e8f\u2014\u2014\u540c\u503c\u76f8\u90bb\u3001\u65e0\u6807\u7b7e\u6392\u672b\u5c3e\uff0c\n          \u7ec4\u5185\u4fdd\u6301\u539f mtime \u5012\u5e8f\uff08Python \u7a33\u5b9a\u6392\u5e8f + \u539f\u59cb\u5217\u8868\u6709\u5e8f\u4fdd\u8bc1\uff09\u3002\n"
        q = self._filter.strip().lower()
        cat = self._filter_key()
        tag_field = "artist" if cat == "artist" else "album" if cat == "album" else None
        if not q and cat == "all":
            return list(self._items)
        view = []
        for it in self._items:
            if cat in ("decrypted", "added") and self._item_source(it) != cat:
                continue
            if q:
                # 小写文件名按路径缓存：原实现对每个条目都做 basename+lower，
                # 千级条目是全量过滤里最重的一步（实测 3000 条约 12ms）
                name = self._name_lower.get(it[0])
                if name is None:
                    name = os.path.basename(it[0]).lower()
                    self._name_lower[it[0]] = name
                if q not in name:
                    continue
            view.append(it)
        if tag_field:
            # 稳定排序：键 (有值=0/无值=1, 值小写)；同值相邻、无值末尾、组内保序。
            # 每个元素只取一次标签值（避免原实现对同一元素调用两次 _tag_of）。
            def group_key(it):
                value = self._tag_of(it, tag_field)
                return (0, value.casefold()) if value else (1, "")

            view.sort(key=group_key)
        return view

    def _update_count(self):
        "\u8ba1\u6570\u4e0e\u7a7a\u72b6\u6001\uff08\u6761\u76ee\u7ea7\u7edf\u8ba1\uff1a\u672a\u7269\u5316\u7684\u6761\u76ee\u540c\u6837\u8ba1\u5165\uff09\u3002"
        visible = self._view
        total = len(self._items)
        n_visible = len(visible)
        dec = sum(1 for it in visible if self._item_source(it) == "decrypted")
        add = n_visible - dec
        parts = []
        if dec:
            parts.append(self.tr("Decrypted %1").replace("%1", str(dec)))
        if add:
            parts.append(self.tr("Added %1").replace("%1", str(add)))
        summary = " · ".join(parts) if parts else "0"
        count_text = (
            summary
            + " · "
            + self.tr("Matching %1/%2").replace("%1", str(n_visible)).replace("%2", str(total))
            if self._filter.strip() and total != n_visible
            else summary + " · " + self.tr("Total %1").replace("%1", str(total))
        )
        # 文本未变就不 setText：QLabel.setText 会 updateGeometry 并投递
        # LayoutRequest，刷新（数据未变）时无需惊动整页布局
        if self.countLabel.text() != count_text:
            self.countLabel.setText(count_text)
        # 右侧紧邻计数显示当前列表文件大小合计；与筛选后的条目保持一致
        size_text = (
            self.tr("Total %1").replace("%1", format_size(sum(it[1] for it in visible)))
            if visible
            else ""
        )
        if self.sizeLabel.text() != size_text:
            self.sizeLabel.setText(size_text)
        if not visible:
            hint = (
                self.tr('No files matching "%1" were found').replace("%1", self._filter.strip())
                if self._filter.strip() and total > 0
                else self._empty_msg
            )
            if self.emptyHint.label.text() != hint:
                self.emptyHint.label.setText(hint)
        self._set_empty_visible(not visible)

    # ------------------------------------------------------------ 文件操作
    def refresh(self):
        "\u540e\u53f0\u626b\u63cf\u8f93\u51fa\u76ee\u5f55\uff0c\u5b8c\u6210\u540e\u6309\u300c\u56de\u9876\u90e8 + \u81ea\u4e0a\u800c\u4e0b\u300d\u5448\u73b0\uff08\u4e3b\u7ebf\u7a0b\u96f6\u963b\u585e\uff09\u3002"
        self._refresh_mode = True
        self._start_scan()

    def _start_scan(self):
        "\u542f\u52a8\u540e\u53f0\u626b\u63cf\uff08\u4ee3\u6b21\u53f7 +1\uff0c\u65e7\u626b\u63cf\u7684\u8fc7\u671f\u7ed3\u679c\u5c06\u88ab\u4e22\u5f03\uff09\u3002"
        self._scan_gen += 1
        # cfg 读取在主线程完成，只把纯字符串交给工作线程
        QThreadPool.globalInstance().start(
            _ScanRunnable(
                cfg.output_dir.value,
                cfg.input_dir.value,
                self._scan_gen,
                self._scan_results,
                self.scanDone,
            )
        )

    def _on_scan_done(self):
        "\u626b\u63cf\u5b8c\u6210\u901a\u77e5\uff1a\u53d6\u7a7a\u961f\u5217\uff0c\u53ea\u5e94\u7528\u5f53\u524d\u4ee3\u6b21\u7684\u7ed3\u679c\u3002"
        payload = None
        while True:
            try:
                candidate = self._scan_results.get_nowait()
            except queue.Empty:
                break
            # 队列顺序是「线程完成顺序」，不保证代次递增：连点刷新时
            # 较新代次可能先完成。不能简单取队列最后一个，否则它的
            # payload 会被随后到达的较旧代次覆盖、整批被 gen 校验丢弃，
            # 页面永久停在旧列表。这里只认当前代次，其余全部作废。
            if candidate[0] == self._scan_gen:
                payload = candidate
        if payload is None:
            # 当前代次还在扫描中，稍后它自己的通知会再进本槽
            return
        vp = self.scrollArea.viewport()
        # 视口尚未获得真实尺寸（首次切入的布局过渡期，仍是默认 100×30）：
        # 按它算列数/内容高度全错，会建出错误布局且后续 same 短路不再修正，
        # 表现为「首次进入无滚动条、滚不动，最大化才恢复」。暂存结果，
        # 等 viewport Resize / showEvent 布局稳定后由 _flush_pending_scan 补上。
        if vp.width() < _MIN_LAYOUT_VP_W:
            self._pending_scan_payload = payload
            logger.debug(
                f"[scan_done] deferred: vp={vp.width()}x{vp.height()} "
                f"< {_MIN_LAYOUT_VP_W}, payload cached"
            )
            return
        self._apply_scan_payload(payload)

    def _flush_pending_scan(self):
        "\u5e03\u5c40\u7a33\u5b9a\u540e\u8865\u7528\u88ab\u6682\u5b58\u7684\u626b\u63cf\u7ed3\u679c\uff08\u9996\u6b21\u8fdb\u5165\u515c\u5e95\uff09\u3002"
        if self._pending_scan_payload is None:
            return
        vp = self.scrollArea.viewport()
        if not self.isVisible() or vp.width() < _MIN_LAYOUT_VP_W:
            return
        payload = self._pending_scan_payload
        self._pending_scan_payload = None
        logger.debug("[scan_done] flush: applying deferred payload")
        self._apply_scan_payload(payload)

    def _on_viewport_resized(self):
        "\u89c6\u53e3\u5c3a\u5bf8\u843d\u5b9a\uff08\u57fa\u7c7b\u94a9\u5b50\uff09\uff1a\u8865\u7528\u88ab\u6682\u5b58\u7684\u626b\u63cf\u7ed3\u679c\u3002"
        self._flush_pending_scan()

    def _apply_scan_payload(self, payload):
        _gen, items, input_basenames, empty_msg, scan_error = payload
        vp = self.scrollArea.viewport()
        logger.debug(
            f"[scan_done] gen={_gen} items={len(items)} visible={self.isVisible()} "
            f"filled_once={self._filled_once} vp={vp.width()}x{vp.height()} "
            f"cols={self._grid_cols}"
        )
        # 页面从未显示过时，隐藏视口只有 98×28：按它算列数只会建 1 列 /
        # 3 张卡，还会把首次切入的入场动画提前吃掉。丢弃这次结果，
        # 等 showEvent 用真实视口重新扫描（代次号继续串联，不残留在途）。
        if not self.isVisible() and not self._filled_once:
            return
        # 走到这里说明结果即将被应用（页面可见，或已填充过的隐藏态刷新），
        # 标记已填充，防止 showEvent 随后再触发一次重复扫描。
        self._filled_once = True
        # 首扫结果已应用（含空列表）：解除构造时的空提示抑制，
        # 否则空目录会一直隐藏空状态浮层
        self._filling = False
        refresh = self._refresh_mode
        if scan_error:
            # 目录读取失败：保留旧列表，不把已有卡片清空成「暂无文件」，
            # 也不覆盖输入基名集合。列表为空时至少把错误文案显示出来。
            self._empty_msg = empty_msg
            logger.warning(translate_ui("Output folder scan failed; previous list kept"))
            signalBus.log_emitted.emit(
                self.tr("Output folder scan failed: %1").replace("%1", empty_msg), "warning"
            )
            if not self._items:
                self._update_count()
            if refresh:
                self.replay_from_top()
            signalBus.toast_requested.emit(
                self.tr("Refresh failed: cannot read the output folder; previous list kept."),
                "warning",
            )
            return
        # 扫描成功才记录数量；被代次校验丢弃的过期结果不会走到这里
        signalBus.log_emitted.emit(
            self.tr("Scanned output folder: %1 music file(s) found").replace("%1", str(len(items))),
            "info",
        )
        sources_changed = input_basenames != self._input_basenames
        self._empty_msg = empty_msg
        self._input_basenames = input_basenames
        self._sources = {}  # 输入基名集合已更新，来源标签缓存全部失效
        self._name_lower.clear()  # 每次扫描清一次，避免已删除文件路径残留
        # 只比较路径集合：文件数量没变时，元数据（size / mtime）变化或
        # 输入目录变化都不该整页重建——前者只更新卡片上的大小/时间，
        # 后者只更新来源徽章。真有增删才重建（按 mtime 倒序重排）。
        same_paths = len(items) == len(self._items) and {it[0] for it in items} == {
            it[0] for it in self._items
        }
        if same_paths:
            if items != self._items:
                new_by_path = {it[0]: it for it in items}
                for old_it, card in self._card_cache.items():
                    new_it = new_by_path.get(old_it[0])
                    if new_it is not None and new_it[1:] != old_it[1:]:
                        card.update_meta(new_it[1], new_it[2])
            if sources_changed:
                for it, card in self._card_cache.items():
                    label = self._item_source(it)
                    if getattr(card, "_source", None) != label:
                        card.set_badge(
                            self._source_display(label),
                            "success" if label == "decrypted" else "warning",
                        )
                        card._source = label
                # 分类筛选依赖来源标签，筛选项可能变化，需重算 _view
                if self._filter_key() != "all" or self._filter.strip():
                    self._relayout_lazy()
            self._update_count()
            (self.replay_from_top if refresh else self.replay_fade_in)()
            return
        self._replace_cards(items, refresh=refresh)
        # 重建后排队项可能属于已被删掉的旧文件：清掉，别让它们挡住当前
        # 屏幕的封面（在途的两个任务跑完自然作废，无需也不能取消）
        self._prune_media_queue()
        # 只补探测当前视口：单文件 ffmpeg 约 254ms，千级列表全量预热要占满
        # 2 个线程数分钟。标签只在「歌手名/专辑名」归类时真正需要（切换时
        # _on_filter_changed 会调 _ensure_all_media），封面由滚动物化时的
        # _apply_cover / _on_visible_items 按需补齐，不在这里提前跑全量。
        self._ensure_visible_media()

    def _on_search(self, text):
        self._filter = text
        # 防抖：连续输入期间只更新过滤词，停下后再一次性重排
        self._searchTimer.start()

    def _apply_search(self):
        self._relayout()

    def _open_output_dir(self):
        out = cfg.output_dir.value
        if not out or not os.path.isdir(out):
            signalBus.toast_requested.emit(
                self.tr("Output folder is not set or does not exist."), "warning"
            )
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(out))

    # ------------------------------------------------------------ 右键菜单
    def _show_card_menu(self, card, pos):
        "\u5728\u5361\u7247\u4e0a\u5f39\u53f3\u952e\u83dc\u5355\uff08\u67e5\u770b\u4fe1\u606f / \u64ad\u653e\u97f3\u4e50 / \u6253\u5f00\u8def\u5f84 / \u5220\u9664\u6587\u4ef6\uff09\u3002\n\n        2026-11-23 \u8d77\u300c\u4fdd\u5b58\u5c01\u9762\u300d\u4e0d\u518d\u653e\u5728\u8fd9\u91cc\uff1a\u7edf\u4e00\u7531\u300c\u67e5\u770b\u4fe1\u606f\u300d\u5bf9\u8bdd\u6846\n        \u5e95\u90e8\u53f3\u4fa7\u7684\u6309\u94ae\u89e6\u53d1\uff0c\u5165\u53e3\u4e0e\u5c01\u9762\u9884\u89c8\u96c6\u4e2d\u5728\u4e00\u5904\u3002\n"
        menu = RoundMenu(parent=self.window())
        info_act = Action(FluentIcon.INFO, self.tr("View info"))
        info_act.triggered.connect(lambda: self._show_file_info(card))
        menu.addAction(info_act)
        play_act = Action(FluentIcon.PLAY, self.tr("Play music"))
        play_act.triggered.connect(lambda: self._play_file(card))
        menu.addAction(play_act)
        loc_act = Action(FluentIcon.FOLDER, self.tr("Open location"))
        loc_act.triggered.connect(lambda: self._open_file_location(card))
        menu.addAction(loc_act)
        del_act = Action(FluentIcon.DELETE, self.tr("Delete file"))
        del_act.triggered.connect(lambda: self._confirm_delete(card))
        menu.addAction(del_act)
        menu.exec(card.mapToGlobal(pos))

    def _show_file_info(self, card):
        "\u5f39\u51fa\u53ea\u8bfb\u5bf9\u8bdd\u6846\uff1a\u5de6\u4fa7\u5185\u5d4c\u5c01\u9762 + \u53f3\u4fa7\u8be6\u7ec6\u5143\u6570\u636e\u3002\n\n        \u57fa\u7840\u4fe1\u606f\uff08\u5927\u5c0f/\u4fee\u6539\u65f6\u95f4\uff09\u6765\u81ea\u5efa\u5361\u65f6\u9884\u53d6\u7684 stat\uff0c\u6765\u6e90\u53d6\u5361\u7247\u7f13\u5b58\uff1b\n        \u97f3\u9891\u53c2\u6570\u7531\u5185\u7f6e ffmpeg \u540c\u6b65\u63a2\u6d4b\uff08\u7528\u6237\u4e3b\u52a8\u70b9\u51fb\u3001\u5355\u6587\u4ef6\u3001\u7ea6\u51e0\u5341\u6beb\u79d2\uff09\u3002\n        \u5c01\u9762\u8d70 ``_load_cover_bytes`` \u4e0e\u300c\u4fdd\u5b58\u5c01\u9762\u300d\u5171\u7528\u540c\u4e00\u4efd\u5b57\u8282\u7f13\u5b58\uff0c\u547d\u4e2d\n        \u96f6 ffmpeg\uff1b\u6807\u7b7e\u4e0e\u5c01\u9762**\u4e24\u4e2a\u7f13\u5b58\u90fd\u7a7a**\u65f6\u7528 ``probe_media`` \u4e00\u6b21\u8c03\u7528\n        \u540c\u65f6\u53d6\u56de\uff08\u5426\u5219\u4f1a\u4e32\u884c\u8d77\u4e24\u4e2a ffmpeg \u8fdb\u7a0b\uff09\uff0c\u53ea\u7f3a\u4e00\u4e2a\u5219\u53ea\u8865\u90a3\u4e00\u6b21\u3002\n        \u65e0\u5c01\u9762 / \u63a2\u6d4b\u5931\u8d25\u90fd\u4e0d\u963b\u65ad\u2014\u2014\u5bf9\u8bdd\u6846\u5de6\u4fa7\u56de\u9000\u5360\u4f4d\u56fe\uff0c\u7f3a\u5931\u5b57\u6bb5\u663e\u793a\u300c\u2014\u300d\u3002\n"
        path = card.file_path
        # 优先用已缓存的 stat，避免再访问磁盘；无缓存时回退 os.stat
        item = getattr(card, "_lazy_item", None)
        if item and len(item) == 3:
            _, size, mtime = item
        else:
            try:
                st = os.stat(path)
                size, mtime = st.st_size, st.st_mtime
            except OSError:
                size, mtime = 0, 0
        source = getattr(card, "_source", None) or ""
        if not source and item:
            source = self._item_source(item)
        # 优先复用后台探测时已缓存的完整 info（封面提取顺带解析）。
        # 两个缓存都 MISS 时一次 probe_media 同时拿标签 + 封面；只缺一个
        # 才单独补那一次，绝不因为新增封面而让用户多等一个 ffmpeg 进程。
        media = self._media_info.get(item) if item else None
        cover_cached = self._cover_cache.get(path, mtime)
        if media is None and cover_cached is CoverCache.MISS:
            QApplication.setOverrideCursor(Qt.WaitCursor)
            try:
                cover, media = probe_media(cfg.ffmpeg_path.value, path)
            finally:
                QApplication.restoreOverrideCursor()
            self._cover_cache.put(path, mtime, cover)  # None 也是有效命中
            if item is not None:
                self._media_info[item] = media
            # 顺带回填缩略图 + 让卡片立即出图（与 _load_cover_bytes 同语义）
            if (
                cover
                and item is not None
                and self._card_cache.get(item) is card
                and not self._is_card_stale(card, item)
            ):
                self._cover_thumbs.put(path, mtime, card.set_cover(cover))
        else:
            if media is None:
                media = probe_audio_info(cfg.ffmpeg_path.value, path)
            cover = self._load_cover_bytes(path, mtime, card, item)
        dialog = FileInfoDialog(
            path,
            size,
            mtime,
            self._source_display(source),
            media,
            self.window(),
            cover=cover,
            save_cover=lambda: self._save_cover(card),
        )
        dialog.exec()

    def _play_file(self, card):
        "\u7528\u7cfb\u7edf\u9ed8\u8ba4\u64ad\u653e\u5668\u6253\u5f00\u97f3\u4e50\u6587\u4ef6\u3002"
        QDesktopServices.openUrl(QUrl.fromLocalFile(card.file_path))

    def _open_file_location(self, card):
        "\u5728\u6587\u4ef6\u7ba1\u7406\u5668\u4e2d\u6253\u5f00\u6587\u4ef6\u6240\u5728\u76ee\u5f55\uff0c\u5e76\u81ea\u52a8\u9009\u4e2d\u8be5\u6587\u4ef6\u3002\n\n        \u5b9a\u4f4d\u80fd\u529b\u4e0b\u6c89\u5728 ``common.utils.open_file_location``\uff08Windows \u8d70 Shell\n        API ``SHOpenFolderAndSelectItems``\uff0c\u5931\u8d25\u56de\u9000 explorer /select\uff09\uff1b\u672c\u5c42\n        \u53ea\u8d1f\u8d23\u53d6\u8def\u5f84\u4e0e\u7f3a\u5931\u63d0\u793a\u3002\u6587\u4ef6\u5df2\u88ab\u5916\u90e8\u5220\u9664\u65f6\u4e0d\u6253\u5f00\u7a7a\u7a97\u53e3\uff0c\u76f4\u63a5 toast\u3002\n"
        path = card.file_path
        if not open_file_location(path):
            name = os.path.basename(path)
            signalBus.toast_requested.emit(
                self.tr("The file does not exist or has been moved: %1").replace("%1", name),
                "warning",
            )

    def _load_cover_bytes(self, path: str, mtime: float, card=None, item=None):
        "\u53d6\u5c01\u9762\u539f\u59cb\u56fe\u7247\u5b57\u8282\uff08JPEG/PNG\uff09\uff1a\u547d\u4e2d\u7f13\u5b58\u96f6\u63a2\u6d4b\uff0cMISS \u73b0\u573a\u63d0\u53d6\u4e00\u6b21\u5e76\u56de\u586b\u3002\n\n        \u300c\u67e5\u770b\u4fe1\u606f\u300d\u4e0e\u300c\u4fdd\u5b58\u5c01\u9762\u300d\u5171\u7528\u5165\u53e3\uff0c\u4fdd\u8bc1\u4e24\u5904\u62ff\u5230\u540c\u4e00\u4efd\u6570\u636e\uff0c\u4e5f\u907f\u514d\n        \u540c\u4e00\u6587\u4ef6\u91cd\u590d\u8d77 ffmpeg\u3002``None`` \u540c\u6837\u662f\u6709\u6548\u7f13\u5b58\u503c\uff08\u786e\u8ba4\u65e0\u5c01\u9762\uff09\u3002\n        \u4f20\u5165 ``card`` / ``item`` \u65f6\uff0cMISS \u63d0\u53d6\u6210\u529f\u540e\u987a\u5e26\u628a 44\u00d744 \u7f29\u7565\u56fe\u5199\u56de\n        ``_cover_thumbs`` \u5e76\u8ba9\u5f53\u524d\u5361\u7247\u7acb\u5373\u51fa\u56fe\uff1b\u5361\u7247\u5df2\u88ab\u590d\u7528/\u56de\u6536\u5219\u8df3\u8fc7\u3002\n"
        cached = self._cover_cache.get(path, mtime)
        if cached is not CoverCache.MISS:
            return cached
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            cover = extract_cover_bytes(cfg.ffmpeg_path.value, path)
        finally:
            QApplication.restoreOverrideCursor()
        self._cover_cache.put(path, mtime, cover)  # None 也缓存：确认无封面
        if (
            cover
            and card is not None
            and item is not None
            and self._card_cache.get(item) is card
            and not self._is_card_stale(card, item)
        ):
            self._cover_thumbs.put(path, mtime, card.set_cover(cover))
        return cover

    def _save_cover(self, card):
        '\u628a\u97f3\u4e50\u6587\u4ef6\u5185\u5d4c\u7684\u4e13\u8f91\u5c01\u9762\u4e00\u952e\u5bfc\u51fa\u5230**\u97f3\u4e50\u6587\u4ef6\u540c\u76ee\u5f55**\u3002\n\n        \u4e0d\u5f39\u4fdd\u5b58\u5bf9\u8bdd\u6846\uff1a\u76ee\u6807\u56fa\u5b9a\u4e3a\u540c\u76ee\u5f55 ``<\u6b4c\u66f2\u540d>.png``\uff0c\u91cd\u590d\u4fdd\u5b58\u76f4\u63a5\n        \u8986\u76d6\u540c\u540d\u6587\u4ef6\u3001\u4e0d\u751f\u6210 ``_2/_3`` \u526f\u672c\uff08\u7528\u6237 2026-11-23 \u6307\u5b9a\uff09\u3002\u6210\u529f\n        \u540e\u53d1 ``signalBus.toast_requested(..., "success")``\uff0c\u7531\u9996\u9875\u5f39**\u9ed8\u8ba4\n        \u6210\u529f\u63d0\u793a**\uff083s\u3001\u65e0\u52a8\u4f5c\u6309\u94ae\uff09\uff1b\u65e5\u5fd7\u4ecd\u8bb0\u5b8c\u6574\u8def\u5f84\u3002\n\n        \u5bfc\u51fa\u7684\u662f\u97f3\u9891\u5bb9\u5668\u91cc\u7684**\u539f\u59cb\u5c01\u9762**\uff0c\u4e0d\u662f\u5361\u7247\u4e0a 44\u00d744 \u7684\u5706\u89d2\u7f29\u7565\u56fe\u3002\n        \u540e\u53f0\u63a2\u6d4b\u73b0\u5728\u76f4\u63a5\u8bfb\u6807\u7b7e\u5757\uff08\u6beb\u79d2\u7ea7\uff09\uff0c\u7f13\u5b58\u91cc\u53ef\u80fd\u662f JPEG \u4e5f\u53ef\u80fd\u662f PNG\uff1b\n        \u56e0\u76ee\u6807\u6587\u4ef6\u540d\u56fa\u5b9a ``.png``\uff0c\u8fd9\u91cc\u5728\u5199\u5165\u524d\u7528 ``cover_bytes_to_png``\n        \u8f6c\u7801\u4e00\u6b21\uff08\u7ea6 226ms\uff0c\u7528\u6237\u4e3b\u52a8\u70b9\u51fb\u624d\u53d1\u751f\uff09\u3002\u7f13\u5b58\u672a\u547d\u4e2d\u624d\u7531\n        ``_load_cover_bytes`` \u73b0\u573a\u63d0\u53d6\u5e76\u56de\u586b\u5b57\u8282 + \u7f29\u7565\u56fe\u4e24\u7ea7\u7f13\u5b58\u3002\n\n        \u8fd4\u56de ``(ok, payload)``\uff1a\u6210\u529f\u65f6 payload \u662f\u5bfc\u51fa\u56fe\u7247\u7684\u5b8c\u6574\u8def\u5f84\uff0c\u5931\u8d25\u65f6\n        \u662f\u53ef\u76f4\u63a5\u5c55\u793a\u7684\u539f\u56e0\u6587\u6848\u30022026-11-23 \u8d77\u552f\u4e00\u8c03\u7528\u65b9\u662f ``FileInfoDialog``\n        \u7684\u300c\u4fdd\u5b58\u5c01\u9762\u300d\u6309\u94ae\u2014\u2014\u6a21\u6001\u906e\u7f69\u53ef\u80fd\u76d6\u4f4f\u9996\u9875\u6d6e\u5c42\uff0c\u56e0\u6b64\u5931\u8d25\u53cd\u9988\u6539\u7531\n        \u5bf9\u8bdd\u6846\u5185\u7684\u72b6\u6001\u884c\u663e\u793a\uff0c\u8fd9\u91cc\u53ea\u8bb0\u65e5\u5fd7\u3001\u4e0d\u518d\u53e6\u53d1 toast\u3002\n'
        path = card.file_path
        name = os.path.basename(path)
        item = getattr(card, "_lazy_item", None)
        if item and len(item) == 3:
            mtime = item[2]
        else:
            try:
                mtime = os.stat(path).st_mtime
            except OSError:
                mtime = 0.0

        cover = self._load_cover_bytes(path, mtime, card, item)
        if not cover:
            return (
                False,
                self.tr(
                    'Could not extract the embedded cover from "%1" (the file may have none)'
                ).replace("%1", name),
            )

        # 目标固定 .png：JPEG 原始图必须转码，不能把 JPEG 字节写成 .png
        png = cover_bytes_to_png(cover)
        if not png:
            return (
                False,
                self.tr("The cover image could not be converted to PNG; saving cancelled"),
            )

        # 一键落盘：同目录固定同名 .png，"wb" 直接覆盖，不加序号。
        target = _cover_path(path)
        try:
            with open(target, "wb") as f:
                f.write(png)
        except OSError as exc:
            logger.error(
                translate_ui("Failed to save cover: %1 (%2)")
                .replace("%1", str(target))
                .replace("%2", str(exc))
            )
            return (
                False,
                self.tr(
                    "Failed to save the cover. Check permissions or whether the file is in use."
                ),
            )
        signalBus.log_emitted.emit(self.tr("Cover saved: %1").replace("%1", target), "success")
        signalBus.toast_requested.emit(
            self.tr("Saved next to the music file: %1").replace("%1", os.path.basename(target)),
            "success",
        )
        return (True, target)

    def _confirm_delete(self, card):
        path = card.file_path
        name = os.path.basename(path)
        box = MessageBox(
            self.tr("Delete file"),
            self.tr('Delete "%1"? This cannot be undone.').replace("%1", name),
            self.window(),
        )
        box.yesButton.setText(self.tr("Delete"))
        box.cancelButton.setText(self.tr("Cancel"))
        if not box.exec():
            return
        try:
            os.remove(path)
        except OSError as exc:
            logger.error(
                translate_ui("Failed to delete file: %1 (%2)")
                .replace("%1", str(path))
                .replace("%2", str(exc))
            )
            signalBus.toast_requested.emit(
                self.tr("Failed to delete: %1").replace("%1", name), "error"
            )
            return
        self._remove_card(card)
        signalBus.log_emitted.emit(self.tr("File deleted: %1").replace("%1", name), "success")
        signalBus.toast_requested.emit(self.tr("Deleted %1").replace("%1", name), "success")
