"\u914d\u7f6e\u9875\u9762 \u2014\u2014 \u8def\u5f84\u4e0e\u8f6c\u6362\u9009\u9879\u8bbe\u7f6e\u3002"

from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QFileDialog
from qfluentwidgets import (
    ComboBoxSettingCard,
    FluentIcon,
    InfoBar,
    PushSettingCard,
    SettingCard,
    SettingCardGroup,
    SpinBox,
    SwitchSettingCard,
    ToolTipFilter,
    ToolTipPosition,
    qconfig,
    setTheme,
)

from ..common.config import CONVERSION_OPTIONS, cfg
from ..common.encoder_probe import probe_encoders, supported_hint
from ..common.i18n import translate_ui
from ..common.signal_bus import signalBus
from ..components.interface import Interface


class SpinBoxSettingCard(SettingCard):
    "\u5e26 Fluent \u6570\u5b57\u8f93\u5165\u6846\u7684\u8bbe\u7f6e\u5361\uff08\u5e93\u91cc\u53ea\u6709\u6ed1\u5757\u5361\uff0c\u65e0\u6cd5\u8868\u8fbe 0/\u8d1f\u6570\u53d6 CPU \u6838\u6570\uff09\u3002"

    def __init__(self, config_item, icon, title, content, minimum, maximum, parent=None):
        super().__init__(icon, title, content, parent)
        self.configItem = config_item
        self.spinBox = SpinBox(self)
        self.spinBox.setRange(minimum, maximum)
        self.spinBox.setValue(int(config_item.value))
        self.spinBox.setFixedWidth(120)
        # hBoxLayout 末尾已有 stretch，追加控件即靠右对齐，与 SwitchSettingCard 一致
        self.hBoxLayout.addWidget(self.spinBox, 0, Qt.AlignRight)
        self.hBoxLayout.addSpacing(16)
        self.spinBox.valueChanged.connect(self._on_value_changed)

    def _on_value_changed(self, value: int):
        qconfig.set(self.configItem, value)


class UniformPushSettingCard(PushSettingCard):
    "\u7edf\u4e00\u9ad8\u5ea6\u7684\u300c\u9009\u62e9\u8def\u5f84\u300d\u5361\u3002\n\n    \u5e93\u5185 ``SettingCard`` \u6309\u6784\u9020\u65f6 content \u662f\u5426\u4e3a\u7a7a\u4e00\u6b21\u6027 ``setFixedHeight(70/50)``\uff0c\n    \u8def\u5f84\u5361\u521d\u59cb content \u4e3a\u7a7a\u9042\u56fa\u5b9a\u4e3a 50\uff0c\u4e0e\u76f8\u90bb 70 \u9ad8\u7684\u5361\u6df7\u6392\u65f6\u9ad8\u4f4e\u4e0d\u9f50\u3002\n    \u8fd9\u91cc\u56fa\u5b9a 70\uff0c\u5e76\u5728\u7a7a\u8def\u5f84\u65f6\u7528\u300c\u672a\u9009\u62e9\u8def\u5f84\u300d\u5360\u4f4d\uff0c\u4fdd\u8bc1\u6240\u6709\u5361\u9ad8\u5ea6\u4e0e\u6587\u6848\u8282\u594f\u4e00\u81f4\u3002\n"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setFixedHeight(70)
        # 保留构造时传入的路径（config.py 已回退到 tools/ 内的 exe），不能在这里清空
        self._path = self.contentLabel.text() or ""
        self._refresh_content()

    def setContent(self, content: str):
        self._path = content or ""
        self._refresh_content()

    def _refresh_content(self):
        # 无路径时不留空白：显式提示「未选择路径」
        self.contentLabel.setText(self._path or self.tr("No path selected"))
        self.contentLabel.setVisible(True)


class ChineseSwitchSettingCard(SwitchSettingCard):
    "\u5f00\u5173\u6587\u6848\u4e2d\u6587\u5316\u3002\n\n    \u5e93\u5185 ``setValue`` \u4f1a\u5f3a\u5236\u5199\u56de On/Off\uff0c\u4ec5\u6784\u9020\u65f6\u8c03 setOnText/setOffText\n    \u4f1a\u5728\u9996\u6b21\u5207\u6362\u540e\u5931\u6548\uff0c\u56e0\u6b64\u8986\u76d6 setValue \u4e00\u5e76\u91cd\u8bbe\u4e2d\u6587\u6587\u6848\u3002\n"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_switch_text()

    def _apply_switch_text(self):
        self.switchButton.setOnText(self.tr("On"))
        self.switchButton.setOffText(self.tr("Off"))

    def setValue(self, isChecked: bool):
        super().setValue(isChecked)
        self._apply_switch_text()


class SettingInterface(Interface):
    "\u914d\u7f6e\u9875\u9762\u3002"

    def __init__(self, parent=None):
        super().__init__("SettingInterface", parent)

        # ===== 外观设置 =====
        # 与转换设置统一用 ComboBoxSettingCard：绑定库内置 themeMode（枚举型
        # OptionsConfigItem），下拉项 texts 与 config.py 重排后的
        # options（AUTO/LIGHT/DARK）一一对应。qconfig.set 只写配置 + 发
        # themeChanged，另接 comboBox 信号到 setTheme 刷新全局 QSS。
        self.appearanceGroup = SettingCardGroup(self.tr("Appearance"), self.view)
        self.themeCard = ComboBoxSettingCard(
            qconfig.themeMode,
            FluentIcon.BRUSH,
            self.tr("Theme"),
            self.tr(
                "Follow system: use the system light/dark preference automatically; you can also choose manually."
            ),
            [self.tr("Follow system"), self.tr("Light"), self.tr("Dark")],
            self.appearanceGroup,
        )
        self.languageCard = ComboBoxSettingCard(
            cfg.language,
            FluentIcon.LANGUAGE,
            self.tr("Language"),
            self.tr(
                "Chinese: always use Simplified Chinese; English: always use English; Auto: follow the system language."
            ),
            ["\u4e2d\u6587", "EN", self.tr("AUTO")],
            self.appearanceGroup,
        )
        cfg.language.valueChanged.connect(self._on_language_changed)
        self.appearanceGroup.addSettingCard(self.themeCard)
        self.appearanceGroup.addSettingCard(self.languageCard)
        self.vLayout.addWidget(self.appearanceGroup)

        # ===== 基础设置 =====
        self.basicGroup = SettingCardGroup(self.tr("Basic"), self.view)
        # 解密引擎选择：选项文本顺序必须与 config.py 的 OptionsValidator 一致
        # （"um" → "um-cli-rs"）。qconfig 由卡片内部写入并持久化。
        self.engineCard = ComboBoxSettingCard(
            cfg.decrypt_engine,
            FluentIcon.COMMAND_PROMPT,
            self.tr("Decryption tool"),
            self.tr(
                "Uses the um pipeline by default; switch to the official Rust tool um-cli-rs if needed."
            ),
            ["um", "um-cli-rs"],
            self.view,
        )
        self.inputCard = UniformPushSettingCard(
            self.tr("Choose folder"),
            FluentIcon.FOLDER,
            self.tr("Input folder"),
            cfg.input_dir.value or "",
            self.view,
        )
        self.outputCard = UniformPushSettingCard(
            self.tr("Choose folder"),
            FluentIcon.FOLDER,
            self.tr("Output folder"),
            cfg.output_dir.value or "",
            self.view,
        )
        # 四项工具路径以配置为唯一真源：config.py 启动时已把 tools/ 内置 exe
        # 回退进 cfg（内置不存在则留空），构造时直接显示，不再等检测信号回填。
        # 首页检测状态与这里共用同一份 cfg 路径，避免两处显示互相打架。
        self.umPathCard = UniformPushSettingCard(
            self.tr("Choose file"),
            FluentIcon.COMMAND_PROMPT,
            self.tr("um path"),
            self._existing_path(cfg.um_path),
            self.view,
        )
        self.ffmpegPathCard = UniformPushSettingCard(
            self.tr("Choose file"),
            FluentIcon.VIDEO,
            self.tr("ffmpeg path"),
            self._existing_path(cfg.ffmpeg_path),
            self.view,
        )
        self.qmpcPathCard = UniformPushSettingCard(
            self.tr("Choose file"),
            FluentIcon.COMMAND_PROMPT,
            self.tr("qmpc-mmkv-cli path"),
            self._existing_path(cfg.qmpc_path),
            self.view,
        )
        self.umCliRsPathCard = UniformPushSettingCard(
            self.tr("Choose file"),
            FluentIcon.COMMAND_PROMPT,
            self.tr("um-cli-rs path"),
            self._existing_path(cfg.um_cli_rs_path),
            self.view,
        )
        self._tool_cards = {
            "um": (self.umPathCard, cfg.um_path),
            "ffmpeg": (self.ffmpegPathCard, cfg.ffmpeg_path),
            "qmpc": (self.qmpcPathCard, cfg.qmpc_path),
            "um_cli_rs": (self.umCliRsPathCard, cfg.um_cli_rs_path),
        }
        # 空值统一显示「未选择路径」；临时目录不选即用系统临时目录，见按钮 tooltip
        self.tempDirCard = UniformPushSettingCard(
            self.tr("Choose folder"),
            FluentIcon.FOLDER,
            self.tr("Temporary cache folder"),
            cfg.temp_dir.value or "",
            self.view,
        )
        for card in (
            self.engineCard,
            self.inputCard,
            self.outputCard,
            self.umPathCard,
            self.ffmpegPathCard,
            self.qmpcPathCard,
            self.umCliRsPathCard,
            self.tempDirCard,
        ):
            self.basicGroup.addSettingCard(card)
        self.vLayout.addWidget(self.basicGroup)

        # 「选择目录 / 选择文件」按钮提示：Fluent ToolTip（进入 300ms 显示）
        self._buttonTips = []
        for btn, tip in (
            (
                self.inputCard.button,
                self.tr("<b>Choose folder</b><br/>Set the folder containing encrypted music"),
            ),
            (
                self.outputCard.button,
                self.tr("<b>Choose folder</b><br/>Set the folder for decryption results"),
            ),
            (self.umPathCard.button, self.tr("<b>Choose file</b><br/>Specify the path to um.exe")),
            (
                self.ffmpegPathCard.button,
                self.tr("<b>Choose file</b><br/>Specify the path to ffmpeg.exe"),
            ),
            (
                self.qmpcPathCard.button,
                self.tr("<b>Choose file</b><br/>Specify the path to qmpc-mmkv-cli.exe"),
            ),
            (
                self.umCliRsPathCard.button,
                self.tr(
                    "<b>Choose file</b><br/>Specify the path to um_cli_rs.exe (used when the Rust engine is selected)"
                ),
            ),
            (
                self.tempDirCard.button,
                self.tr(
                    "<b>Choose folder</b><br/>Intermediate files are saved here; stale cache is cleared on startup; if unset, the system temporary folder is used"
                ),
            ),
        ):
            btn.setToolTip(tip)
            btn.setToolTipDuration(-1)  # 鼠标移开才隐藏
            tip_filter = ToolTipFilter(btn, showDelay=300, position=ToolTipPosition.TOP)
            btn.installEventFilter(tip_filter)
            self._buttonTips.append(tip_filter)

        # ===== 转换设置 =====
        self.convGroup = SettingCardGroup(self.tr("Conversion"), self.view)
        # 选项元数据由 common 层提供，service 与 view 共用同一份，避免参数/默认值漂移
        self._convCards: list[tuple[ComboBoxSettingCard, str, bool]] = []
        for config_item, label, arg, um_default_on in CONVERSION_OPTIONS:
            card = ComboBoxSettingCard(
                config_item,
                FluentIcon.SETTING,
                translate_ui(label),
                self._conv_hint(arg, um_default_on),
                [self.tr("No"), self.tr("Yes"), self.tr("Default")],
                self.convGroup,
            )
            self._convCards.append((card, arg, um_default_on))
            self.convGroup.addSettingCard(card)
        self.vLayout.addWidget(self.convGroup)

        # ===== 任务行为 =====
        self.behaviorGroup = SettingCardGroup(self.tr("Task behavior"), self.view)
        self.parallelCard = ChineseSwitchSettingCard(
            FluentIcon.PLAY,
            self.tr("Parallel conversion"),
            self.tr(
                "When enabled, multiple files are decrypted at once; when disabled, they are processed sequentially."
            ),
            cfg.parallel_enabled,
            self.behaviorGroup,
        )
        self.parallelCountCard = SpinBoxSettingCard(
            cfg.parallel_count,
            FluentIcon.SETTING,
            self.tr("Parallel count"),
            self.tr(
                "0 or a negative value uses the CPU core count; values above 256 are capped at 256."
            ),
            -1,
            256,
            self.behaviorGroup,
        )
        self.reconvertCard = ChineseSwitchSettingCard(
            FluentIcon.SYNC,
            self.tr("Overwrite converted files"),
            self.tr(
                "When enabled, successfully decrypted files are decrypted again; otherwise they are skipped and only pending/failed items are processed."
            ),
            cfg.reconvert_done,
            self.behaviorGroup,
        )
        for card in (self.reconvertCard, self.parallelCard, self.parallelCountCard):
            self.behaviorGroup.addSettingCard(card)
        # 并行数量仅在并行转换开启后可调；开关变化时即时联动
        self.parallelCountCard.setEnabled(bool(cfg.parallel_enabled.value))
        cfg.parallel_enabled.valueChanged.connect(self._on_parallel_enabled_changed)
        self.vLayout.addWidget(self.behaviorGroup)

        # ===== 编码设置 =====
        # 当前解密链路不转码，编码器选择先落地为策略配置；探测结果在此如实展示。
        self.encodingGroup = SettingCardGroup(self.tr("Encoding"), self.view)
        self.ffmpegEncoderCard = SettingCard(
            FluentIcon.VIDEO,
            "FFmpeg",
            self.tr("Detecting available encoders..."),
            self.encodingGroup,
        )
        self.aacCard = ComboBoxSettingCard(
            cfg.aac_encoder,
            FluentIcon.MUSIC,
            self.tr("AAC encoder"),
            self.tr(
                "Auto falls back from libfdk_aac to aac; an explicit choice must be supported by ffmpeg."
            ),
            [self.tr("Auto select"), "libfdk_aac", "aac"],
            self.encodingGroup,
        )
        self.fdkVbrCard = ChineseSwitchSettingCard(
            FluentIcon.SETTING,
            self.tr("FDK encoder: use variable bitrate (VBR)"),
            self.tr("Enabled uses VBR 5, disabled uses a fixed 192k. Only applies to libfdk_aac."),
            cfg.fdk_vbr,
            self.encodingGroup,
        )
        self.oggCard = ComboBoxSettingCard(
            cfg.ogg_encoder,
            FluentIcon.MUSIC,
            self.tr("OGG encoder"),
            self.tr(
                "Auto falls back from libopus to libvorbis; Apple devices do not support ogg natively."
            ),
            [self.tr("Auto select"), "libopus", "libvorbis"],
            self.encodingGroup,
        )
        for card in (
            self.ffmpegEncoderCard,
            self.fdkVbrCard,
            self.aacCard,
            self.oggCard,
        ):
            self.encodingGroup.addSettingCard(card)
        self.vLayout.addWidget(self.encodingGroup)

        self.vLayout.addStretch(1)

        # 信号
        # 下拉框变化仅写入 themeMode 配置，需显式 setTheme 刷新全部控件样式表
        self.themeCard.comboBox.currentIndexChanged.connect(self._on_theme_changed)
        self.inputCard.clicked.connect(self._select_input)
        self.outputCard.clicked.connect(self._select_output)
        self.umPathCard.clicked.connect(self._select_um)
        self.ffmpegPathCard.clicked.connect(self._select_ffmpeg)
        self.qmpcPathCard.clicked.connect(self._select_qmpc)
        self.umCliRsPathCard.clicked.connect(self._select_um_cli_rs)
        self.tempDirCard.clicked.connect(self._select_temp_dir)
        # 首页工具检测的逐项结果 / 汇总结果同步到路径卡：缺失即留空
        signalBus.tool_status.connect(self._on_tool_status)
        signalBus.tools_detected.connect(self._on_tools_detected)
        # 编码器探测延后到事件循环，避免构造设置页时同步启 ffmpeg 阻塞界面
        QTimer.singleShot(0, self._refresh_encoder_hint)

    @staticmethod
    def _existing_path(config_item) -> str:
        "\u914d\u7f6e\u4e2d\u7684\u5de5\u5177\u8def\u5f84\uff1a\u6587\u4ef6\u771f\u5b9e\u5b58\u5728\u624d\u8fd4\u56de\uff0c\u5426\u5219\u7a7a\u4e32\uff08\u5361\u7247\u663e\u793a\u300c\u672a\u9009\u62e9\u8def\u5f84\u300d\uff09\u3002"
        value = str(config_item.value or "")
        return value if value and Path(value).is_file() else ""

    @staticmethod
    def _conv_hint(arg: str, um_default_on: bool) -> str:
        "\u62fc\u88c5\u8f6c\u6362\u9009\u9879\u5361\u7684\u53c2\u6570\u63d0\u793a\uff1b\u72b6\u6001\u8bcd\u7ecf translate_ui \u6309\u5f53\u524d\u8bed\u8a00\u8f93\u51fa\u3002"
        state = translate_ui("on by default" if um_default_on else "off by default")
        hint = f"{translate_ui('Argument:')} {arg} · {state}"
        if um_default_on:
            # um 未提供关闭参数：明确告知用户「否」无法关闭，避免静默误导
            hint += translate_ui('(No disable argument; choosing "No" still follows the default.)')
        return hint

    def _on_language_changed(self, value=None):
        "\u8bed\u8a00\u5207\u6362\uff1a\u7ffb\u8bd1\u5668\u5728\u542f\u52a8\u65f6\u88c5\u8f7d\uff0c\u6539\u52a8\u9700\u91cd\u542f\u751f\u6548\u3002"
        InfoBar.success(
            self.tr("Settings updated"),
            self.tr("The configuration takes effect after restart"),
            duration=1500,
            parent=self,
        )

    def _on_parallel_enabled_changed(self, enabled=None):
        "\u5e76\u884c\u6570\u91cf\u968f\u5e76\u884c\u8f6c\u6362\u5f00\u5173\u542f\u7528 / \u7981\u7528\u3002"
        value = cfg.parallel_enabled.value if enabled is None else enabled
        self.parallelCountCard.setEnabled(bool(value))

    def _refresh_encoder_hint(self):
        "\u5237\u65b0 FFmpeg \u5361\u4e0a\u771f\u5b9e\u53ef\u7528\u7684\u7f16\u7801\u5668\u5217\u8868\u3002"
        available = probe_encoders(str(cfg.ffmpeg_path.value))
        self.ffmpegEncoderCard.setContent(
            f"{translate_ui('Available encoders: ')}{supported_hint(available)}"
        )

    def _on_theme_changed(self, index):
        "\u5e94\u7528\u4e3b\u9898\uff1asetTheme \u5185\u90e8\u5237\u65b0\u5168\u5c40\u6837\u5f0f\u8868\u5e76\u6301\u4e45\u5316 themeMode\u3002\n\n        \u4e0b\u62c9\u9879 userData \u5b58\u7684\u662f Theme \u679a\u4e3e\uff08ComboBoxSettingCard \u5199\u5165 options\uff09\uff1b\n        qconfig.set \u5df2\u7531\u5361\u7247\u5185\u90e8\u5148\u6267\u884c\uff0c\u8fd9\u91cc\u8865\u505a\u5168\u5c40 QSS \u5237\u65b0\u3002\n"
        if index < 0:
            return
        setTheme(self.themeCard.comboBox.itemData(index))

    def _on_tool_status(self, key: str, *_args):
        "\u68c0\u6d4b\u9010\u9879\u5230\u8fbe\uff1a\u6309\u914d\u7f6e\u5237\u65b0\u8def\u5f84\u5361\uff0c\u4e0d\u7528 READY/MISS \u6539\u5199\u663e\u793a\u3002"
        self._sync_tool_path(key)

    def _on_tools_detected(self, _report=None):
        "\u6574\u6279\u68c0\u6d4b\u7ed3\u675f\u518d\u5237\u65b0\u4e00\u6b21\uff0c\u515c\u4f4f\u9057\u6f0f\u7684\u9010\u9879\u4fe1\u53f7\u3002"
        self.refresh_tool_paths()

    def _sync_tool_path(self, key: str):
        "\u4ee5\u914d\u7f6e\u4e3a\u552f\u4e00\u771f\u6e90\uff1a\u8def\u5f84\u6587\u4ef6\u5b58\u5728\u624d\u663e\u793a\uff0c\u5426\u5219\u663e\u793a\u300c\u672a\u9009\u62e9\u8def\u5f84\u300d\u3002"
        entry = self._tool_cards.get(key)
        if entry is None:
            return
        card, config_item = entry
        card.setContent(self._existing_path(config_item))

    def refresh_tool_paths(self):
        "\u624b\u52a8\u9009\u62e9 / \u81ea\u52a8\u4e0b\u8f7d\u5199\u56de\u914d\u7f6e\u540e\u5373\u65f6\u5237\u65b0\uff0c\u4e00\u5f8b\u4ee5\u78c1\u76d8\u5b9e\u51b5\u4e3a\u51c6\u3002"
        for key in self._tool_cards:
            self._sync_tool_path(key)

    def _select_input(self):
        folder = QFileDialog.getExistingDirectory(self, self.tr("Choose the input folder"))
        if not folder:
            return
        qconfig.set(cfg.input_dir, folder)
        self.inputCard.setContent(folder)
        message = translate_ui("Input folder changed to: %1").replace("%1", folder)
        signalBus.log_emitted.emit(message, "info")
        signalBus.paths_changed.emit()

    def _select_output(self):
        folder = QFileDialog.getExistingDirectory(self, self.tr("Choose the output folder"))
        if not folder:
            return
        qconfig.set(cfg.output_dir, folder)
        self.outputCard.setContent(folder)
        message = translate_ui("Output folder changed to: %1").replace("%1", folder)
        signalBus.log_emitted.emit(message, "info")
        signalBus.paths_changed.emit()

    def _select_um(self):
        file, _ = QFileDialog.getOpenFileName(
            self, self.tr("Select um.exe"), "", "Executable (*.exe)"
        )
        if file:
            qconfig.set(cfg.um_path, file)
            self._sync_tool_path("um")
            signalBus.tool_paths_changed.emit()

    def _select_ffmpeg(self):
        file, _ = QFileDialog.getOpenFileName(
            self, self.tr("Select ffmpeg.exe"), "", "Executable (*.exe)"
        )
        if file:
            qconfig.set(cfg.ffmpeg_path, file)
            self._sync_tool_path("ffmpeg")
            QTimer.singleShot(0, self._refresh_encoder_hint)
            signalBus.tool_paths_changed.emit()

    def _select_qmpc(self):
        file, _ = QFileDialog.getOpenFileName(
            self, self.tr("Select qmpc-mmkv-cli.exe"), "", "Executable (*.exe)"
        )
        if file:
            qconfig.set(cfg.qmpc_path, file)
            self._sync_tool_path("qmpc")
            signalBus.tool_paths_changed.emit()

    def _select_um_cli_rs(self):
        file, _ = QFileDialog.getOpenFileName(
            self, self.tr("Select um_cli_rs.exe"), "", "Executable (*.exe)"
        )
        if file:
            qconfig.set(cfg.um_cli_rs_path, file)
            self._sync_tool_path("um_cli_rs")
            signalBus.tool_paths_changed.emit()

    def _select_temp_dir(self):
        folder = QFileDialog.getExistingDirectory(
            self, self.tr("Choose the temporary cache folder"), cfg.temp_dir.value or ""
        )
        if not folder:
            return
        qconfig.set(cfg.temp_dir, folder)
        self.tempDirCard.setContent(folder)
        message = translate_ui("Temporary cache folder set to: %1").replace("%1", folder)
        signalBus.log_emitted.emit(message, "info")
