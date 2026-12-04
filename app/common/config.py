"\u5168\u5c40\u914d\u7f6e \u2014 \u57fa\u4e8e qfluentwidgets QConfig\u3002"

import json
import sys
from pathlib import Path

from qfluentwidgets import (
    ConfigItem,
    OptionsConfigItem,
    OptionsValidator,
    QConfig,
    Theme,
    qconfig,
)


def _detect_project_root() -> Path:
    "\u8fd0\u884c\u65f6\u9879\u76ee\u6839\u76ee\u5f55\uff1aNuitka standalone \u7528 exe \u6240\u5728\u76ee\u5f55\uff0c\u5f00\u53d1\u6a21\u5f0f\u7528\u6e90\u7801\u8def\u5f84\u3002"
    main = sys.modules.get("__main__")
    if main is not None and getattr(main, "__compiled__", False):
        # 打包后 sys.executable = .dist/音乐解锁工具.exe，parent = .dist/
        return Path(sys.executable).resolve().parent
    # 开发模式: app/common/config.py → parents[2] = 项目根
    return Path(__file__).resolve().parents[2]


PROJECT_ROOT = _detect_project_root()

# 临时缓存根目录：默认落在项目 cache/，启动时只清理其中本工具创建的 umrs-* 残留
_DEFAULT_TEMP_DIR = str(PROJECT_ROOT / "cache")

# 运行时配置文件（已 gitignore，不纳入版本管理）
CONFIG_PATH = str(PROJECT_ROOT / "config.json")


def _detect_system_language() -> str:
    "\u6309\u7cfb\u7edf\u8bed\u8a00\u751f\u6210\u9ed8\u8ba4\u754c\u9762\u8bed\u8a00\uff1b\u975e\u4e2d\u82f1\u6587\u56de\u9000\u300c\u81ea\u52a8\u300d\u3002"
    try:
        from PySide6.QtCore import QLocale

        language = QLocale.system().language()
        if language == QLocale.Language.Chinese:
            return "zh"
        if language == QLocale.Language.English:
            return "en"
    except Exception:
        pass
    return "auto"


def _detect_system_theme_color() -> str:
    "\u8bfb\u53d6 Windows \u7cfb\u7edf\u5f3a\u8c03\u8272\uff0c\u8fd4\u56de #AARRGGBB\uff1b\u4e0d\u53ef\u7528\u65f6\u56de\u9000\u5e93\u9ed8\u8ba4\u8272\u3002"
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\DWM") as key:
            value, _ = winreg.QueryValueEx(key, "AccentColor")
        if isinstance(value, int):
            # DWM 存储为 0xAABBGGRR，转换为 #AARRGGBB
            argb = (
                (value & 0xFF000000)
                | ((value & 0x000000FF) << 16)
                | (value & 0x0000FF00)
                | ((value & 0x00FF0000) >> 16)
            )
            return f"#{argb:08X}"
    except Exception:
        pass

    # 非 Windows / 注册表不可用时，若已有 GUI 应用则取 Qt 调色板
    try:
        from PySide6.QtGui import QColor, QGuiApplication, QPalette

        app = QGuiApplication.instance()
        if app is not None:
            role = getattr(QPalette.ColorRole, "Accent", QPalette.ColorRole.Highlight)
            color = app.palette().color(role)
            if color.isValid():
                return color.name(QColor.HexArgb)
    except Exception:
        pass
    return "#ff009faa"


class Config(QConfig):
    "\u5e94\u7528\u914d\u7f6e\u9879\u96c6\u5408\u3002"

    # ===== 外观：语言（自动 / 中文 / 英文） =====
    # 主题模式与主题色是 QConfig 全局项，下方并入 Appearance 分组；
    # 字体不做自定义，不写入配置文件。
    language = OptionsConfigItem(
        "Appearance",
        "language",
        "auto",
        OptionsValidator(["zh", "en", "auto"]),
        restart=True,
    )

    # ===== 基础设置：与设置页「基础设置」一一对应 =====
    # 解密引擎（默认 um / 官方 um-cli-rs）
    decrypt_engine = OptionsConfigItem(
        "Basic",
        "decrypt_engine",
        "um",
        OptionsValidator(["um", "um-cli-rs"]),
    )
    # 输入 / 输出目录
    input_dir = ConfigItem("Basic", "input_dir", "")
    output_dir = ConfigItem("Basic", "output_dir", "")
    # 外部可执行文件
    um_path = ConfigItem("Basic", "um_path", "")
    ffmpeg_path = ConfigItem("Basic", "ffmpeg_path", "")
    qmpc_path = ConfigItem("Basic", "qmpc_path", "")
    # Rust 版解密引擎（官方 um-conv 使用的离线解密核心）；在设置页选择
    # um-cli-rs 后由 common/rust_decrypt.py 按官方流程驱动。
    um_cli_rs_path = ConfigItem("Basic", "um_cli_rs_path", "")
    # 临时缓存目录（借鉴官方 um-conv 的 tempDir）：um-cli-rs 解密中间文件放这里；
    # 默认项目 cache/，每次启动清理 umrs-* 残留；空字符串表示系统临时目录。
    # 键名由旧版 Basic/temp_dir 改为 Basic/temp_cache_dir，加载时自动迁移。
    temp_dir = ConfigItem("Basic", "temp_cache_dir", _DEFAULT_TEMP_DIR)

    # ===== 转换选项（三态：否 / 是 / 默认） =====
    remove_source = OptionsConfigItem(
        "Conversion", "remove_source", "default", OptionsValidator(["no", "yes", "default"])
    )
    verbose = OptionsConfigItem(
        "Conversion", "verbose", "default", OptionsValidator(["no", "yes", "default"])
    )
    overwrite = OptionsConfigItem(
        "Conversion", "overwrite", "default", OptionsValidator(["no", "yes", "default"])
    )
    watch = OptionsConfigItem(
        "Conversion", "watch", "default", OptionsValidator(["no", "yes", "default"])
    )
    update_metadata = OptionsConfigItem(
        "Conversion", "update_metadata", "default", OptionsValidator(["no", "yes", "default"])
    )
    skip_noop = OptionsConfigItem(
        "Conversion", "skip_noop", "default", OptionsValidator(["no", "yes", "default"])
    )

    # ===== 任务行为与编码：与六项三态选项同属 Conversion 组 =====
    # 覆盖已转换：重新处理已完成（成功）的文件，关闭则自动跳过已完成文件
    reconvert_done = ConfigItem("Conversion", "reconvert_done", False)
    # 默认关闭并发以保持既有串行行为；开启后 0/负数自动取 CPU 核数（上限 256）
    parallel_enabled = ConfigItem("Conversion", "parallel_enabled", False)
    parallel_count = ConfigItem("Conversion", "parallel_count", 0)

    # 编码设置：当前解密链路不转码，先落地策略配置供后续使用
    aac_encoder = OptionsConfigItem(
        "Conversion",
        "aac_encoder",
        "auto",
        OptionsValidator(["auto", "libfdk_aac", "aac"]),
    )
    fdk_vbr = ConfigItem("Conversion", "fdk_vbr", True)
    ogg_encoder = OptionsConfigItem(
        "Conversion",
        "ogg_encoder",
        "auto",
        OptionsValidator(["auto", "libopus", "libvorbis"]),
    )


cfg = Config()

# 外部工具 key → 展示名：service 下载与 view 弹窗共用，避免两处硬编码漂移。
TOOL_LABELS = {
    "um": "um.exe",
    "ffmpeg": "ffmpeg.exe",
    "qmpc": "qmpc-mmkv-cli.exe",
    "um_cli_rs": "um_cli_rs.exe",
}

# 主题模式 / 主题色并入 Appearance 分组（库按 item.key 读写，不依赖固定分组名）。
qconfig.themeMode.group = "Appearance"
qconfig.themeColor.group = "Appearance"

# 转换选项元数据：service 据此构建 um 参数、view 据此生成设置卡片，
# 避免两层各自硬编码。`um_default_on` 为该参数在 um v0.2.20 中的默认值
# （见 `um.exe --help`）；um 未提供这些参数的关闭形式，故「否」只能不传参。
CONVERSION_OPTIONS = (
    (cfg.remove_source, "Delete source file", "--rs", False),
    (cfg.verbose, "Verbose output", "-V", False),
    (cfg.overwrite, "Overwrite output", "--overwrite", False),
    (cfg.watch, "Watch input folder", "--watch", False),
    (cfg.update_metadata, "Update cover art", "--update-metadata", False),
    (cfg.skip_noop, "Skip no-op decoders", "-n", True),
)

# ===== 配置文件展示顺序 =====
# qconfig.save() 按 ConfigItem 属性名排序写 JSON，导致分组顺序随属性名漂移。
# 这里固定为三组：外观 / 基础 / 转换。
_CONFIG_GROUP_ORDER = ("Appearance", "Basic", "Conversion")
_CONFIG_KEY_ORDER = {
    "Appearance": ("ThemeMode", "ThemeColor", "language"),
    "Basic": (
        "decrypt_engine",
        "input_dir",
        "output_dir",
        "um_path",
        "ffmpeg_path",
        "qmpc_path",
        "um_cli_rs_path",
        "temp_cache_dir",
    ),
    "Conversion": (
        "remove_source",
        "verbose",
        "overwrite",
        "watch",
        "update_metadata",
        "skip_noop",
        "reconvert_done",
        "parallel_enabled",
        "parallel_count",
        "aac_encoder",
        "fdk_vbr",
        "ogg_encoder",
    ),
}


def _reorder_config_file() -> None:
    "\u628a config.json \u91cd\u6392\u4e3a\u56fa\u5b9a\u987a\u5e8f\uff1b\u672a\u77e5\u5206\u7ec4/\u952e\u4fdd\u7559\uff0c\u907f\u514d\u5347\u7ea7\u540e\u4e22\u914d\u7f6e\u3002"
    try:
        with open(CONFIG_PATH, encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return
    if not isinstance(data, dict):
        return

    # 字体不做自定义：移除历史字体配置；主题项已并入 Appearance。
    legacy = data.get("QFluentWidgets")
    if isinstance(legacy, dict):
        legacy.pop("FontFamilies", None)
        if not legacy:
            data.pop("QFluentWidgets", None)

    ordered = {}
    for group in _CONFIG_GROUP_ORDER:
        section = data.get(group)
        if not isinstance(section, dict):
            continue
        preferred = _CONFIG_KEY_ORDER.get(group, ())
        ordered[group] = {key: section[key] for key in preferred if key in section}
        for key, value in section.items():
            if key not in ordered[group]:
                ordered[group][key] = value
    for group, section in data.items():
        if group not in ordered:
            ordered[group] = section

    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(ordered, f, ensure_ascii=False, indent=4)
    except OSError:
        pass  # 顺序调整失败不影响程序运行


# 统一收口写盘：设置卡片内部 qconfig.set(..., save=True) 也走这里，
# 保证运行中改配置后文件顺序依然规整。
_original_qconfig_save = qconfig.save


def _save_config_ordered() -> None:
    _original_qconfig_save()
    _reorder_config_file()


qconfig.save = _save_config_ordered

# ===== 旧版 JSON 迁移映射 =====
# 分组规整后保留用户已有配置：当前 ConfigItem → 若干历史 (分组, 键)。
# 新结构已存在对应键时不覆盖，避免重复启动把用户新值改回去。
_LEGACY_ITEM_KEYS = (
    (cfg.language, (("General", "language"),)),
    (qconfig.themeMode, (("QFluentWidgets", "ThemeMode"),)),
    (qconfig.themeColor, (("QFluentWidgets", "ThemeColor"),)),
    (cfg.decrypt_engine, (("Engine", "decrypt_engine"), ("Conversion", "decrypt_engine"))),
    (cfg.input_dir, (("Paths", "input_dir"), ("Basic", "input_dir"))),
    (cfg.output_dir, (("Paths", "output_dir"), ("Basic", "output_dir"))),
    (cfg.um_path, (("Tools", "um_path"), ("Basic", "um_path"))),
    (cfg.ffmpeg_path, (("Tools", "ffmpeg_path"), ("Basic", "ffmpeg_path"))),
    (cfg.qmpc_path, (("Tools", "qmpc_path"), ("Basic", "qmpc_path"))),
    (cfg.um_cli_rs_path, (("Tools", "um_cli_rs_path"), ("Basic", "um_cli_rs_path"))),
    (cfg.temp_dir, (("Paths", "temp_cache_dir"), ("Basic", "temp_dir"))),
    (cfg.parallel_enabled, (("TaskBehavior", "parallel_enabled"),)),
    (cfg.parallel_count, (("TaskBehavior", "parallel_count"),)),
    (cfg.reconvert_done, (("TaskBehavior", "reconvert_done"),)),
    (cfg.aac_encoder, (("Encoding", "aac_encoder"),)),
    (cfg.fdk_vbr, (("Encoding", "fdk_vbr"),)),
    (cfg.ogg_encoder, (("Encoding", "ogg_encoder"),)),
)


def _read_raw_config() -> dict:
    "\u8bfb\u53d6 qconfig.load \u4e4b\u524d\u7684\u539f\u59cb JSON\uff0c\u4f9b\u5206\u7ec4\u8fc1\u79fb\u4f7f\u7528\u3002"
    try:
        with open(CONFIG_PATH, encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


_LEGACY_OPTION_VALUES = {
    "\u4e2d\u6587": "zh",
    "\u82f1\u6587": "en",
    "\u81ea\u52a8": "auto",
    "\u5426": "no",
    "\u662f": "yes",
    "\u9ed8\u8ba4": "default",
    "\u81ea\u52a8\u9009\u62e9": "auto",
}


def _migrate_legacy_option_values(raw: dict) -> bool:
    "\u628a\u65e7\u7248\u4e2d\u6587\u9009\u9879\u503c\u6539\u5199\u4e3a ASCII \u6807\u8bc6\uff1b\u8fd4\u56de\u662f\u5426\u53d1\u751f\u8fc1\u79fb\u3002"
    migrated = False
    for section in raw.values():
        if not isinstance(section, dict):
            continue
        for key, value in section.items():
            mapped = _LEGACY_OPTION_VALUES.get(value) if isinstance(value, str) else None
            if mapped is None:
                continue
            section[key] = mapped
            migrated = True
    return migrated


def _migrate_legacy_config(raw: dict) -> bool:
    "\u628a\u5386\u53f2\u5206\u7ec4/\u952e\u540d\u7684\u503c\u8fc1\u5165\u65b0\u7ed3\u6784\uff1b\u8fd4\u56de\u662f\u5426\u6709\u8fc1\u79fb\u53d1\u751f\u3002"
    migrated = False
    for item, old_keys in _LEGACY_ITEM_KEYS:
        new_section = raw.get(item.group)
        if isinstance(new_section, dict) and item.key in new_section:
            continue  # 新键已落盘，用户显式设置优先

        for old_group, old_key in old_keys:
            old_section = raw.get(old_group)
            if not isinstance(old_section, dict) or old_key not in old_section:
                continue
            value = old_section[old_key]
            if value is None or value == item.defaultValue:
                continue
            try:
                # 主题色 / 主题模式需先反序列化为 QColor / Theme
                value = item.serializer.deserialize(value)
            except (TypeError, ValueError):
                continue
            qconfig.set(item, value, save=False)
            migrated = True
            break
    return migrated


# 默认可执行文件位于项目根目录 tools/ 目录（与 app/ 同级）
_DEFAULT_UM = str(PROJECT_ROOT / "tools" / "um.exe")
_DEFAULT_FFMPEG = str(PROJECT_ROOT / "tools" / "ffmpeg.exe")
_DEFAULT_QMPC = str(PROJECT_ROOT / "tools" / "qmpc-mmkv-cli.exe")
_DEFAULT_UM_CLI_RS = str(PROJECT_ROOT / "tools" / "um_cli_rs.exe")

# 加载前先记录配置文件是否存在（不依赖 qconfig.load 是否创建文件的实现细节），
# 供下方「首次运行生成」判断
_config_existed = Path(CONFIG_PATH).exists()
_raw_config = _read_raw_config() if _config_existed else {}
_values_migrated = _migrate_legacy_option_values(_raw_config)
if _values_migrated:
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(_raw_config, f, ensure_ascii=False, indent=4)
    except OSError:
        pass

# 无配置文件：外观默认值取系统语言 / 系统强调色，而不是写死值。
if not _config_existed:
    qconfig.set(cfg.language, _detect_system_language(), save=False)
    qconfig.set(qconfig.themeMode, Theme.AUTO, save=False)
    qconfig.set(qconfig.themeColor, _detect_system_theme_color(), save=False)

qconfig.load(CONFIG_PATH, cfg)

# 字体不做自定义：无论旧配置是否带字体项，都回到库默认，且不写入文件。
qconfig.set(qconfig.fontFamilies, qconfig.fontFamilies.defaultValue, save=False)

_config_migrated = _migrate_legacy_config(_raw_config)

# 主题切换选项顺序：跟随系统 / 浅色 / 深色
# 库默认顺序为 LIGHT/DARK/AUTO，这里重排为 AUTO/LIGHT/DARK 以匹配界面呈现；
# OptionsSettingCard 依据 themeMode.options 顺序配对文本，值本身是 Theme 枚举不受影响。
qconfig.themeMode.validator.options = [Theme.AUTO, Theme.LIGHT, Theme.DARK]

# 自动检测：仅在「尚未配置」或「已配置路径失效」时回退到内置工具。
# 用户显式设置且当前有效的外部路径必须保留——此前无条件覆盖会让设置页
# 选的 um/ffmpeg/qmpc 路径在重启后失效（打包产物里用户也无法移除内置 exe）。
# 内置 exe 不存在时把配置留空（而不是写一条不存在的占位路径）：设置页显示
# 「未选择路径」、首页检测落 MISS，两处与磁盘实况一致。
# 仅在内存中覆盖（save=False），是否落盘由下方「首次运行生成」统一决定，
# 避免启动时重复写盘、也避免覆盖用户已保存的目录等配置。
for item, default_path in (
    (cfg.um_path, _DEFAULT_UM),
    (cfg.ffmpeg_path, _DEFAULT_FFMPEG),
    (cfg.qmpc_path, _DEFAULT_QMPC),
    (cfg.um_cli_rs_path, _DEFAULT_UM_CLI_RS),
):
    current = item.value if isinstance(item.value, str) else ""
    if current and Path(current).is_file():
        continue  # 尊重用户已配置且有效的路径
    qconfig.set(item, default_path if Path(default_path).is_file() else "", save=False)

# 首次运行生成默认配置；旧结构迁移后也立即写回新结构（旧分组/键会被移除）。
# 输入/输出目录为空；四个 exe 指向项目根 tools/（上方已探测）；其余取默认值。
if not _config_existed or _config_migrated:
    try:
        qconfig.save()
    except OSError as exc:
        # 写盘失败不致命：程序仍可以内存中的值运行
        print(f"[config] Failed to save the config file: {exc}")

# 即使本次没有迁移，也在启动时把磁盘上的顺序规整一次。
_reorder_config_file()
