"\u4efb\u52a1\u7ba1\u7406\u9875\u9762 \u2014\u2014 \u5361\u7247\u5f0f\u5f85\u8f6c\u6362\u6587\u4ef6\u5217\u8868\uff08\u56fa\u5b9a\u5de5\u5177\u680f + \u6eda\u52a8\u7f51\u683c\uff09\u3002\n\n\u652f\u6301\uff1a\u6dfb\u52a0\u6587\u4ef6 / \u5237\u65b0\u5217\u8868 / \u5f00\u59cb\u89e3\u5bc6 / \u62d6\u5165\u6587\u4ef6\uff08\u6587\u4ef6\u6216\u76ee\u5f55\uff0c\u76ee\u5f55\u53d6\u9876\u5c42\uff09/ \u5220\u9664\uff1b\n\u53ea\u7eb3\u5165\u52a0\u5bc6\u97f3\u4e50\u6587\u4ef6\uff08\u660e\u6587\u97f3\u9891\u7b49\u975e\u52a0\u5bc6\u6587\u4ef6\u8df3\u8fc7\uff09\u3002\n"

import os

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QFileDialog, QLabel
from qfluentwidgets import (
    Action,
    CaptionLabel,
    FluentIcon,
    MessageBox,
    RoundMenu,
    ToolTipFilter,
    ToolTipPosition,
    TransparentPushButton,
    qconfig,
)

from ..common.config import cfg
from ..common.decrypt_scanner import (
    build_decrypted_basenames,
    is_already_decrypted,
    list_encrypted_files,
)
from ..common.i18n import translate_ui
from ..common.logger import logger
from ..common.platform_icon import platform_icon
from ..common.signal_bus import signalBus
from ..common.utils import format_size, is_encrypted_file
from ..components.grid_card_container import GridCardContainer
from ..components.task_card import TaskCard

# 卡片排序优先级（值越小越靠上）：待解密 → 解密中 → 失败/跳过 → 已解密
_STATUS_ORDER = {
    "pending": 0,
    "running": 1,
    "failed": 2,
    "skipped": 3,
    "success": 4,
}


class TaskInterface(GridCardContainer):
    "\u5f85\u8f6c\u6362\u6587\u4ef6\u7ba1\u7406\u9875\u9762\uff08\u56fa\u5b9a\u5de5\u5177\u680f + \u6eda\u52a8\u5361\u7247\u7f51\u683c\uff09\u3002"

    def __init__(self, parent=None):
        super().__init__("TaskInterface", parent)

        # 支持拖入文件（文件/目录）——ScrollArea 子控件默认不接收拖拽，事件统一冒泡到本页
        self.setAcceptDrops(True)

        # 输出目录已解密基名集合（建卡时判定「已解密」状态）
        self._decrypted_names = set()
        # 首次扫描填充完成前抑制空提示（页面先出、卡片随后流式出现）
        self._filling = True
        # 用户主动排除的路径（移出列表 / 删除文件）刷新时不再由目录扫描
        # 加回；手动添加且不在输入目录的文件继续随刷新保留。
        # 「删除完成」只清视图、不登记排除，见 _remove_completed()。
        self._excluded_paths = set()
        self._manual_paths = set()
        self._view_only_removal = False
        # 重建期间需要继承的转换状态（解密中 / 失败），键为文件路径
        self._preserve_status = {}
        self._last_input_dir = cfg.input_dir.value

        # 工具栏：计数 + 按钮组（FluentIcon 走内置 SVG，无需系统字体，不会渲染成方块）
        self.countLabel = CaptionLabel(self.tr("0 files"), self)
        self.sizeLabel = CaptionLabel("", self)
        self.toolbarLayout.addWidget(self.countLabel)
        self.toolbarLayout.addWidget(self.sizeLabel)
        self.toolbarLayout.addStretch(1)
        self.btnAdd = TransparentPushButton(FluentIcon.ADD, self.tr("Add files"), self)
        self.btnRefresh = TransparentPushButton(FluentIcon.SYNC, self.tr("Refresh list"), self)
        self.btnDelete = TransparentPushButton(FluentIcon.DELETE, self.tr("Clear completed"), self)
        # 与「添加文件 / 刷新列表」同一按钮组件；点击开始解密（与主页按钮同一信号）
        self.btnStart = TransparentPushButton(FluentIcon.PLAY, self.tr("Start decryption"), self)
        for btn in (self.btnAdd, self.btnRefresh, self.btnDelete, self.btnStart):
            self.toolbarLayout.addWidget(btn)

        # 工具栏按钮提示：Fluent ToolTip（与主页 / 日志页一致，进入 300ms 显示）
        self._buttonTips = []
        for btn, tip in (
            (
                self.btnAdd,
                self.tr(
                    "<b>Add files</b><br/>Choose one or more encrypted music files to add to the list"
                ),
            ),
            (
                self.btnRefresh,
                self.tr(
                    "<b>Refresh list</b><br/>Rescan the input folder and sync decrypted status"
                ),
            ),
            (
                self.btnDelete,
                self.tr(
                    "<b>Remove completed</b><br/>Remove decrypted cards; files stay on disk and can be restored by refreshing"
                ),
            ),
            (
                self.btnStart,
                self.tr(
                    "<b>Start decryption</b><br/>Scan the input folder and batch-decrypt encrypted music"
                ),
            ),
        ):
            self._install_tip(btn, tip)

        # 拖入提示浮层：拖文件经过时盖在滚动区上方（对鼠标透明，不拦正常操作）
        self.dropHint = QLabel(self.tr("Release to add to the task list"), self.scrollArea)
        self.dropHint.setAlignment(Qt.AlignCenter)
        self.dropHint.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.dropHint.hide()

        # 信号连接
        self.btnAdd.clicked.connect(self._add_files)
        self.btnRefresh.clicked.connect(self.refresh_from_config)
        self.btnDelete.clicked.connect(self._remove_completed)
        self.btnStart.clicked.connect(signalBus.request_start.emit)
        signalBus.file_started.connect(self._on_file_started)
        signalBus.file_finished.connect(self._on_file_finished)
        signalBus.file_cancelled.connect(self._on_file_cancelled)
        signalBus.paths_changed.connect(self._on_paths_changed)
        # 整批转换结束后统一重排一次，让已解密卡片沉底
        signalBus.conversion_finished.connect(self._on_conversion_finished)
        # 主题 / 强调色切换：重绘仍显示默认音乐图标的左侧位（真实平台图标不受影响）
        qconfig.themeChanged.connect(self._on_theme_changed_for_icon)
        qconfig.themeColorChanged.connect(self._on_theme_changed_for_icon)

        # 启动不同步建卡：延后到事件循环首轮，并分批渐进填充——
        # 数百张卡的输入目录会把启动拖死数秒，现在窗口先出、卡片随后流式出现
        QTimer.singleShot(0, self._startup_scan)

    # ------------------------------------------------------------ 工具提示
    def _install_tip(self, widget, text: str):
        "\u5b89\u88c5 Fluent \u98ce\u683c\u6309\u94ae\u63d0\u793a\uff08\u8fc7\u6ee4\u5668\u7531\u9875\u9762\u6301\u6709\uff0c\u907f\u514d\u88ab\u56de\u6536\u5bfc\u81f4\u5931\u6548\uff09\u3002"
        widget.setToolTip(text)
        widget.setToolTipDuration(-1)  # 鼠标移开才隐藏
        tip = ToolTipFilter(widget, showDelay=300, position=ToolTipPosition.TOP)
        widget.installEventFilter(tip)
        self._buttonTips.append(tip)

    # ------------------------------------------------------------ 基类钩子
    def _make_card(self, path: str) -> TaskCard:
        # 平台图标按后缀解析为官方 FluentIconBase 枚举；有对应平台显示 logo，
        # 其余（明文等）传 None 显示默认音乐图标。其 path() 返回 :/ qrc 路径。
        # 布局与已解密卡片一致（复用同一 44×44 左侧缩略图位）。
        card = TaskCard(path, self, icon=True, platform_icon=platform_icon(path))
        # 重建期间继承转换服务接管的在途状态（解密中 / 失败），避免刷新把
        # 「解密中」冲回「待解密」；磁盘已有明文时仍以实际结果为准。
        preserved = self._preserve_status.get(path)
        if is_already_decrypted(path, self._decrypted_names):
            card.set_status("success")
        elif preserved:
            card.set_status(preserved)
        # 右键菜单：删除文件 / 移出列表
        card.setContextMenuPolicy(Qt.CustomContextMenu)
        card.customContextMenuRequested.connect(lambda pos, c=card: self._show_card_menu(c, pos))
        return card

    def _on_theme_changed_for_icon(self, *_):
        "\u4e3b\u9898 / \u5f3a\u8c03\u8272\u5207\u6362\uff1a\u91cd\u7ed8\u4ecd\u663e\u793a\u9ed8\u8ba4\u97f3\u4e50\u56fe\u6807\u7684\u5de6\u4fa7\u4f4d\u3002\n\n        \u4e0e\u5df2\u89e3\u5bc6\u9875 ``_on_theme_changed_for_cover`` \u540c\u7406\uff0c\u53ea\u91cd\u7ed8\u5360\u4f4d\u56fe\u5361\u7247\uff0c\n        \u771f\u5b9e\u5e73\u53f0 logo \u7531\u56fe\u5e93\u672c\u8eab\u63d0\u4f9b\u3001\u4e0d\u968f\u4e3b\u9898\u53d8\u8272\u3002\n"
        for card in self._cards:
            card.refresh_cover_placeholder()

    def _item_status(self, path: str) -> str:
        "\u9884\u5224\u6761\u76ee\u72b6\u6001\uff08\u4e0e _make_card \u5224\u5b9a\u540c\u6e90\uff09\uff0c\u4f9b\u91cd\u5efa\u524d\u9884\u6392\u5e8f\u4f7f\u7528\u3002\n\n        \u5df2\u89e3\u5bc6\u4f18\u5148\u4e8e\u5728\u9014\u72b6\u6001\uff1a\u8f93\u51fa\u76ee\u5f55\u5df2\u6709\u660e\u6587\u65f6\uff0c\u5373\u4f7f\u5feb\u7167\u91cc\u8bb0\u7740\n        running / failed\uff0c\u4e5f\u6309\u5df2\u89e3\u5bc6\u6c89\u5e95\u2014\u2014\u4e0e _make_card \u5b8c\u5168\u4e00\u81f4\u3002\n"
        if is_already_decrypted(path, self._decrypted_names):
            return "success"
        return self._preserve_status.get(path, "pending")

    def _sort_items(self, items: list) -> list:
        "\u91cd\u5efa\u524d\u9884\u6392\u5e8f\uff1a\u672a\u89e3\u5bc6\u5728\u4e0a\u3001\u5df2\u89e3\u5bc6\u6c89\u5e95\uff0c\u540c\u72b6\u6001\u5185\u4fdd\u6301\u626b\u63cf\u987a\u5e8f\u3002\n\n        \u6e10\u8fdb\u586b\u5145\u8def\u5f84\u636e\u6b64\u987a\u5e8f\u9010\u5f20\u8865\u683c\uff0c\u521d\u6b21\u52a0\u8f7d / \u5237\u65b0\u540e\u5373\u4e3a\u671f\u671b\u987a\u5e8f\uff0c\n        \u65e0\u9700\u7b49\u5f85\u7a97\u53e3 resize \u89e6\u53d1 _relayout \u624d\u7a81\u7136\u91cd\u6392\u3002\n"
        return sorted(items, key=lambda p: _STATUS_ORDER.get(self._item_status(p), 9))

    def _sort_cards(self):
        # 待解密在上、已解密沉底，保持视觉稳定
        self._cards.sort(key=lambda c: _STATUS_ORDER.get(c.status, 9))

    def _on_card_removed(self, card):
        path = card.file_path
        if not self._view_only_removal:
            # 用户主动移出 / 删除文件：刷新时不再由目录扫描加回
            self._excluded_paths.add(path)
            self._manual_paths.discard(path)
        self._preserve_status.pop(path, None)
        # 同步从转换服务待处理队列剔除该文件
        signalBus.queue_remove.emit(path)

    def _sync_overlay_geometry(self):
        super()._sync_overlay_geometry()
        # 拖入提示浮层跟随滚动区尺寸
        self.dropHint.setGeometry(self.scrollArea.rect())

    def _update_count(self):
        count = len(self._cards)
        # 输入/输出对比的状态分布：待解密 / 解密中 / 已解密 / 失败
        pending = running = success = failed = 0
        total_size = 0
        for c in self._cards:
            total_size += getattr(c, "size", 0)
            if c.status == "pending":
                pending += 1
            elif c.status == "running":
                running += 1
            elif c.status == "success":
                success += 1
            elif c.status == "failed":
                failed += 1
        parts = []
        if pending:
            parts.append(self.tr("Pending %1").replace("%1", str(pending)))
        if running:
            parts.append(self.tr("Decrypting %1").replace("%1", str(running)))
        if success:
            parts.append(self.tr("Decrypted %1").replace("%1", str(success)))
        if failed:
            parts.append(self.tr("Failed %1").replace("%1", str(failed)))
        text = (
            " · ".join(parts) + " · " + self.tr("Total %1").replace("%1", str(count))
            if parts
            else self.tr("%1 files").replace("%1", str(count))
        )
        # 文本未变就不 setText：QLabel.setText 会 updateGeometry 并投递
        # LayoutRequest，零重建刷新时无需惊动整页布局（与已解密页对齐）
        if self.countLabel.text() != text:
            self.countLabel.setText(text)
        # 计数右侧显示当前列表文件合计大小，与已解密页同一套文案
        size_text = self.tr("Total %1").replace("%1", format_size(total_size)) if count else ""
        if self.sizeLabel.text() != size_text:
            self.sizeLabel.setText(size_text)
        if count == 0:
            hint = self.tr("No files yet. Click Add files, refresh the list, or drag files here")
            if self.emptyHint.label.text() != hint:
                self.emptyHint.label.setText(hint)
        self._set_empty_visible(count == 0)

    # ------------------------------------------------------------ 拖入文件
    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()
            self._show_drop_hint(True)
        else:
            # 非文件拖入：收起提示（防御 leave 事件偶发不达导致高亮残留）
            self._show_drop_hint(False)
            e.ignore()

    def dragMoveEvent(self, e):
        # 拖动过程中持续确认（工具栏按钮/卡片均不接收拖拽，事件冒泡到本页）
        if e.mimeData().hasUrls():
            e.acceptProposedAction()
        else:
            self._show_drop_hint(False)
            e.ignore()

    def dragLeaveEvent(self, e):
        self._show_drop_hint(False)
        e.accept()

    def dropEvent(self, e):
        self._show_drop_hint(False)
        paths = self._collect_drop_paths(e)
        if not paths:
            signalBus.toast_requested.emit(
                self.tr("No local file or folder recognized."), "warning"
            )
            e.acceptProposedAction()
            return
        r = self._append_files(paths)
        added, dup, invalid = r["added"], r["duplicate"], r["invalid"]
        if added:
            skipped = []
            if dup:
                skipped.append(self.tr("%1 duplicate(s)").replace("%1", str(dup)))
            if invalid:
                skipped.append(self.tr("%1 non-encrypted").replace("%1", str(invalid)))
            msg = self.tr("Added %1 dropped files").replace("%1", str(added))
            if skipped:
                msg += self.tr("(skipped %1)").replace("%1", self.tr(", ").join(skipped))
            signalBus.toast_requested.emit(msg, "success")
            signalBus.log_emitted.emit(
                self.tr("Added %1 dropped file(s) (%2 duplicate(s), %3 non-encrypted)")
                .replace("%1", str(added))
                .replace("%2", str(dup))
                .replace("%3", str(invalid)),
                "success",
            )
        elif dup and not invalid:
            signalBus.toast_requested.emit(
                self.tr("The dropped file is already in the list."), "warning"
            )
        elif invalid and not dup:
            signalBus.toast_requested.emit(
                self.tr("No decryptable encrypted music file found."), "warning"
            )
        else:
            signalBus.toast_requested.emit(
                self.tr("Dropped files cannot be decrypted or are already in the list."), "warning"
            )
        e.acceptProposedAction()

    def _collect_drop_paths(self, e) -> list[str]:
        "\u6536\u96c6\u62d6\u5165\u7684\u672c\u5730\u6587\u4ef6\uff1a\u6587\u4ef6\u76f4\u63a5\u7eb3\u5165\uff1b\u76ee\u5f55\u53d6\u5176\u9876\u5c42\u6587\u4ef6\uff08\u4e0e\u76ee\u5f55\u626b\u63cf\u4e00\u81f4\uff0c\u4e0d\u9012\u5f52\uff09\u3002\n\n        \u8def\u5f84\u7edf\u4e00 ``normpath`` \u89c4\u8303\u5316\uff1a``QUrl.toLocalFile()`` \u8fd4\u56de\u6b63\u659c\u6760\u8def\u5f84\uff0c\u4e0e\n        \u6587\u4ef6\u5bf9\u8bdd\u6846 / \u76ee\u5f55\u626b\u63cf\u7684\u53cd\u659c\u6760\u539f\u751f\u8def\u5f84\u5b57\u7b26\u4e32\u4e0d\u540c\uff0c\u4e0d\u53bb\u91cd\u4f1a\u51fa\u73b0\u540c\u4e00\u6587\u4ef6\u4e24\u5f20\u5361\u3002\n"
        paths = []
        for url in e.mimeData().urls():
            if not url.isLocalFile():
                continue
            local = os.path.normpath(url.toLocalFile())
            if os.path.isdir(local):
                try:
                    for name in os.listdir(local):
                        full = os.path.join(local, name)
                        if os.path.isfile(full):
                            paths.append(full)
                except OSError:
                    continue
            elif os.path.isfile(local):
                paths.append(local)
        return paths

    def _show_drop_hint(self, show: bool):
        "\u62d6\u5165\u7ecf\u8fc7\u65f6\u5728\u6eda\u52a8\u533a\u663e\u793a\u63d0\u793a\u6d6e\u5c42\uff08\u4e3b\u9898\u8272\u534a\u900f\u660e\u5e95 + \u865a\u7ebf\u6846\uff09\u3002"
        if show:
            self.dropHint.setGeometry(self.scrollArea.rect())
            if not self.dropHint.isVisible():
                c = qconfig.themeColor.value
                self.dropHint.setStyleSheet(
                    f"background: rgba({c.red()}, {c.green()}, {c.blue()}, 90);"
                    f"border: 2px dashed rgba({c.red()}, {c.green()}, {c.blue()}, 220);"
                    "border-radius: 8px;"
                    "color: white; font-size: 16px; font-weight: 500;"
                )
                self.dropHint.raise_()
        self.dropHint.setVisible(show)

    # ------------------------------------------------------------ 文件操作
    def _on_paths_changed(self):
        "\u76ee\u5f55\u914d\u7f6e\u53d8\u66f4\uff1a\u6362\u8f93\u5165\u76ee\u5f55\u65f6\u6e05\u7a7a\u7528\u6237\u7684\u6392\u9664/\u624b\u5de5\u6761\u76ee\uff0c\u518d\u5237\u65b0\u3002\n\n        \u4ec5\u8f93\u51fa\u76ee\u5f55\u53d8\u66f4\uff08\u4f8b\u5982\u6539\u4e86\u89e3\u5bc6\u7ed3\u679c\u5b58\u653e\u4f4d\u7f6e\uff09\u4e0d\u5e94\u628a\u7528\u6237\u79fb\u51fa\u7684\u6587\u4ef6\n        \u53c8\u52a0\u56de\u6765\uff0c\u6240\u4ee5\u6309\u8f93\u5165\u76ee\u5f55\u5b57\u7b26\u4e32\u662f\u5426\u53d8\u5316\u6765\u5224\u65ad\u3002\n"
        current = cfg.input_dir.value
        if current != self._last_input_dir:
            self._last_input_dir = current
            self._excluded_paths.clear()
            self._manual_paths.clear()
        self.refresh_from_config()

    def refresh_from_config(self):
        # 目录被清空或失效时也必须刷新（清空旧卡片），不能让上一目录的
        # 卡片残留；渐进填充避免大目录刷新时阻塞 UI
        self.scan_directory(cfg.input_dir.value, progressive=True, refresh=True)

    def _startup_scan(self):
        "\u542f\u52a8\u65f6\u7684\u9996\u6b21\u626b\u63cf\uff1a\u5206\u6279\u5efa\u5361\uff08progressive\uff09\uff0c\u907f\u514d\u957f\u5217\u8868\u5361\u4f4f\u754c\u9762\u3002"
        self.scan_directory(cfg.input_dir.value, progressive=True)

    def scan_directory(
        self, path: str, progressive: bool = False, refresh: bool = False
    ) -> list[str]:
        "\u6309\u76ee\u5f55\u626b\u63cf\u91cd\u5efa\u5217\u8868\uff0c\u8fd4\u56de\u672c\u8f6e\u5b9e\u9645\u7eb3\u5165\u7684\u6587\u4ef6\u8def\u5f84\u5217\u8868\u3002\n\n        ``refresh=True`` \u7531\u7528\u6237\u70b9\u5237\u65b0 / \u914d\u7f6e\u53d8\u66f4\u89e6\u53d1\uff1a\u5448\u73b0\u8d70\u300c\u56de\u9876\u90e8 +\n        \u81ea\u4e0a\u800c\u4e0b\u9010\u5f20\u5237\u65b0\u300d\uff1b\u5185\u90e8\u626b\u63cf\uff08\u542f\u52a8\u9996\u626b\u3001\u5f00\u59cb\u89e3\u5bc6\u515c\u5e95\uff09\u4fdd\u6301\u539f\u89c6\u70b9\u3002\n"
        # 目录扫描规则由 common 层单点提供（只取顶层、只纳入加密文件）
        matched = [p for p in list_encrypted_files(path) if p not in self._excluded_paths]
        # 手动添加、不在输入目录的文件在刷新后继续保留（磁盘已删则剔除）
        for p in list(self._manual_paths):
            if os.path.isfile(p) and is_encrypted_file(p) and p not in matched:
                matched.append(p)
            else:
                self._manual_paths.discard(p)
        # 扫描结果留痕：启动首扫 / 目录切换 / 手动刷新都能在运行日志中追溯
        signalBus.log_emitted.emit(
            self.tr("Scanned input folder: %1 encrypted file(s) found").replace(
                "%1", str(len(matched))
            ),
            "info",
        )
        self._decrypted_names = build_decrypted_basenames(cfg.output_dir.value)
        # 「点刷新但输入目录没变」是最常见场景（与已解密页快速路径对齐）：
        # 列表与扫描结果完全一致且无在途填充时，只同步已解密徽章与计数，
        # 绝不摘挂网格——渐进重建期间 QScrollArea 的异步布局追赶会造成
        # 行高压缩（卡片叠压）与视点跳顶，用户即见「卡片挤压晃动」
        # 不能用「列表顺序相等」判定：`_relayout()` 会调用 `_sort_cards()`
        # 按状态重排 `_cards`（待解密在上、已解密沉底），而 matched 是目录
        # 扫描顺序。只要有任一卡片不是 pending（转换过 / 输出目录已有同名
        # 明文），窗口缩放、切页、滚动条显隐触发过一次 _relayout 后两者
        # 顺序就不同，快速路径永久失效——文件一个没变，每次点刷新仍走
        # 全量渐进重建（实测 138 文件 / 30 张 success：resize 后
        # current[0]=song030 vs matched[0]=song000），用户即见「刷新后
        # 从顶部开始出现 / 整页跳顶再涌回」。这里只比较文件集合，集合
        # 未变就零重建，并保持当前视觉顺序（最稳，无任何位移）。
        current = [c.file_path for c in self._cards]
        same_files = len(current) == len(matched) and sorted(current) == sorted(matched)
        if same_files and not self.pending_items():
            self._filling = False  # 首扫完成即解除空提示抑制（空目录正常显示空状态）
            # 快速路径不建卡，清空上次重建留下的状态快照，避免陈旧状态
            # 被后续「添加文件」误用
            self._preserve_status = {}
            # 状态按输出目录实况同步：磁盘已有明文时无论原状态（含失败 /
            # 解密中）一律纠正为已解密；明文被移走时只让 pending / success
            # 回退，running / failed 仍由转换服务接管，刷新不覆盖。
            status_changed = False
            for c in self._cards:
                if is_already_decrypted(c.file_path, self._decrypted_names):
                    expected = "success"
                elif c.status in ("pending", "success"):
                    expected = "pending"
                else:
                    expected = c.status
                if c.status != expected:
                    c.set_status(expected)
                    status_changed = True
            if status_changed:
                # 立即按「待解密在上、已解密沉底」重排，避免之后任意一次
                # 布局重算（窗口缩放 / 滚动条显隐）才突然整片沉底
                self._relayout()
            else:
                self._update_count()
            # 刷新：回顶部 + 自上而下逐张刷新；内部扫描：原地脉冲
            (self.replay_from_top if refresh else self.replay_fade_in)()
            return matched
        # 重建前快照转换服务接管的在途状态，供新卡继承（渐进填充期间
        # 到达的状态信号也会写入这张表，见 _on_file_* 回调）
        self._preserve_status = {
            c.file_path: c.status for c in self._cards if c.status in ("running", "failed")
        }
        self._replace_cards(matched, progressive=progressive, refresh=refresh)
        return matched

    def _add_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, self.tr("Select files to decrypt"), "", "All Files (*)"
        )
        if not files:
            return
        if not self._append_files(files)["added"]:
            signalBus.toast_requested.emit(
                self.tr("No decryptable encrypted music file selected."), "warning"
            )

    def _append_files(self, paths) -> dict:
        "\u8ffd\u52a0\u6587\u4ef6\u5230\u4efb\u52a1\u5217\u8868\uff0c\u8fd4\u56de\u5206\u7c7b\u8ba1\u6570 ``{added, duplicate, invalid}``\u3002\n\n        \u8def\u5f84\u5148 ``normpath`` \u89c4\u8303\u5316\u518d\u6bd4\u5bf9\uff0c\u907f\u514d\u62d6\u5165\uff08\u6b63\u659c\u6760\uff09\u4e0e\u5bf9\u8bdd\u6846/\u626b\u63cf\n        \uff08\u53cd\u659c\u6760\uff09\u540c\u4e00\u6587\u4ef6\u5b57\u7b26\u4e32\u4e0d\u4e00\u81f4\u5bfc\u81f4\u53bb\u91cd\u5931\u6548\u3002\n        - added\uff1a\u5b9e\u9645\u65b0\u589e\u5361\u7247\u6570\uff1b\n        - duplicate\uff1a\u56e0\u5df2\u5728\u5217\u8868\u88ab\u8df3\u8fc7\u6570\uff1b\n        - invalid\uff1a\u975e\u52a0\u5bc6\u6587\u4ef6\u88ab\u8df3\u8fc7\u6570\u3002\n"
        existing = {card.file_path for card in self._cards}
        # 渐进填充期间尚未建卡的「在途条目」也要参与去重，否则同一文件
        # 在填充未完成时被再次拖入/添加会建出两张卡（经基类封装，不碰内部队列）
        existing.update(self.pending_items())
        # 输入/输出目录对比：扫描输出目录建已解密基名集合
        decrypted_names = build_decrypted_basenames(cfg.output_dir.value)
        result = {"added": 0, "duplicate": 0, "invalid": 0}
        new_paths = []
        for path in paths:
            path = os.path.normpath(path)
            # 非加密文件跳过；仅纳入加密音乐文件
            if not is_encrypted_file(path):
                result["invalid"] += 1
                continue
            if path in existing:
                result["duplicate"] += 1
                continue
            existing.add(path)
            new_paths.append(path)
            # 重新纳入用户此前移出的文件；登记为手工条目，刷新后仍保留
            self._excluded_paths.discard(path)
            self._manual_paths.add(path)
            self._preserve_status.pop(path, None)
            result["added"] += 1
        if new_paths:
            self._decrypted_names = decrypted_names
            self._add_cards([self._make_card(p) for p in new_paths])
        return result

    def _remove_completed(self):
        "\u79fb\u9664\u300c\u5df2\u89e3\u5bc6\u300d\u5361\u7247\uff1a\u53ea\u6e05\u89c6\u56fe\uff0c\u6587\u4ef6\u4ecd\u5728\u78c1\u76d8\u3002\n\n        \u5237\u65b0\u5217\u8868\u65f6\u8fd9\u4e9b\u6587\u4ef6\u5e94\u91cd\u65b0\u626b\u63cf\u5e76\u6309\u8f93\u51fa\u76ee\u5f55\u5b9e\u51b5\u663e\u793a\uff08\u5df2\u89e3\u5bc6\uff09\uff0c\u56e0\u6b64\n        \u4e0d\u767b\u8bb0\u6392\u9664\u8def\u5f84\u3001\u4e5f\u4e0d\u6e05\u6389\u624b\u5de5\u6dfb\u52a0\u6807\u8bb0\u3002\u6b64\u524d\u4e0e\u300c\u79fb\u51fa\u5217\u8868\u300d\u5171\u7528\n        ``_on_card_removed`` \u7684\u6392\u9664\u903b\u8f91\uff0c\u5bfc\u81f4\u5237\u65b0\u540e\u5217\u8868\u957f\u671f\u7f3a\u6587\u4ef6\uff0c\u53ea\u6709\n        \u91cd\u542f\uff08\u6392\u9664\u8868\u6e05\u7a7a\uff09\u624d\u91cd\u65b0\u51fa\u73b0\u3002\n"
        self._view_only_removal = True
        try:
            self._remove_cards([c for c in self._cards if c.status == "success"])
        finally:
            self._view_only_removal = False

    # ------------------------------------------------------------ 右键菜单
    def _show_card_menu(self, card, pos):
        "\u5361\u7247\u53f3\u952e\u83dc\u5355\uff1a\u5220\u9664\u6587\u4ef6 / \u79fb\u51fa\u5217\u8868\u3002"
        menu = RoundMenu(parent=self.window())
        del_act = Action(FluentIcon.DELETE, self.tr("Delete file"))
        del_act.triggered.connect(lambda: self._delete_file(card))
        menu.addAction(del_act)
        rm_act = Action(FluentIcon.CLOSE, self.tr("Remove from list"))
        rm_act.triggered.connect(lambda: self._remove_from_list(card))
        menu.addAction(rm_act)
        menu.exec(card.mapToGlobal(pos))

    def _delete_file(self, card):
        "\u5220\u9664\u6587\u4ef6\uff1a\u4ece\u78c1\u76d8\u5220\u9664\u5e76\u79fb\u9664\u5361\u7247\uff08\u5237\u65b0\u540e\u4e0d\u518d\u51fa\u73b0\uff09\u3002"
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

    def _remove_from_list(self, card):
        "\u4ec5\u79fb\u51fa\u5217\u8868\uff1a\u4e0d\u52a8\u78c1\u76d8\u6587\u4ef6\uff08\u5237\u65b0\u540e\u56e0\u6587\u4ef6\u4ecd\u5728\u8f93\u5165\u76ee\u5f55\u4f1a\u91cd\u65b0\u51fa\u73b0\uff09\u3002"
        name = os.path.basename(card.file_path)
        self._remove_card(card)
        signalBus.log_emitted.emit(
            self.tr(
                "Removed from list: %1 (the file is kept and will not appear after refresh)"
            ).replace("%1", name),
            "info",
        )

    def get_file_paths(self) -> list[str]:
        return [c.file_path for c in self._cards]

    # ------------------------------------------------------------ 状态回调
    def _on_file_started(self, path: str):
        # 渐进填充期间目标卡片可能尚未建出：状态写入快照供 _make_card 继承，
        # 避免「重建中刷新 + 转换完成」把状态永久弄丢
        if self._filling:
            self._preserve_status[path] = "running"
        for card in self._cards:
            if card.file_path == path:
                card.set_status("running")
                break
        # 仅刷新右上角状态分布与计数，不重排网格——避免每转换一个文件整页卡片跳动
        self._update_count()

    def _on_file_finished(self, path: str, success: bool):
        status = "success" if success else "failed"
        if self._filling:
            self._preserve_status[path] = status
        for card in self._cards:
            if card.file_path == path:
                card.set_status(status)
                break
        # 仅刷新右上角状态分布与计数，不重排网格——避免每转换一个文件整页卡片跳动
        self._update_count()

    def _on_file_cancelled(self, path: str):
        "\u7528\u6237\u505c\u6b62\u4efb\u52a1\uff1a\u672a\u5904\u7406\u5b8c\u7684\u6587\u4ef6\uff08\u5904\u7406\u4e2d + \u6392\u961f\u4e2d\uff09\u56de\u9000\u4e3a\u300c\u5f85\u89e3\u5bc6\u300d\u3002"
        if self._filling:
            self._preserve_status[path] = "pending"
        for card in self._cards:
            if card.file_path == path:
                card.set_status("pending")
                break
        self._update_count()

    def _on_conversion_finished(self, *_):
        "\u6574\u6279\u8f6c\u6362\u7ed3\u675f\u540e\u7edf\u4e00\u91cd\u6392\u4e00\u6b21\uff1a\u5df2\u89e3\u5bc6\u6c89\u5e95\u3001\u672a\u89e3\u5bc6\u5728\u4e0a\u3002\n\n        \u8f6c\u6362\u8fc7\u7a0b\u4e2d\u9010\u6587\u4ef6\u53ea\u66f4\u65b0\u72b6\u6001\u4e0e\u8ba1\u6570\u3001\u4e0d\u91cd\u6392\u6574\u9875\uff08\u907f\u514d\u8df3\u52a8\uff09\uff1b\n        \u6574\u6279\u7ed3\u675f\u65f6\u4e00\u6b21\u6027\u6309\u72b6\u6001\u6392\u5e8f\uff0c\u628a\u5df2\u89e3\u5bc6\u5361\u7247\u96c6\u4e2d\u5230\u5217\u8868\u4e0b\u65b9\u3002\n"
        self._relayout()
