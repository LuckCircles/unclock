"\u97f3\u4e50\u6587\u4ef6\u540e\u7f00 \u2192 \u5e73\u53f0\u56fe\u6807\uff08\u7eaf\u540e\u7f00\u6620\u5c04\uff0c\u4e0d\u4f9d\u8d56 UI)\u3002\n\n\u56fe\u6807\u4ee5\u5b98\u65b9 ``FluentIconBase`` \u679a\u4e3e ``PlatformIcon`` \u8868\u793a\uff0c\u5176 ``path()``\n\u8fd4\u56de ``:/img/<name>.png`` qrc \u8def\u5f84\u4f9b\u7ec4\u4ef6\u4f7f\u7528\u3002\n\u5e73\u53f0\u5f52\u5c5e\u4f9d\u636e\uff1a``um --supported-ext`` \u8f93\u51fa + um.exe \u5185\u7f6e\u7b97\u6cd5\u5305\n\uff08ncm / qmc / kgm / xiami / ximalaya\uff09\u4e0e\u5b98\u65b9\u652f\u6301\u683c\u5f0f\u6e05\u5355\u3002\n\n\u8bf4\u660e\uff1a\n- ``vpr`` / ``vpr.flac`` \u8d70 um \u7684 kgm \u89e3\u7801\u5668\uff08Viper \u4e3a\u9177\u72d7\u54c1\u724c\uff09\uff0c\u5f52\u9177\u72d7\uff1b\n- um v0.2.20 \u65e0\u72ec\u7acb\u7684\u6c7d\u6c34\u97f3\u4e50\u89e3\u7801\u5668\uff0cQISHUI \u56fe\u6807\u6682\u9884\u7559\u3001\u672a\u7ed1\u5b9a\u540e\u7f00\uff1b\n- ``xm`` \u7531 xiami / ximalaya \u5171\u540c\u652f\u6301\uff0c\u6309\u7528\u6237\u7ea6\u5b9a\uff08XM = \u559c\u9a6c\u62c9\u96c5\uff09\u5f52\u559c\u9a6c\u62c9\u96c5\uff1b\n- \u672a\u547d\u4e2d\u4efb\u4f55\u5e73\u53f0\uff08\u660e\u6587\u97f3\u9891\u7b49\uff09\u8fd4\u56de None\uff0c\u7531 TaskCard \u753b\u9ed8\u8ba4\u97f3\u4e50\u56fe\u6807\u3002\n"

from .icon import PlatformIcon

# 平台图标（官方 FluentIconBase 枚举成员）
QQ_MUSIC = PlatformIcon.QQ_MUSIC
NETEASE_CLOUD = PlatformIcon.NETEASE_CLOUD
KUGOU = PlatformIcon.KUGOU
KUWO = PlatformIcon.KUWO
XIMALAYA = PlatformIcon.XIMALAYA
QISHUI = PlatformIcon.QISHUI  # 预留：um 当前无独立汽水格式

# 后缀（含前导点，小写）→ 图标资源名。
# 复合后缀（.kgm.flac / .vpr.flac）必须与短后缀共存，由最长匹配仲裁。
_SUFFIX_TO_ICON = {
    # ---------------- QQ 音乐（qmc 解码器） ----------------
    # QMCv1
    ".qmc0": QQ_MUSIC,
    ".qmc2": QQ_MUSIC,
    ".qmc3": QQ_MUSIC,
    ".qmc4": QQ_MUSIC,
    ".qmc6": QQ_MUSIC,
    ".qmc8": QQ_MUSIC,
    ".qmcflac": QQ_MUSIC,
    ".qmcogg": QQ_MUSIC,
    ".tkm": QQ_MUSIC,
    ".mmp4": QQ_MUSIC,
    # QMCv2 PC / Android / Mac 客户端
    ".mflac": QQ_MUSIC,
    ".mflac0": QQ_MUSIC,
    ".mflac1": QQ_MUSIC,
    ".mflac2": QQ_MUSIC,
    ".mflaca": QQ_MUSIC,
    ".mflach": QQ_MUSIC,
    ".mflacl": QQ_MUSIC,
    ".mflacm": QQ_MUSIC,
    ".mgg": QQ_MUSIC,
    ".mgg0": QQ_MUSIC,
    ".mgg1": QQ_MUSIC,
    ".mgg2": QQ_MUSIC,
    ".mgga": QQ_MUSIC,
    ".mggh": QQ_MUSIC,
    ".mggl": QQ_MUSIC,
    ".mggm": QQ_MUSIC,
    # Moo 音乐（bkc*，腾讯系，走 qmc 解码器）
    ".bkcape": QQ_MUSIC,
    ".bkcflac": QQ_MUSIC,
    ".bkcm4a": QQ_MUSIC,
    ".bkcmp3": QQ_MUSIC,
    ".bkcogg": QQ_MUSIC,
    ".bkcwav": QQ_MUSIC,
    ".bkcwma": QQ_MUSIC,
    # QQ 音乐 hex 伪装后缀（flac / m4a / mp3 / ogg / wav 的 ASCII hex）
    ".666c6163": QQ_MUSIC,
    ".6d3461": QQ_MUSIC,
    ".6d7033": QQ_MUSIC,
    ".6f6767": QQ_MUSIC,
    ".776176": QQ_MUSIC,
    # QQ 音乐 Tm 格式
    ".tm0": QQ_MUSIC,
    ".tm2": QQ_MUSIC,
    ".tm3": QQ_MUSIC,
    ".tm6": QQ_MUSIC,
    # ---------------- 网易云音乐（ncm 解码器） ----------------
    ".ncm": NETEASE_CLOUD,
    # ---------------- 酷狗音乐（kgm 解码器，含 Viper/vpr） ----------------
    ".kgm": KUGOU,
    ".kgma": KUGOU,
    ".kgg": KUGOU,
    ".kgm.flac": KUGOU,
    ".vpr": KUGOU,
    ".vpr.flac": KUGOU,
    # ---------------- 酷我音乐（kwm） ----------------
    ".kwm": KUWO,
    # ---------------- 喜马拉雅（ximalaya / xiami 解码器） ----------------
    ".x2m": XIMALAYA,
    ".x3m": XIMALAYA,
    ".xm": XIMALAYA,
}

# 按后缀长度降序：保证 .kgm.flac 先于 .flac、.mflac1 先于 .mflac 命中
_SORTED_SUFFIXES = sorted(_SUFFIX_TO_ICON, key=len, reverse=True)


def platform_icon(path) -> PlatformIcon | None:
    "\u8fd4\u56de\u6587\u4ef6\u5bf9\u5e94\u7684\u5e73\u53f0\u56fe\u6807\uff08``PlatformIcon`` \u679a\u4e3e\uff09\uff1b\u65e0\u5e73\u53f0\u56fe\u6807\u8fd4\u56de None\u3002\n\n    \u4ec5\u505a\u5b57\u7b26\u4e32\u540e\u7f00\u5224\u5b9a\uff0c\u4e0d\u8bbf\u95ee\u78c1\u76d8\u3001\u4e0d\u4f9d\u8d56 UI\uff0c\u53ef\u5728\u4efb\u610f\u5c42\u8c03\u7528\u3002\n    \u8fd4\u56de\u503c\u53ef\u76f4\u63a5\u4f20\u7ed9\u63a5\u53d7 ``FluentIconBase`` \u7684\u7ec4\u4ef6\uff0c\u6216\u7528 ``.path()`` \u53d6 ``:/`` \u8def\u5f84\u3002\n"
    lower = str(path).lower()
    for suffix in _SORTED_SUFFIXES:
        if lower.endswith(suffix):
            return _SUFFIX_TO_ICON[suffix]
    return None
