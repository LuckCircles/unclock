"\u56fe\u6807\u96c6\u4e2d\u5b9a\u4e49 \u2014\u2014 FluentIcon \u522b\u540d + \u81ea\u5b9a\u4e49\u5e73\u53f0\u56fe\u6807\u3002\n\n\u81ea\u5b9a\u4e49\u56fe\u6807\u9075\u5faa QFluentWidgets \u5b98\u65b9\u300c\u6dfb\u52a0\u56fe\u6807\u300d\u8303\u5f0f\n\uff08https://qfluentwidgets.com/zh/pages/icon/\uff09\uff1a\u7ee7\u627f ``FluentIconBase`` + ``Enum``\uff0c\n\u91cd\u5199 ``path()`` \u8fd4\u56de ``:/`` \u5f00\u5934\u7684 qrc \u8d44\u6e90\u8def\u5f84\uff0c\u5373\u53ef\u4f5c\u4e3a\u56fe\u6807\u53c2\u6570\u4f20\u7ed9\u4efb\u610f\n\u63a5\u53d7 ``FluentIconBase`` \u7684\u5b98\u65b9\u7ec4\u4ef6\u3002\n\n\u4e0e\u666e\u901a FluentIcon\uff08\u9ed1\u767d SVG\u3001\u968f\u4e3b\u9898\u6362\u8272\uff09\u4e0d\u540c\uff1a\u5e73\u53f0 logo \u662f\u5f69\u8272 PNG\uff0c\n``path()`` \u5ffd\u7565 theme \u53c2\u6570\u3001\u59cb\u7ec8\u8fd4\u56de\u540c\u4e00\u8def\u5f84\uff0c\u907f\u514d\u4e3b\u9898\u5207\u6362\u65f6\u88ab\u9519\u8bef\u7740\u8272\u3002\n\u6240\u9700\u56fe\u7247\u7ecf ``app/resource/resource.qrc`` \u7f16\u8bd1\u8fdb ``app/resource/resource_rc.py``\u3002\n"

from enum import Enum

from qfluentwidgets import FluentIcon as FIcon
from qfluentwidgets import FluentIconBase, Theme

__all__ = ["FIcon", "PlatformIcon"]


class PlatformIcon(FluentIconBase, Enum):
    "\u97f3\u4e50\u5e73\u53f0\u56fe\u6807\uff08qrc \u8d44\u6e90 ``:/img/<name>.png``\uff09\u3002\n\n    \u53ef\u76f4\u63a5\u4f20\u7ed9\u63a5\u53d7 ``FluentIconBase`` \u7684\u7ec4\u4ef6\uff1b\u4e5f\u53ef\u8c03\u7528 ``icon()`` / ``qicon()``\n    \u5f97\u5230 ``QIcon``\u3002``path()`` \u8fd4\u56de ``:/`` \u8d44\u6e90\u8def\u5f84\uff0c\u4e0d\u4f9d\u8d56\u6587\u4ef6\u7cfb\u7edf\u3002\n"

    QQ_MUSIC = "QQMusic"
    NETEASE_CLOUD = "WangYiYun_Music"
    KUGOU = "KuGou_Music"
    KUWO = "KuWo_Music"
    XIMALAYA = "XM_Music"
    QISHUI = "QiShui_Music"  # 预留：um v0.2.20 无独立汽水格式

    def path(self, theme=Theme.AUTO) -> str:
        "\u8fd4\u56de qrc \u8d44\u6e90\u8def\u5f84\u3002\n\n        \u5b98\u65b9 SVG \u56fe\u6807\u7528 ``getIconColor(theme)`` \u5207\u9ed1/\u767d\u7248\u672c\uff1b\u5e73\u53f0 logo \u4e3a\u5f69\u8272\n        PNG\uff0c\u4e0e\u4e3b\u9898\u65e0\u5173\uff0c\u6545\u5ffd\u7565 ``theme``\uff0c\u4efb\u4f55\u65f6\u5019\u90fd\u8fd4\u56de\u540c\u4e00 ``:/`` \u8def\u5f84\u3002\n"
        return f":/img/{self.value}.png"
