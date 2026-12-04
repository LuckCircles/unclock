'\u4e2d\u82f1\u6587\u5207\u6362 \u2014\u2014 \u57fa\u4e8e Qt Linguist\uff08Fluent-M3U8 \u5f0f\uff09\u3002\n\n\u8bbe\u8ba1\u8981\u70b9\uff1a\n\n* \u754c\u9762\u6587\u6848\u7edf\u4e00\u7528 ``self.tr("\u4e2d\u6587\u539f\u6587")`` \u6807\u8bb0\uff08QFluentWidgets / Qt \u6807\u51c6\u505a\u6cd5\uff09\uff0c\n  ``pyside6-lupdate`` \u6309**\u7c7b\u4e0a\u4e0b\u6587**\u62bd\u53d6\u5230 ts\uff0c``pyside6-lrelease`` \u7f16\u8bd1\u4e3a qm\u3002\n* \u975e QObject \u6a21\u5757\uff08service / common \u7eaf\u51fd\u6570\uff09\u6cbf\u7528 ``translate_ui()``\uff1a\n  \u5185\u90e8\u4ee5 ``UI`` \u4e0a\u4e0b\u6587\u67e5\u8868\uff0c\u5e76\u652f\u6301\u628a\u6570\u5b57\u5f52\u4e00\u4e3a ``%1`` \u540e\u5339\u914d\u3002\n* \u7ffb\u8bd1\u5668\u6309\u914d\u7f6e\u5728**\u521b\u5efa\u4efb\u4f55\u63a7\u4ef6\u4e4b\u524d**\u5b89\u88c5\u4e00\u6b21\uff1b\u5207\u6362\u8bed\u8a00\u9700\u91cd\u542f\u5e94\u7528\n  \uff08\u4e0e Fluent-M3U8 \u4e00\u81f4\uff09\uff0c\u4e0d\u518d\u505a setText \u62e6\u622a\u4e0e\u8fd0\u884c\u65f6\u91cd\u7ffb\u8bd1\u3002\n* qm \u7f16\u8fdb qrc\uff08``:/i18n/*.qm``\uff09\uff0c\u968f ``resource_rc.py`` \u5185\u5d4c\uff0c\u65e0\u9700\u5916\u90e8\u6570\u636e\u6587\u4ef6\u3002\n* \u53e6\u88c5 ``FluentTranslator`` \u7ffb\u8bd1 QFluentWidgets \u5185\u7f6e\u7ec4\u4ef6\u6587\u6848\u3002\n'

from __future__ import annotations

import re

from PySide6.QtCore import QCoreApplication, QLocale, QTranslator
from qfluentwidgets import FluentTranslator

from .config import cfg

CONTEXT = "UI"
_QM_RESOURCE = ":/i18n/{}.qm"
_DIGITS = re.compile(r"\d+")

_LANGUAGES = {"zh": "zh_CN", "en": "en_US"}
_current_mode: str | None = None
_translator: QTranslator | None = None
_fluent_translator: QTranslator | None = None


def resolve_language(value: str | None = None) -> str:
    "\u628a\u914d\u7f6e\u503c\u89e3\u6790\u4e3a ``zh_CN`` / ``en_US``\uff1b\u81ea\u52a8\u8ddf\u968f\u7cfb\u7edf\u8bed\u8a00\u3002"
    choice = value if value is not None else str(cfg.language.value)
    if choice in _LANGUAGES:
        return _LANGUAGES[choice]
    if choice == "auto":
        return "zh_CN" if QLocale.system().language() == QLocale.Language.Chinese else "en_US"
    return "zh_CN"


def translate_ui(text: str) -> str:
    "\u7ffb\u8bd1\u975e QObject \u6587\u6848\uff08service / common \u65e5\u5fd7\u3001\u63d0\u793a\uff09\u3002\n\n    \u5e26\u6570\u5b57\u7684\u63d0\u793a\uff08\u5982 ``\u5df2\u89e3\u5bc6 3``\uff09\u5148\u628a\u6570\u5b57\u5f52\u4e00\u4e3a ``%1`` \u518d\u67e5\u8868\uff0c\n    \u547d\u4e2d\u540e\u6309\u51fa\u73b0\u987a\u5e8f\u628a\u6570\u5b57\u586b\u56de\uff0c\u907f\u514d\u4e3a\u6bcf\u4e2a\u8ba1\u6570\u5199\u4e00\u6761\u7ffb\u8bd1\u3002\n"
    if not isinstance(text, str) or not text:
        return text
    if QCoreApplication.instance() is None:
        return text

    translated = QCoreApplication.translate(CONTEXT, text)
    if translated != text or not _DIGITS.search(text):
        return translated

    template = _DIGITS.sub("%1", text)
    translated = QCoreApplication.translate(CONTEXT, template)
    if translated == template:
        return text
    for number in _DIGITS.findall(text):
        translated = translated.replace("%1", number, 1)
    return translated


def register_retranslate_hook(fn) -> None:
    "\u517c\u5bb9\u65e7\u8c03\u7528\uff1a\u65b0\u7248\u8bed\u8a00\u5207\u6362\u9700\u91cd\u542f\uff0c\u4e0d\u518d\u6ce8\u518c\u5373\u65f6\u91cd\u7ffb\u8bd1\u56de\u8c03\u3002"
    return None


def install_language() -> str:
    "\u6309\u5f53\u524d\u914d\u7f6e\u5b89\u88c5\u7ffb\u8bd1\u5668\uff08\u5e42\u7b49\uff09\uff0c\u8fd4\u56de\u5b9e\u9645\u8bed\u8a00\u6807\u8bc6\u3002\n\n    \u5fc5\u987b\u5728\u4efb\u4f55\u63a7\u4ef6\u521b\u5efa\u524d\u8c03\u7528\uff08\u89c1 ``main.py``\uff09\uff0c\u8fd9\u6837\u6784\u9020\u65f6 ``self.tr()``\n    \u5df2\u80fd\u547d\u4e2d\u7ffb\u8bd1\u8868\u3002\u5207\u6362\u8bed\u8a00\u7531\u914d\u7f6e\u9879\u7684 ``restart=True`` \u63d0\u793a\u91cd\u542f\u751f\u6548\u3002\n"
    global _current_mode, _translator, _fluent_translator

    mode = resolve_language()
    if mode == _current_mode:
        return mode

    app = QCoreApplication.instance()
    if app is not None:
        if _translator is not None:
            app.removeTranslator(_translator)
        if _fluent_translator is not None:
            app.removeTranslator(_fluent_translator)

        translator = QTranslator(app)
        if translator.load(_QM_RESOURCE.format(mode)):
            app.installTranslator(translator)
            _translator = translator
        else:
            _translator = None

        locale = (
            QLocale(QLocale.Chinese, QLocale.China)
            if mode == "zh_CN"
            else QLocale(QLocale.English, QLocale.UnitedStates)
        )
        _fluent_translator = FluentTranslator(locale, parent=app)
        app.installTranslator(_fluent_translator)
    _current_mode = mode
    return mode


# 兼容旧入口：语义与 install_language 相同（不再重翻译现有控件）
apply_language = install_language
