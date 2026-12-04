'\u7528 pyside6-lupdate \u62bd\u53d6 self.tr()/translate_ui() \u751f\u6210 ts\uff0c\u518d\u7f16\u8bd1 qm/qrc\u3002\n\n\u7528\u6cd5\uff1a``.venv/Scripts/python.exe app/resource/i18n/build_i18n.py``\n\n\u8bbe\u8ba1\uff08Fluent-M3U8 \u5f0f\uff09\uff1a\n\n* \u754c\u9762\u6587\u6848\u5728 QObject \u7c7b\u91cc\u7528 ``self.tr("English")`` \u6807\u8bb0\uff0clupdate \u6309**\u7c7b\u4e0a\u4e0b\u6587**\n  \u62bd\u53d6\u5230 ts\uff1b\u975e QObject \u4ee3\u7801\u7528 ``translate_ui("English")``\uff0c\u8fd0\u884c\u65f6\u8d70 ``UI`` \u4e0a\u4e0b\u6587\u3002\n* \u6e90\u7801\u8bed\u8a00\u662f\u82f1\u6587\uff0c\u754c\u9762\u6587\u6848\u4e0d\u542b\u4e2d\u6587\uff0c\u907f\u514d\u7f16\u7801/\u4e71\u7801\u95ee\u9898\u3002``zh_CN.qm`` \u7528\u4e0b\u65b9\u5b57\u5178\n  \u7684\u53cd\u5411\u6620\u5c04\uff08\u82f1\u6587\u2192\u4e2d\u6587\uff09\u56de\u586b\u8bd1\u6587\uff1b``en_US.qm`` \u505a identity \u6620\u5c04\uff08\u82f1\u6587\u2192\u82f1\u6587\uff09\u3002\n* \u751f\u6210\u540e\u91cd\u7f16\u8bd1 ``resource_rc.py``\uff0cqm \u7ee7\u7eed\u968f qrc \u5185\u5d4c\u3002\n'

from __future__ import annotations

import itertools
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
_VENV_BIN = ROOT / ".venv" / "Scripts"


def _tool(name: str) -> str:
    candidate = _VENV_BIN / name
    return str(candidate) if candidate.exists() else name


LUPDATE = _tool("pyside6-lupdate.exe")
LRELEASE = _tool("pyside6-lrelease.exe")
RCC = _tool("pyside6-rcc.exe")

# 中文原文 → 英文译文。动态数字用 %1 占位，运行时按数字归一化后匹配。
TRANSLATIONS: dict[str, str] = {
    # ===== 通用 =====
    "\u5f00": "On",
    "\u5173": "Off",
    "\u5220\u9664": "Delete",
    "\u53d6\u6d88": "Cancel",
    "\u5173\u95ed": "Close",
    "\u5168\u90e8": "All",
    # 标点随语言切换：英文用半角，中文保留全角/顿号
    "\u3001": ", ",
    "\uff08%1\uff09": " (%1)",
    "\uff1a": ": ",
    "\u9879\u76ee\u6839\u76ee\u5f55: %1": "Project root: %1",
    "\u6dfb\u52a0\u6587\u4ef6": "Add files",
    "\u5237\u65b0\u5217\u8868": "Refresh list",
    "\u5f00\u59cb\u89e3\u5bc6": "Start decryption",
    "\u505c\u6b62\u89e3\u5bc6": "Stop decryption",
    "\u5220\u9664\u6587\u4ef6": "Delete file",
    "\u67e5\u770b\u4fe1\u606f": "View info",
    "\u64ad\u653e\u97f3\u4e50": "Play music",
    "\u6253\u5f00\u8def\u5f84": "Open location",
    "\u6253\u5f00\u76ee\u5f55": "Open folder",
    "<b>\u8f93\u5165\u76ee\u5f55</b><br/>\u70b9\u51fb\u5728\u6587\u4ef6\u7ba1\u7406\u5668\u4e2d\u6253\u5f00": (
        "<b>Input folder</b><br/>Click to open in File Explorer"
    ),
    "<b>\u8f93\u51fa\u76ee\u5f55</b><br/>\u70b9\u51fb\u5728\u6587\u4ef6\u7ba1\u7406\u5668\u4e2d\u6253\u5f00": (
        "<b>Output folder</b><br/>Click to open in File Explorer"
    ),
    "\u9009\u62e9\u76ee\u5f55": "Choose folder",
    "\u9009\u62e9\u6587\u4ef6": "Choose file",
    "\u8f93\u5165\u76ee\u5f55": "Input folder",
    "\u8f93\u51fa\u76ee\u5f55": "Output folder",
    "\u5df2\u89e3\u5bc6": "Decrypted",
    "\u5df2\u6dfb\u52a0": "Added",
    "\u5f85\u89e3\u5bc6": "Pending",
    "\u89e3\u5bc6\u4e2d": "Decrypting",
    "\u5931\u8d25": "Failed",
    "\u5df2\u8df3\u8fc7": "Skipped",
    "\u6b4c\u624b\u540d": "Artist name",
    "\u4e13\u8f91\u540d": "Album name",
    "\u63d0\u793a": "Notice",
    "\u76ee\u5f55": "Folders",
    "\u5c31\u7eea": "Ready",
    "\u672a\u914d\u7f6e": "not configured",
    "\u672a\u8bbe\u7f6e": "Not set",
    "\u672a\u9009\u62e9\u8def\u5f84": "No path selected",
    "\u4e3b\u754c\u9762": "Home",
    "\u4efb\u52a1\u7ba1\u7406": "Tasks",
    "\u8fd0\u884c\u65e5\u5fd7": "Run log",
    "\u914d\u7f6e\u754c\u9762": "Settings",
    "\u97f3\u4e50\u89e3\u9501\u5de5\u5177": "Music Unlock Tool",
    "\u97f3\u4e50\u89e3\u9501\u5de5\u5177 \u542f\u52a8": "Music Unlock Tool started",
    "\u7a0b\u5e8f\u5df2\u7ecf\u5728\u8fd0\u884c\u4e2d\u3002": "The program is already running.",
    "\u68c0\u6d4b\u5230\u5df2\u6709\u5b9e\u4f8b\u5728\u8fd0\u884c\uff0c\u9000\u51fa\u672c\u6b21\u542f\u52a8": "Another instance is already running; exiting",
    "\u786e\u5b9a": "OK",
    "\u5426": "No",
    "\u662f": "Yes",
    "\u9ed8\u8ba4": "Default",
    "\u81ea\u52a8": "AUTO",
    "\u81ea\u52a8\u9009\u62e9": "Auto select",
    "\u4e2d\u6587": "Chinese",
    "\u82f1\u6587": "English",
    "\u5f00\u542f": "on",
    # ===== 首页 =====
    "\u5de5\u5177\u68c0\u6d4b": "Tool detection",
    "\u97f3\u4e50\u89e3\u9501\u6838\u5fc3\u5f15\u64ce": "Core music decryption engine",
    "\u97f3\u9891\u8f6c\u7801 / \u5143\u6570\u636e\u5199\u5165": "Audio transcoding / metadata writing",
    "QQ \u97f3\u4e50\u5bc6\u94a5\u81ea\u52a8\u63d0\u53d6": "Automatic QQ Music key extraction",
    "Rust \u79bb\u7ebf\u89e3\u5bc6\u5f15\u64ce": "Rust offline decryption engine",
    "<b>\u5f00\u59cb\u89e3\u5bc6</b><br/>\u626b\u63cf\u8f93\u5165\u76ee\u5f55\u5e76\u6279\u91cf\u8f6c\u6362\u52a0\u5bc6\u97f3\u4e50": (
        "<b>Start decryption</b><br/>Scan the input folder and batch-decrypt encrypted music"
    ),
    "\u672a\u8bbe\u7f6e\u8f93\u5165\u76ee\u5f55": "Input folder not set",
    "\u672a\u8bbe\u7f6e\u8f93\u51fa\u76ee\u5f55": "Output folder not set",
    "\u672a\u8bbe\u7f6e\u6216\u8def\u5f84\u4e0d\u5b58\u5728": "is not set or does not exist",
    "\u65e0\u6cd5\u6253\u5f00\u5b98\u65b9\u7f51\u7ad9\uff1a": "Cannot open the official website: ",
    "<b>\u505c\u6b62\u89e3\u5bc6</b><br/>\u7ed3\u675f\u5f53\u524d\u4efb\u52a1\uff0c\u5df2\u89e3\u5bc6\u7684\u6587\u4ef6\u4f1a\u4fdd\u7559": (
        "<b>Stop decryption</b><br/>End the current task; decrypted files are kept"
    ),
    "\u6b63\u5728\u6536\u5c3e...": "Finishing...",
    "\u6b63\u5728\u6536\u5c3e\uff0c\u8bf7\u7a0d\u5019": "Finishing, please wait",
    # ===== 已解密页 =====
    "0 \u4e2a\u97f3\u4e50\u6587\u4ef6": "0 music files",
    "\u641c\u7d22\u97f3\u4e50\u6587\u4ef6": "Search music files",
    "<b>\u5237\u65b0\u5217\u8868</b><br/>\u91cd\u65b0\u626b\u63cf\u8f93\u51fa\u76ee\u5f55\u5e76\u66f4\u65b0\u6587\u4ef6\u5217\u8868": (
        "<b>Refresh list</b><br/>Rescan the output folder and update the file list"
    ),
    "<b>\u6253\u5f00\u76ee\u5f55</b><br/>\u5728\u6587\u4ef6\u7ba1\u7406\u5668\u4e2d\u6253\u5f00\u8f93\u51fa\u76ee\u5f55": (
        "<b>Open folder</b><br/>Open the output folder in File Explorer"
    ),
    "\u5c1a\u672a\u8bbe\u7f6e\u8f93\u51fa\u76ee\u5f55\uff0c\u8bf7\u5230\u914d\u7f6e\u754c\u9762\u8bbe\u7f6e": "Output folder is not set. Please set it in Settings.",
    "\u8f93\u51fa\u76ee\u5f55\u4e0d\u5b58\u5728": "Output folder does not exist",
    "\u65e0\u6cd5\u8bfb\u53d6\u8f93\u51fa\u76ee\u5f55\uff0c\u8bf7\u68c0\u67e5\u8def\u5f84\u6216\u6743\u9650\uff08\u5217\u8868\u4fdd\u6301\u4e0a\u6b21\u7ed3\u679c\uff09": (
        "Cannot read the output folder. Check the path or permissions (previous list kept)."
    ),
    "\u8f93\u51fa\u76ee\u5f55\u6682\u65e0\u97f3\u4e50\u6587\u4ef6": "No music files in the output folder",
    "\u8f93\u51fa\u76ee\u5f55\u6682\u65e0\u5df2\u89e3\u5bc6\u6587\u4ef6": "No decrypted files in the output folder",
    "\u6682\u65e0\u5df2\u89e3\u5bc6\u6587\u4ef6\uff0c\u70b9\u51fb\u201c\u5237\u65b0\u5217\u8868\u201d\uff0c\u6216\u5230\u914d\u7f6e\u754c\u9762\u8bbe\u7f6e\u8f93\u51fa\u76ee\u5f55": (
        "No decrypted files yet. Click Refresh list, or set the output folder in Settings"
    ),
    "\u8f93\u51fa\u76ee\u5f55\u626b\u63cf\u5931\u8d25\uff1a\u4fdd\u7559\u4e0a\u6b21\u5217\u8868": "Output folder scan failed; previous list kept",
    "\u5237\u65b0\u5931\u8d25\uff1a\u65e0\u6cd5\u8bfb\u53d6\u8f93\u51fa\u76ee\u5f55\uff0c\u5217\u8868\u4fdd\u6301\u4e0a\u6b21\u7ed3\u679c\u3002": (
        "Refresh failed: cannot read the output folder; previous list kept."
    ),
    "\u8f93\u51fa\u76ee\u5f55\u672a\u8bbe\u7f6e\u6216\u8def\u5f84\u4e0d\u5b58\u5728\u3002": "Output folder is not set or does not exist.",
    "\u626b\u63cf\u8f93\u51fa\u76ee\u5f55\u65f6\u51fa\u9519": "Error scanning the output folder",
    "\u8f93\u51fa\u76ee\u5f55\u626b\u63cf\u5931\u8d25: %1": "Output folder scan failed: %1",
    "\u5df2\u626b\u63cf\u8f93\u51fa\u76ee\u5f55\uff0c\u53d1\u73b0 %1 \u4e2a\u97f3\u4e50\u6587\u4ef6": "Scanned output folder: %1 music file(s) found",
    "\u5df2\u89e3\u5bc6 %1": "Decrypted %1",
    "\u5df2\u6dfb\u52a0 %1": "Added %1",
    "\u672a\u627e\u5230\u4e0e\u201c%1\u201d\u5339\u914d\u7684\u6587\u4ef6": 'No files matching "%1" were found',
    "\u5c01\u9762\u56fe\u7247\u65e0\u6cd5\u8f6c\u6362\u4e3a PNG\uff0c\u4fdd\u5b58\u5df2\u53d6\u6d88": (
        "The cover image could not be converted to PNG; saving cancelled"
    ),
    "\u672a\u80fd\u63d0\u53d6\u300c%1\u300d\u7684\u5185\u5d4c\u5c01\u9762\uff08\u6587\u4ef6\u53ef\u80fd\u6ca1\u6709\u5c01\u9762\uff09": (
        'Could not extract the embedded cover from "%1" (the file may have none)'
    ),
    "\u4fdd\u5b58\u5c01\u9762\u5931\u8d25: %1": "Failed to save cover: %1",
    "\u4fdd\u5b58\u5c01\u9762\u5931\u8d25\uff0c\u8bf7\u68c0\u67e5\u8def\u5f84\u6743\u9650\u6216\u6587\u4ef6\u662f\u5426\u88ab\u5360\u7528\u3002": (
        "Failed to save the cover. Check permissions or whether the file is in use."
    ),
    "\u5df2\u4fdd\u5b58\u5c01\u9762: %1": "Cover saved: %1",
    "\u5df2\u4fdd\u5b58\u5230\u97f3\u4e50\u6587\u4ef6\u540c\u76ee\u5f55: %1": "Saved next to the music file: %1",
    "\u786e\u5b9a\u8981\u5220\u9664\u300c%1\u300d\u5417\uff1f\u6b64\u64cd\u4f5c\u4e0d\u53ef\u6062\u590d\u3002": 'Delete "%1"? This cannot be undone.',
    "\u5df2\u5220\u9664\u6587\u4ef6: %1": "File deleted: %1",
    "\u5df2\u5220\u9664 %1": "Deleted %1",
    "\u5220\u9664\u5931\u8d25: %1": "Failed to delete: %1",
    # ===== 任务页 =====
    "\u5171 0 \u4e2a\u6587\u4ef6": "0 files",
    "\u6682\u65e0\u6587\u4ef6\uff0c\u70b9\u51fb\u201c\u6dfb\u52a0\u6587\u4ef6\u201d\u3001\u5237\u65b0\u5217\u8868\uff0c\u6216\u76f4\u63a5\u62d6\u5165\u6587\u4ef6": (
        "No files yet. Click Add files, refresh the list, or drag files here"
    ),
    "\u677e\u5f00\u9f20\u6807\uff0c\u6dfb\u52a0\u81f3\u4efb\u52a1\u5217\u8868": "Release to add to the task list",
    "\u5171 %1 \u4e2a\u6587\u4ef6": "%1 files",
    "\u5df2\u626b\u63cf\u8f93\u5165\u76ee\u5f55\uff0c\u53d1\u73b0 %1 \u4e2a\u52a0\u5bc6\u6587\u4ef6": "Scanned input folder: %1 encrypted file(s) found",
    "\u5f85\u89e3\u5bc6 %1": "Pending %1",
    "\u89e3\u5bc6\u4e2d %1": "Decrypting %1",
    "\u5931\u8d25 %1": "Failed %1",
    "\u672a\u8bc6\u522b\u5230\u672c\u5730\u6587\u4ef6\u6216\u76ee\u5f55\u3002": "No local file or folder recognized.",
    "\u5df2\u62d6\u5165\u6dfb\u52a0 %1 \u4e2a\u6587\u4ef6": "Added %1 dropped files",
    "\u91cd\u590d %1 \u4e2a": "%1 duplicate(s)",
    "\u975e\u52a0\u5bc6 %1 \u4e2a": "%1 non-encrypted",
    "\u62d6\u5165\u7684\u6587\u4ef6\u5df2\u5728\u5217\u8868\u4e2d\u3002": "The dropped file is already in the list.",
    "\u62d6\u5165\u7684\u6587\u4ef6\u5747\u4e0d\u53ef\u89e3\u5bc6\u6216\u5df2\u5728\u5217\u8868\u4e2d\u3002": "Dropped files cannot be decrypted or are already in the list.",
    "\u672a\u9009\u62e9\u53ef\u89e3\u5bc6\u7684\u52a0\u5bc6\u97f3\u4e50\u6587\u4ef6\u3002": "No decryptable encrypted music file selected.",
    "\u672a\u627e\u5230\u53ef\u89e3\u5bc6\u7684\u52a0\u5bc6\u97f3\u4e50\u6587\u4ef6\u3002": "No decryptable encrypted music file found.",
    "\u672a\u627e\u5230 %1\uff0c\u8bf7\u5728\u8bbe\u7f6e\u9875\u6307\u5b9a\u8def\u5f84": "Cannot find %1. Set its path in Settings.",
    "\u9009\u62e9\u5f85\u89e3\u5bc6\u6587\u4ef6": "Select files to decrypt",
    "\u79fb\u51fa\u5217\u8868": "Remove from list",
    "\u5df2\u79fb\u51fa\u5217\u8868: %1\uff08\u6587\u4ef6\u4fdd\u7559\uff0c\u5237\u65b0\u540e\u4e0d\u518d\u51fa\u73b0\u5728\u5217\u8868\uff09": (
        "Removed from list: %1 (the file is kept and will not appear after refresh)"
    ),
    "<b>\u6dfb\u52a0\u6587\u4ef6</b><br/>\u9009\u62e9\u4e00\u4e2a\u6216\u591a\u4e2a\u52a0\u5bc6\u97f3\u4e50\u6587\u4ef6\u52a0\u5165\u5217\u8868": (
        "<b>Add files</b><br/>Choose one or more encrypted music files to add to the list"
    ),
    "<b>\u5237\u65b0\u5217\u8868</b><br/>\u91cd\u65b0\u626b\u63cf\u8f93\u5165\u76ee\u5f55\u5e76\u540c\u6b65\u5df2\u89e3\u5bc6\u72b6\u6001": (
        "<b>Refresh list</b><br/>Rescan the input folder and sync decrypted status"
    ),
    "<b>\u5220\u9664\u5b8c\u6210</b><br/>\u4ece\u5217\u8868\u79fb\u9664\u5df2\u89e3\u5bc6\u5361\u7247\uff0c\u6587\u4ef6\u4ecd\u5728\u78c1\u76d8\uff0c\u5237\u65b0\u53ef\u6062\u590d": (
        "<b>Remove completed</b><br/>Remove decrypted cards; files stay on disk and can be restored by refreshing"
    ),
    # ===== 设置页 =====
    "\u5916\u89c2\u8bbe\u7f6e": "Appearance",
    "\u4e3b\u9898": "Theme",
    "\u8ddf\u968f\u7cfb\u7edf\uff1a\u81ea\u52a8\u91c7\u7528\u7cfb\u7edf\u6d45\u8272/\u6df1\u8272\u504f\u597d\uff1b\u4e5f\u53ef\u624b\u52a8\u6307\u5b9a\u3002": (
        "Follow system: use the system light/dark preference automatically; you can also choose manually."
    ),
    "\u8ddf\u968f\u7cfb\u7edf": "Follow system",
    "\u6d45\u8272\u6a21\u5f0f": "Light",
    "\u6df1\u8272\u6a21\u5f0f": "Dark",
    "\u8bed\u8a00": "Language",
    "\u4e2d\u6587\uff1a\u59cb\u7ec8\u4f7f\u7528\u7b80\u4f53\u4e2d\u6587\uff1b\u82f1\u6587\uff1a\u59cb\u7ec8\u4f7f\u7528\u82f1\u6587\uff1b\u81ea\u52a8\uff1a\u8ddf\u968f\u7cfb\u7edf\u8bed\u8a00\u3002": (
        "Chinese: always use Simplified Chinese; English: always use English; Auto: follow the system language."
    ),
    "\u57fa\u7840\u8bbe\u7f6e": "Basic",
    "\u89e3\u5bc6\u5de5\u5177": "Decryption tool",
    "\u9ed8\u8ba4\u4f7f\u7528 um \u94fe\u8def\uff0c\u53ef\u5207\u6362\u4e3a\u5b98\u65b9 Rust \u5de5\u5177 um-cli-rs\u3002": (
        "Uses the um pipeline by default; switch to the official Rust tool um-cli-rs if needed."
    ),
    "um \u8def\u5f84": "um path",
    "ffmpeg \u8def\u5f84": "ffmpeg path",
    "qmpc-mmkv-cli \u8def\u5f84": "qmpc-mmkv-cli path",
    "um-cli-rs \u8def\u5f84": "um-cli-rs path",
    "\u4e34\u65f6\u7f13\u5b58\u76ee\u5f55": "Temporary cache folder",
    "\u7cfb\u7edf\u4e34\u65f6\u76ee\u5f55\uff08\u672a\u6307\u5b9a\uff09": "System temporary folder (not specified)",
    "<b>\u9009\u62e9\u76ee\u5f55</b><br/>\u8bbe\u7f6e\u52a0\u5bc6\u97f3\u4e50\u6240\u5728\u7684\u8f93\u5165\u76ee\u5f55": (
        "<b>Choose folder</b><br/>Set the folder containing encrypted music"
    ),
    "<b>\u9009\u62e9\u76ee\u5f55</b><br/>\u8bbe\u7f6e\u89e3\u5bc6\u7ed3\u679c\u7684\u8f93\u51fa\u76ee\u5f55": (
        "<b>Choose folder</b><br/>Set the folder for decryption results"
    ),
    "<b>\u9009\u62e9\u6587\u4ef6</b><br/>\u6307\u5b9a um.exe \u7684\u8def\u5f84": "<b>Choose file</b><br/>Specify the path to um.exe",
    "<b>\u9009\u62e9\u6587\u4ef6</b><br/>\u6307\u5b9a ffmpeg.exe \u7684\u8def\u5f84": "<b>Choose file</b><br/>Specify the path to ffmpeg.exe",
    "<b>\u9009\u62e9\u6587\u4ef6</b><br/>\u6307\u5b9a qmpc-mmkv-cli.exe \u7684\u8def\u5f84": (
        "<b>Choose file</b><br/>Specify the path to qmpc-mmkv-cli.exe"
    ),
    "<b>\u9009\u62e9\u6587\u4ef6</b><br/>\u6307\u5b9a um_cli_rs.exe \u7684\u8def\u5f84\uff08\u9009\u62e9 Rust \u5f15\u64ce\u65f6\u4f7f\u7528\uff09": (
        "<b>Choose file</b><br/>Specify the path to um_cli_rs.exe (used when the Rust engine is selected)"
    ),
    "<b>\u9009\u62e9\u76ee\u5f55</b><br/>\u8f6c\u6362\u4ea7\u751f\u7684\u4e2d\u95f4\u6587\u4ef6\u4f1a\u4fdd\u5b58\u5728\u8fd9\u91cc\uff1b\u542f\u52a8\u65f6\u81ea\u52a8\u6e05\u7406\u5386\u53f2\u7f13\u5b58\uff1b\u4e0d\u9009\u5219\u4f7f\u7528\u7cfb\u7edf\u4e34\u65f6\u76ee\u5f55": (
        "<b>Choose folder</b><br/>Intermediate files are saved here; stale cache is cleared on startup; if unset, the system temporary folder is used"
    ),
    "\u8f6c\u6362\u8bbe\u7f6e": "Conversion",
    "\u5bf9\u5e94\u53c2\u6570: ": "Argument: ",
    " \u00b7 um \u9ed8\u8ba4: ": " · um default: ",
    "\uff08\u65e0\u5173\u95ed\u53c2\u6570\uff0c\u9009\u201c\u5426\u201d\u4ecd\u6309\u9ed8\u8ba4\u6267\u884c\uff09": '(No disable argument; choosing "No" still follows the default.)',
    "\u4efb\u52a1\u884c\u4e3a": "Task behavior",
    "\u5e76\u884c\u8f6c\u6362": "Parallel conversion",
    "\u5f00\u542f\u540e\u591a\u4e2a\u6587\u4ef6\u53ef\u540c\u65f6\u89e3\u5bc6\uff1b\u5173\u95ed\u5219\u6309\u987a\u5e8f\u4e32\u884c\u5904\u7406\u3002": (
        "When enabled, multiple files are decrypted at once; when disabled, they are processed sequentially."
    ),
    "\u5e76\u884c\u6570\u91cf": "Parallel count",
    "0 \u6216\u8d1f\u6570\u8868\u793a\u4f7f\u7528 CPU \u6838\u5fc3\u6570\uff1b\u5b9e\u9645\u6267\u884c\u65f6\u5927\u4e8e 256 \u6309 256 \u8ba1\u3002": (
        "0 or a negative value uses the CPU core count; values above 256 are capped at 256."
    ),
    "\u8986\u76d6\u5df2\u8f6c\u6362": "Overwrite converted files",
    "\u5f00\u542f\u540e\u91cd\u65b0\u89e3\u5bc6\u5df2\u6210\u529f\u89e3\u5bc6\u7684\u6587\u4ef6\uff1b\u5173\u95ed\u5219\u81ea\u52a8\u8df3\u8fc7\u5df2\u89e3\u5bc6\u6587\u4ef6\uff0c\u4ec5\u5904\u7406\u5f85\u89e3\u5bc6/\u5931\u8d25\u9879\u3002": (
        "When enabled, successfully decrypted files are decrypted again; otherwise they are skipped "
        "and only pending/failed items are processed."
    ),
    "\u7f16\u7801\u8bbe\u7f6e": "Encoding",
    "\u6b63\u5728\u63a2\u6d4b\u53ef\u7528\u7f16\u7801\u5668...": "Detecting available encoders...",
    "AAC \u7f16\u7801\u5668": "AAC encoder",
    "\u81ea\u52a8\u9009\u62e9\u6309 libfdk_aac \u2192 aac \u964d\u7ea7\uff1b\u663e\u5f0f\u9009\u62e9\u8981\u6c42 ffmpeg \u652f\u6301\u3002": (
        "Auto falls back from libfdk_aac to aac; an explicit choice must be supported by ffmpeg."
    ),
    "FDK \u7f16\u7801\u5668\uff1a\u4f7f\u7528\u52a8\u6001\u7801\u7387 (VBR)": "FDK encoder: use variable bitrate (VBR)",
    "\u5f00\u542f\u7528 VBR 5\uff0c\u5173\u95ed\u7528\u56fa\u5b9a 192k\uff1b\u4ec5 libfdk_aac \u751f\u6548\u3002": (
        "Enabled uses VBR 5, disabled uses a fixed 192k. Only applies to libfdk_aac."
    ),
    "OGG \u7f16\u7801\u5668": "OGG encoder",
    "\u81ea\u52a8\u9009\u62e9\u6309 libopus \u2192 libvorbis \u964d\u7ea7\uff1b\u82f9\u679c\u8bbe\u5907\u539f\u751f\u4e0d\u652f\u6301 ogg\u3002": (
        "Auto falls back from libopus to libvorbis; Apple devices do not support ogg natively."
    ),
    "\u652f\u6301\u7f16\u7801\u5668\uff1a": "Available encoders: ",
    "\u9009\u62e9\u8f93\u5165\u76ee\u5f55": "Choose the input folder",
    "\u9009\u62e9\u8f93\u51fa\u76ee\u5f55": "Choose the output folder",
    "\u8f93\u5165\u76ee\u5f55\u5df2\u5207\u6362\u4e3a: %1": "Input folder changed to: %1",
    "\u8f93\u51fa\u76ee\u5f55\u5df2\u5207\u6362\u4e3a: %1": "Output folder changed to: %1",
    "\u9009\u62e9 um.exe": "Select um.exe",
    "\u9009\u62e9 ffmpeg.exe": "Select ffmpeg.exe",
    "\u9009\u62e9 qmpc-mmkv-cli.exe": "Select qmpc-mmkv-cli.exe",
    "\u9009\u62e9 um_cli_rs.exe": "Select um_cli_rs.exe",
    "\u9009\u62e9\u4e34\u65f6\u7f13\u5b58\u76ee\u5f55": "Choose the temporary cache folder",
    "\u4e34\u65f6\u7f13\u5b58\u76ee\u5f55\u5df2\u8bbe\u4e3a: %1": "Temporary cache folder set to: %1",
    "\u5df2\u6e05\u7406\u4e34\u65f6\u7f13\u5b58 %1 \u9879\u3002": "Cleaned %1 stale cache item(s).",
    # ===== 组件 =====
    "\u6e05\u7a7a\u65e5\u5fd7": "Clear log",
    "<b>\u6e05\u7a7a\u65e5\u5fd7</b><br/>\u53ea\u6e05\u7a7a\u672c\u9875\u663e\u793a\uff0c\u4e0d\u5f71\u54cd\u65e5\u5fd7\u6587\u4ef6": (
        "<b>Clear log</b><br/>Only clears this page; the log file is not affected"
    ),
    "\u5c01\u9762\u9884\u89c8": "Cover preview",
    "\u5c01\u9762\u56fe\u7247\u65e0\u6cd5\u8bfb\u53d6\u6216\u5df2\u88ab\u79fb\u52a8": "The cover image cannot be read or has been moved",
    "\u6682\u65e0\u6587\u4ef6": "No files",
    "\u6682\u65e0\u5185\u5bb9": "Nothing here",
    "\u6587\u4ef6\u4fe1\u606f": "File info",
    "\u6587\u4ef6\u540d\uff1a": "File name: ",
    "\u6587\u4ef6\u540d": "File name",
    "\u5b8c\u6574\u8def\u5f84": "Full path",
    "\u6587\u4ef6\u5927\u5c0f": "File size",
    "\u4fee\u6539\u65f6\u95f4": "Modified",
    "\u6765\u6e90": "Source",
    "\u6587\u4ef6\u683c\u5f0f": "Format",
    "\u65f6\u957f": "Duration",
    "\u7f16\u7801": "Codec",
    "\u91c7\u6837\u7387": "Sample rate",
    "\u58f0\u9053": "Channels",
    "\u7801\u7387": "Bitrate",
    "\u6807\u9898": "Title",
    "\u827a\u672f\u5bb6": "Artist",
    "\u4e13\u8f91": "Album",
    "\u4fdd\u5b58\u5c01\u9762": "Save cover",
    "\u5173\u95ed\u7a97\u53e3": "Close window",
    "\u8be5\u6587\u4ef6\u6ca1\u6709\u5185\u5d4c\u5c01\u9762\uff0c\u65e0\u6cd5\u4fdd\u5b58": "This file has no embedded cover to save",
    "\u5f53\u524d\u9875\u9762\u4e0d\u652f\u6301\u4fdd\u5b58\u5c01\u9762": "Saving covers is not supported on this page",
    "\u65e0\u6cd5\u6253\u5f00\uff1a\u6587\u4ef6\u5df2\u4e0d\u5b58\u5728\u6216\u8def\u5f84\u65e0\u6548\u3002": "Cannot open: the file no longer exists or the path is invalid.",
    "<b>\u5b8c\u6574\u8def\u5f84</b><br/>\u81ea\u52a8\u6eda\u52a8\u5c55\u793a \u00b7 \u70b9\u51fb\u6253\u5f00\u6587\u4ef6\u6240\u5728\u4f4d\u7f6e": (
        "<b>Full path</b><br/>Auto-scrolling · Click to open the file location"
    ),
    "\u68c0\u6d4b\u901a\u8fc7\uff0c\u53ef\u6b63\u5e38\u53c2\u4e0e\u89e3\u5bc6": "Detected successfully and ready for decryption",
    "\u8bf7\u68c0\u67e5\u5de5\u5177\u6587\u4ef6\uff0c\u6216\u5728\u8bbe\u7f6e\u754c\u9762\u91cd\u65b0\u6307\u5b9a\u8def\u5f84": "Check the tool file or set a new path in Settings",
    "\u70b9\u51fb\u5728\u9ed8\u8ba4\u6d4f\u89c8\u5668\u4e2d\u6253\u5f00": "Click to open in the default browser",
    " \u68c0\u6d4b\u4e2d...": " Checking...",
    # ===== 补全：任务页 / 已解密页 =====
    "\u5220\u9664\u5b8c\u6210": "Clear completed",
    # ===== 补全：转换设置（标签 + 参数提示词） =====
    "\u5220\u9664\u6e90\u6587\u4ef6": "Delete source file",
    "\u8be6\u7ec6\u8f93\u51fa": "Verbose output",
    "\u8986\u76d6\u8f93\u51fa": "Overwrite output",
    "\u76d1\u542c\u8f93\u5165\u76ee\u5f55": "Watch input folder",
    "\u66f4\u65b0\u5c01\u9762": "Update cover art",
    "\u8df3\u8fc7\u65e0\u52a8\u4f5c\u89e3\u7801\u5668": "Skip no-op decoders",
    "\u5bf9\u5e94\u53c2\u6570:": "Argument:",
    "\u9ed8\u8ba4\u5f00\u542f": "on by default",
    "\u9ed8\u8ba4\u5173\u95ed": "off by default",
    # ===== 补全：首页工具卡提示 =====
    "\u5df2\u5c31\u7eea": "Ready",
    "\u7f3a\u5931": "Missing",
    "\u5b98\u65b9\u7f51\u7ad9": "Official website",
    "\u7248\u672c\u672a\u77e5": "unknown version",
    # ===== 补全：工具检测日志 =====
    "\u5f00\u59cb\u5de5\u5177\u94fe\u81ea\u52a8\u68c0\u6d4b": "Starting toolchain auto-check",
    "\u5de5\u5177\u6587\u4ef6\u68c0\u67e5": "Tool file check",
    "\u5b58\u5728": "Present",
    "\u672a\u627e\u5230": "Not found",
    "\u5de5\u5177\u6587\u4ef6\u68c0\u67e5\u5b8c\u6210\uff0c\u5f00\u59cb\u68c0\u6d4b\u7248\u672c\u53f7": "Tool file check finished; detecting versions",
    "\u5de5\u5177\u94fe\u68c0\u6d4b\u5b8c\u6210:": "Toolchain check finished:",
    "\u5de5\u5177\u76d1\u6d4b": "Tool check",
    "\u6587\u4ef6\u5c5e\u6027": "file properties",
    "\u547d\u4ee4\u884c": "CLI",
    # ===== 补全：工具自动下载 =====
    "\u5de5\u5177\u6587\u4ef6\u7f3a\u5931": "Missing tool files",
    "\u4ee5\u4e0b\u5de5\u5177\u672a\u627e\u5230:": "The following tools were not found:",
    "\u81ea\u52a8\u4e0b\u8f7d\u5c06\u4ece\u5b98\u65b9\u53d1\u5e03\u9875\u83b7\u53d6\u6587\u4ef6\u5e76\u653e\u5165 tools \u76ee\u5f55\uff1b\u624b\u52a8\u9009\u62e9\u5c06\u8df3\u8f6c\u5230\u914d\u7f6e\u754c\u9762\u3002": (
        "Auto download fetches files from the official release pages into the tools "
        "folder; manual selection opens Settings"
    ),
    "\u81ea\u52a8\u4e0b\u8f7d": "Auto download",
    "\u624b\u52a8\u9009\u62e9": "Choose manually",
    "\u5f00\u59cb\u81ea\u52a8\u4e0b\u8f7d\u7f3a\u5931\u5de5\u5177\u3002": "Starting automatic download of missing tools.",
    "\u56fd\u5185\u6e90\u52a0\u901f": "domestic mirror",
    "\u5b98\u65b9\u6e90\u76f4\u8fde": "official source",
    "\u4e0b\u8f7d\u4e2d": "Downloading",
    "\u6b63\u5728\u83b7\u53d6\u53d1\u5e03\u4fe1\u606f": "Fetching release info",
    "\u6b63\u5728\u63a2\u6d4b\u4e0b\u8f7d\u7ebf\u8def\u2026": "Probing download routes...",
    "\u6b63\u5728\u4e0b\u8f7d": "Downloading",
    "\u6b63\u5728\u89e3\u538b\u5e76\u5b89\u88c5": "Extracting and installing",
    "\u5de5\u5177\u4e0b\u8f7d\u5b8c\u6210: %1": "Tool downloaded: %1",
    "\u5de5\u5177\u4e0b\u8f7d\u5931\u8d25: %1": "Tool download failed: %1",
    "\u5df2\u5b89\u88c5\u5de5\u5177: %1": "Installed tool: %1",
    "\u6b63\u5728\u4e0b\u8f7d\u7f3a\u5931\u5de5\u5177\uff0c\u8bf7\u7a0d\u5019\u2026": "Downloading missing tools, please wait...",
    "\u4e0b\u8f7d\u4e2d\u65ad\uff0c\u6b63\u5728\u91cd\u8bd5\u2026": "Download interrupted, retrying...",
    "\u53d6\u6d88\u4e0b\u8f7d": "Cancel download",
    "\u6b63\u5728\u53d6\u6d88\u2026": "Cancelling...",
    "\u5df2\u53d6\u6d88": "Cancelled",
    "\u5df2\u53d6\u6d88\u4e0b\u8f7d": "Download cancelled",
    "\u5df2\u53d6\u6d88\u4e0b\u8f7d\uff0c\u53ef\u5173\u95ed\u7a97\u53e3\u3002": "Download cancelled. You can close this window.",
    "\u5171\u8ba1 %1": "Total %1",
    "\u5269\u4f59 %1 \u79d2": "%1 s remaining",
    "\u7b49\u5f85\u4e2d\u2026": "Waiting...",
    "\u4e0b\u8f7d\u7ed3\u675f\uff0c\u53ef\u5173\u95ed\u7a97\u53e3\u3002": "Download finished. You can close this window.",
    "\u5b8c\u6210": "Done",
    # ===== 补全：解密流程日志与提示（数字归一模板） =====
    "\u5df2\u8df3\u8fc7 %1 \u4e2a\u975e\u52a0\u5bc6\u6587\u4ef6\u3002": "Skipped %1 non-encrypted file(s).",
    "\u68c0\u6d4b\u5230\u52a0\u5bc6\u6587\u4ef6 %1 \u4e2a\uff1a\u5df2\u89e3\u5bc6 %1\uff0c\u5f85\u89e3\u5bc6 %1\u3002": (
        "Found %1 encrypted file(s): %1 decrypted, %1 pending."
    ),
    "\u5df2\u8df3\u8fc7 %1 \u4e2a\u5df2\u89e3\u5bc6\u6587\u4ef6\uff08\u5f00\u542f\u201c\u8986\u76d6\u5df2\u8f6c\u6362\u201d\u53ef\u91cd\u65b0\u89e3\u5bc6\uff09\u3002": (
        'Skipped %1 decrypted file(s) (turn on "Overwrite output" to decrypt them again).'
    ),
    "\u6ca1\u6709\u5f85\u89e3\u5bc6\u7684\u6587\u4ef6\u3002": "No files to decrypt.",
    "\u5168\u90e8\u89e3\u5bc6\u5b8c\u6210\uff1a\u6210\u529f %1 \u4e2a\u6587\u4ef6\u3002": "Decryption finished: %1 file(s) succeeded.",
    "\u5df2\u5904\u7406 %1/%1 \u4e2a\u6587\u4ef6\uff0c\u6210\u529f %1\uff0c\u8df3\u8fc7 %1\uff0c\u9519\u8bef %1\uff0c\u53d6\u6d88 %1\u3002": (
        "Processed %1/%1 files: %1 succeeded, %1 skipped, %1 failed, %1 cancelled."
    ),
    "\u5f00\u59cb\u89e3\u5bc6\u4efb\u52a1: %1 \u4e2a\u6587\u4ef6": "Starting decryption of %1 file(s)",
    "\u89e3\u5bc6\u5931\u8d25\uff0c\u5df2\u8df3\u8fc7\u5e76\u7ee7\u7eed\u3002": "failed to decrypt; skipped and continuing.",
    # ===== 补全：自 tr/translate_ui 抽取出的新文案 =====
    "%1 \u5904\u7406\u5b8c\u6210\uff0c\u9000\u51fa\u7801: %1": "%1 finished, exit code: %1",
    "%1 \u5904\u7406\u8d85\u65f6\uff08%1 \u79d2\uff09\uff0c\u5df2\u7ec8\u6b62\u5e76\u8df3\u8fc7\uff0c\u7ee7\u7eed\u540e\u7eed\u6587\u4ef6\u3002": (
        "%1 timed out (%1 s); terminated and skipped, continuing with the next file."
    ),
    "%1 \u5df2\u8f93\u51fa\uff1a%1": "%1 written to: %1",
    "%1 \u89e3\u5bc6\u5931\u8d25\uff08\u9000\u51fa\u7801 %1\uff09\uff0c\u5df2\u8bb0\u5f55\u5e76\u8df3\u8fc7\uff0c\u7ee7\u7eed\u540e\u7eed\u6587\u4ef6\u3002": (
        "%1 decryption failed (exit code %1); logged and skipped, continuing with the next file."
    ),
    "%1 \u89e3\u5bc6\u5931\u8d25\uff1a%1": "%1 decryption failed: %1",
    "%1\u672a\u8bbe\u7f6e\u6216\u8def\u5f84\u4e0d\u5b58\u5728": "%1 is not set or does not exist",
    "%1：%1": "%1: %1",
    "um-cli-rs \u5f15\u64ce\u4e0d\u4f7f\u7528 um \u7684\u516d\u4e2a\u4e09\u6001\u9009\u9879\uff0c\u5df2\u5ffd\u7565\uff1b\u4ec5\u5904\u7406 NCM / KGM / KWM / QMC2 \u5b98\u65b9\u652f\u6301\u7684\u683c\u5f0f\u3002": (
        "The um-cli-rs engine does not use um's six tri-state options; they were ignored. "
        "Only NCM / KGM / KWM / QMC2 formats officially supported are processed."
    ),
    "\u300c%1\u300dum \u9ed8\u8ba4\u5f00\u542f\u4e14\u65e0\u5173\u95ed\u53c2\u6570\uff0c\u9009\u9879\u201c\u5426\u201d\u5df2\u6309\u9ed8\u8ba4\u6267\u884c\u3002": (
        '"%1" is on by default in um and has no disable argument; choosing "No" follows the default.'
    ),
    "\u4efb\u52a1\u5df2\u7ecf\u5728\u8fd0\u884c\u4e2d\u3002": "A task is already running.",
    "\u5171 %1": "Total %1",
    "\u5199\u5165\u89e3\u5bc6\u7ed3\u679c\u5931\u8d25\uff1a%1": "Failed to write the decryption result: %1",
    "\u51c6\u5907\u89e3\u5bc6 %1 \u4e2a\u6587\u4ef6\u3002": "Preparing to decrypt %1 file(s).",
    "\u5217\u8868\u4e3a\u7a7a\uff0c\u6b63\u5728\u626b\u63cf\u8f93\u5165\u76ee\u5f55: %1": "The list is empty; scanning the input folder: %1",
    "\u5339\u914d %1/%2": "Matching %1/%2",
    "\u542f\u52a8\u5931\u8d25: %1": "Failed to start: %1",
    "\u5904\u7406\u8d85\u65f6\uff08%1 \u79d2\uff09\uff0c\u7ec8\u6b62 %1 \u5e76\u8df3\u8fc7\u3002": "Timed out (%1 s); terminating %1 and skipping.",
    "\u5df2\u505c\u6b62\u89e3\u5bc6\uff0c\u672a\u5f00\u59cb\u7684\u6587\u4ef6\u5df2\u53d6\u6d88\u3002": "Decryption stopped; files not yet started were cancelled.",
    "\u5f00\u59cb\u5904\u7406: %1": "Processing: %1",
    "\u62d6\u5165\u6dfb\u52a0 %1 \u4e2a\u6587\u4ef6\uff08\u91cd\u590d %2\u3001\u975e\u52a0\u5bc6 %3\uff09": "Added %1 dropped file(s) (%2 duplicate(s), %3 non-encrypted)",
    "\u63a2\u6d4b %1 \u5931\u8d25\uff08\u9000\u51fa\u7801 %1\uff09": "Probe for %1 failed (exit code %1)",
    "\u6587\u4ef6\u4e0d\u5b58\u5728\u6216\u5df2\u88ab\u79fb\u52a8: %1": "The file does not exist or has been moved: %1",
    "\u65e0\u6cd5\u6253\u5f00\u5b98\u65b9\u7f51\u7ad9\uff1a%1": "Cannot open the official website: %1",
    "\u672a\u627e\u5230 %1\uff0c\u76f8\u5173\u80fd\u529b\u53ef\u80fd\u4e0d\u53ef\u7528\uff1a%1": "Cannot find %1; related features may be unavailable: %1",
    "\u672a\u627e\u5230%1 \u53ef\u6267\u884c\u6587\u4ef6\uff0c\u8bf7\u5728\u914d\u7f6e\u754c\u9762\u8bbe\u7f6e\u8def\u5f84\u3002\uff08%1\uff09": (
        "Cannot find the %1 executable; set its path in Settings. (%1)"
    ),
    "\u672a\u77e5\u5de5\u5177": "Unknown tool",
    "\u68c0\u6d4b\u5230\u52a0\u5bc6\u6587\u4ef6 %1 \u4e2a\uff1a\u5df2\u89e3\u5bc6 %2\uff0c\u5f85\u89e3\u5bc6 %3\u3002": (
        "Found %1 encrypted file(s): %2 decrypted, %3 pending."
    ),
    "\u68c0\u6d4b\u5f02\u5e38": "Detection error",
    "\u6b63\u5728\u505c\u6b62\u4efb\u52a1\uff08\u5728\u98de\u6587\u4ef6\u5c06\u5904\u7406\u5b8c\u6210\u540e\u9000\u51fa\uff09...": (
        "Stopping the task (in-flight files will finish before exit)..."
    ),
    "\u6ca1\u6709\u53ef\u89e3\u5bc6\u7684\u52a0\u5bc6\u6587\u4ef6\u3002": "No decryptable encrypted file found.",
    "\u6e90\u6587\u4ef6\u5220\u9664\u5931\u8d25\uff1a%1\uff08%1\uff09": "Failed to delete the source file: %1 (%1)",
    "\u7f16\u7801\u7b56\u7565\uff1a%1\uff08\u5f53\u524d\u94fe\u8def\u4ec5\u89e3\u5bc6\u4e0d\u8f6c\u7801\uff0c\u53c2\u6570\u6682\u5b58\uff09\u3002": (
        "Encoder policy: %1 (the current pipeline only decrypts; parameters are stored for later)."
    ),
    "\u89e3\u5bc6\u8c03\u5ea6\uff08%1\uff09\uff1a%1 \u4e2a\u4efb\u52a1 / %1 \u6761\u4e92\u65a5\u901a\u9053 / %1 \u4e2a\u5e76\u53d1 worker\u3002": (
        "Decryption schedule (%1): %1 task(s) / %1 exclusive channel(s) / %1 concurrent worker(s)."
    ),
    "\u8bbe\u7f6e\u5df2\u66f4\u65b0": "Settings updated",
    "\u8df3\u8fc7\uff08\u6587\u4ef6\u4e0d\u5b58\u5728\uff09: %1": "Skipped (file not found): %1",
    "\u8fdb\u7a0b\u542f\u52a8\u5931\u8d25\uff0c\u8bf7\u68c0\u67e5 %1 \u53ef\u6267\u884c\u6587\u4ef6\u8def\u5f84\u4e0e\u6743\u9650\u3002": (
        "Failed to start the process; check the path and permissions of %1."
    ),
    "\u8fdb\u7a0b\u9519\u8bef: %1": "Process error: %1",
    "\u90e8\u5206\u7f16\u7801\u5668\u4e0d\u53ef\u7528\uff08%1\uff09\uff0c\u8bf7\u68c0\u67e5 ffmpeg \u8def\u5f84\u6216\u8bbe\u7f6e\u9875\u9009\u62e9\u3002": (
        "Some encoders are unavailable (%1); check the ffmpeg path or the selection in Settings."
    ),
    "\u914d\u7f6e\u5c06\u5728\u91cd\u542f\u540e\u751f\u6548": "The configuration takes effect after restart",
    "\uff08\u8df3\u8fc7 %1\uff09": "(skipped %1)",
    "\u539f\u56fe": "Original",
    "\u5df2\u4fdd\u5b58\u5230\u97f3\u4e50\u6587\u4ef6\u540c\u76ee\u5f55": "Saved next to the music file",
    "\u70b9\u51fb\u5728\u6587\u4ef6\u7ba1\u7406\u5668\u4e2d\u6253\u5f00": "Click to open in File Explorer",
    "\u4e0d\u53ef\u7528": "Unavailable",
    "\u68c0\u6d4b\u4e2d...": "Detecting...",
}

# 日志 / 异常消息：这些文案经 translate_ui 在运行时查表，lupdate 不负责抽取。
_LOG_TRANSLATIONS: dict[str, str] = {
    "%1 %2 %3 KB/s \u9996\u5305 %4ms Range=%5 \u5171%6\u5b57\u8282": "%1 %2 %3 KB/s first packet %4ms Range=%5 total %6 bytes",
    "%1 %2 \u4e0d\u53ef\u7528\uff08%3\uff09": "%1 %2 unavailable (%3)",
    "%1 \u7684\u63a2\u6d4b\u7ed3\u679c\u4e0d\u662f JSON \u5bf9\u8c61": "%1 probe result is not a JSON object",
    "%1 \u8f93\u51fa: %2": "%1 output: %2",
    "MusicEx \u6587\u4ef6\u672a\u5185\u5d4c ekey\uff0c\u4e14 qmpc-mmkv-cli \u4e0d\u53ef\u7528": "No embedded ekey in MusicEx file, and qmpc-mmkv-cli is unavailable",
    "PCv1 ekey \u7f3a\u5931\u6216\u8fc7\u77ed\uff08len=%1\uff0c\u9700 \u2265100\uff09": "PCv1 ekey missing or too short (len=%1, need ≥100)",
    "QMC2 STag \u9700\u8981 ADB \u4ece\u8bbe\u5907\u8bfb\u53d6\u5bc6\u94a5\uff0c\u672c\u9879\u76ee\u5c1a\u672a\u63a5\u5165 ADB\uff1b\u8bf7\u5207\u6362\u56de um \u5f15\u64ce": "QMC2 STag requires ADB to read the key from the device; ADB is not integrated in this project. Please switch back to the um engine",
    "QMC2 \u63a2\u6d4b\u7ed3\u679c\u4e2d\u6ca1\u6709 ekey\uff08metadataType=%1\uff09": "No ekey in QMC2 probe result (metadataType=%1)",
    "SHOpenFolderAndSelectItems \u5931\u8d25\uff0c\u56de\u9000 explorer /select: %1": "SHOpenFolderAndSelectItems failed, falling back to explorer /select: %1",
    "Shell API \u539f\u578b\u58f0\u660e\u5931\u8d25\uff0c\u56de\u9000 explorer /select: %1": "Failed to declare Shell API prototypes, falling back to explorer /select: %1",
    "qmpc \u672a\u80fd\u63d0\u53d6 %1 \u7684 ekey\uff08exit=%2\uff09%3": "qmpc failed to extract ekey for %1 (exit=%2)%3",
    "qmpc \u91cd\u8bd5\u540e\u4ecd\u672a\u53d6\u5f97 ekey": "qmpc still did not obtain ekey after retries",
    "um-cli-rs %1 \u63a2\u6d4b\u5b8c\u6210\uff0c\u8fdb\u5165\u89e3\u5bc6\u9636\u6bb5: %2": "um-cli-rs %1 probe complete, entering decryption stage: %2",
    "um-cli-rs \u4e0d\u652f\u6301\u8be5\u6587\u4ef6\u683c\u5f0f\uff1a%1": "um-cli-rs does not support this file format: %1",
    "um-cli-rs \u5f15\u64ce\u5931\u8d25: %1 - %2": "um-cli-rs engine failed: %1 - %2",
    "um-cli-rs \u65e0\u6cd5\u89e3\u5bc6\u9177\u72d7\u5bc6\u94a5\u6570\u636e\u5e93": "um-cli-rs failed to decrypt the Kugou key database",
    "\u4e0b\u8f7d\u4fe1\u53f7\u5df2\u8df3\u8fc7\uff08\u4fe1\u53f7\u6e90\u4e0d\u53ef\u7528\uff09: %1 - %2": "Download signal skipped (source unavailable): %1 - %2",
    "\u4e0b\u8f7d\u6587\u4ef6\u4e0d\u662f\u6709\u6548\u7684 zip \u538b\u7f29\u5305": "Downloaded file is not a valid zip archive",
    "\u4e0b\u8f7d\u670d\u52a1\u9000\u51fa\u6e05\u7406\u5f02\u5e38: %1": "Exception while cleaning up download service on exit: %1",
    "\u4e0b\u8f7d\u7ed3\u679c\u4e3a\u7a7a\u6587\u4ef6": "Download result is an empty file",
    "\u4e0d\u652f\u6301\u9177\u6211\u52a0\u5bc6\u7248\u672c %1": "Unsupported Kuwo encryption version %1",
    "\u4e0d\u652f\u6301\u9177\u72d7\u52a0\u5bc6\u7248\u672c %1": "Unsupported Kugou encryption version %1",
    "\u4fdd\u5b58\u5c01\u9762\u5931\u8d25: %1 (%2)": "Failed to save cover: %1 (%2)",
    "\u5168\u90e8\u4e0b\u8f7d\u6e90\u5747\u5931\u8d25: %1 | \u5c1d\u8bd5: %2": "All download sources failed: %1 | attempts: %2",
    "\u5185\u7f6e\u76ee\u5f55\u4e0e PATH \u4e2d\u5747\u672a\u627e\u5230\u53ef\u6267\u884c\u6587\u4ef6\uff1a%1": "Executable not found in built-in directories or PATH: %1",
    "\u5199\u5165\u89e3\u5bc6\u7ed3\u679c\u5931\u8d25: %1": "Failed to write decryption result: %1",
    "\u5206\u6bb5\u4e0b\u8f7d\u5927\u5c0f\u4e0d\u7b26: %1/%2": "Segmented download size mismatch: %1/%2",
    "\u5206\u6bb5\u5e76\u884c\u4e0b\u8f7d %1: %2 \u6bb5 / %3 \u5b57\u8282 / %4": "Parallel segmented download %1: %2 segments / %3 bytes / %4",
    "\u5206\u6bb5\u5e76\u884c\u5931\u8d25\uff0c\u6539\u7528\u5355\u8fde\u63a5\uff08%1 / %2 \u6bb5\uff09: %3": "Parallel segmentation failed, falling back to single connection (%1 / %2 segments): %3",
    "\u5206\u6bb5\u8bf7\u6c42\u672a\u8fd4\u56de 206\uff08HTTP %1\uff09": "Range request did not return 206 (HTTP %1)",
    "\u5220\u9664\u6587\u4ef6\u5931\u8d25: %1 (%2)": "Failed to delete file: %1 (%2)",
    "\u538b\u7f29\u5305\u4e2d\u672a\u627e\u5230 %1": "%1 not found in archive",
    "\u53d1\u5e03\u4fe1\u606f\u8bf7\u6c42\u5931\u8d25\uff08\u7b2c %1/%2 \u6b21\uff09: %3 | %4": "Release info request failed (attempt %1/%2): %3 | %4",
    "\u53d1\u5e03\u9875\u6ca1\u6709\u5339\u914d Windows x64 \u7684\u538b\u7f29\u5305\u8d44\u4ea7": "No Windows x64 archive asset matched on the release page",
    "\u542f\u52a8\u547d\u4ee4: %1 %2": "Launch command: %1 %2",
    "\u5a92\u4f53\u5c31\u7eea\u901a\u77e5\u5931\u8d25: %1": "Media-ready notification failed: %1",
    "\u5a92\u4f53\u63a2\u6d4b\u5f02\u5e38: %1 (%2)": "Media probe exception: %1 (%2)",
    "\u5de5\u5177 %1 \u4e0b\u8f7d\u7ebf\u7a0b\u5f02\u5e38: %2": "Download thread for tool %1 raised an exception: %2",
    "\u5de5\u5177\u4e0b\u8f7d\u4efb\u52a1\u5f02\u5e38: %1": "Tool download task exception: %1",
    "\u5de5\u5177\u4e0b\u8f7d\u4efb\u52a1\u9000\u51fa: %1": "Tool download task exited: %1",
    "\u5de5\u5177\u4e0b\u8f7d\u5931\u8d25 %1: %2 | \u53d1\u5e03\u9875=%3 | \u8d44\u4ea7=%4 | \u4e0b\u8f7d\u5730\u5740=%5 | \u5b9e\u9645\u6e90=%6 | \u8017\u65f6=%7s": "Tool download failed for %1: %2 | release=%3 | asset=%4 | url=%5 | source=%6 | elapsed=%7s",
    "\u5de5\u5177\u4e0b\u8f7d\u5931\u8d25\uff08%1 / %2 / \u7b2c %3/%4 \u8f6e\uff09: %5 | %6": "Tool download failed (%1 / %2 / attempt %3/%4): %5 | %6",
    "\u5de5\u5177\u5df2\u4e0b\u8f7d %1: %2": "Tool downloaded %1: %2",
    "\u5de5\u5177\u68c0\u6d4b\u4efb\u52a1\u5f02\u5e38: %1": "Tool detection task exception: %1",
    "\u5de5\u5177\u68c0\u6d4b\u4efb\u52a1\u5f02\u5e38\u9000\u51fa\uff08\u53ef\u80fd\u4e3a\u9000\u51fa\u7ade\u6001\uff09: %1": "Tool detection task exited abnormally (possible exit race): %1",
    "\u5de5\u5177\u68c0\u6d4b\u515c\u5e95\u5e7f\u64ad\u65f6\u5bf9\u8c61\u5df2\u9500\u6bc1\uff0c\u5ffd\u7565": "Object destroyed during fallback tool-detection broadcast; ignoring",
    "\u5df2\u4ece\u5f85\u5904\u7406\u961f\u5217\u79fb\u9664: %1": "Removed from pending queue: %1",
    "\u5df2\u6309\u8bbe\u7f6e\u5220\u9664\u6e90\u6587\u4ef6: %1": "Source file deleted per settings: %1",
    "\u5e76\u53d1\u4e0b\u8f7d %1 \u4e2a\u5de5\u5177: %2": "Downloading %1 tools concurrently: %2",
    "\u63a2\u6d4b ffmpeg \u7f16\u7801\u5668\u5931\u8d25: %1": "Failed to probe ffmpeg encoders: %1",
    "\u6587\u4ef6\u5904\u7406\u5b8c\u6210: %1 \u9000\u51fa\u7801=%2": "File processing finished: %1 exit code=%2",
    "\u6587\u4ef6\u5904\u7406\u8d85\u65f6\u88ab\u7ec8\u6b62: %1": "File processing timed out and was terminated: %1",
    "\u6587\u4ef6\u89e3\u5bc6\u5931\u8d25\uff08\u8df3\u8fc7\uff09: %1 \u9000\u51fa\u7801=%2": "File decryption failed (skipped): %1 exit code=%2",
    "\u65e0\u6cd5\u89e3\u6790 %1 \u7684\u63a2\u6d4b\u8f93\u51fa\uff08\u4e0d\u662f\u5408\u6cd5 JSON\uff09\uff1a%2": "Failed to parse probe output from %1 (not valid JSON): %2",
    "\u65e0\u6cd5\u89e3\u6790\u53d1\u5e03\u4fe1\u606f": "Failed to parse release information",
    "\u672a\u4f7f\u7528": "unused",
    "\u672a\u627e\u5230\u9177\u72d7\u672c\u5730\u5bc6\u94a5\u5e93\uff1a%1": "Local Kugou key database not found: %1",
    "\u672a\u77e5": "unknown",
    "\u672a\u77e5\u7684\u5b50\u547d\u4ee4\uff1a%1": "Unknown subcommand: %1",
    "\u672a\u89e3\u6790": "unresolved",
    "\u7528\u6237\u8bf7\u6c42\u505c\u6b62\u89e3\u5bc6\u4efb\u52a1": "User requested to stop the decryption task",
    "\u7ebf\u8def\u63a2\u6d4b %1: %2": "Route probe %1: %2",
    "\u7ebf\u8def\u63a2\u6d4b\u5168\u90e8\u5931\u8d25 %1: %2": "All route probes failed %1: %2",
    "\u7ebf\u8def\u63a2\u6d4b\u8d85\u51fa %1s \u9884\u7b97\uff0c\u5148\u7528\u5df2\u8fd4\u56de\u7684 %2/%3 \u6761\u7ed3\u679c": "Route probe exceeded %1s budget; using %2/%3 returned results",
    "\u7ebf\u8def\u9009\u62e9 %1: \u955c\u50cf\u4f18\u5148 \u2192 %2": "Route selected %1: mirror preferred → %2",
    "\u7f16\u7801\u7b56\u7565: %1": "Encoding strategy: %1",
    "\u83b7\u53d6 %1 \u7248\u672c\u5931\u8d25\uff08%2\uff09: %3": "Failed to get %1 version (%2): %3",
    "\u89e3\u5bc6\u542f\u52a8\u5931\u8d25: %1": "Failed to start decryption: %1",
    "\u89e3\u5bc6\u542f\u52a8\u5931\u8d25: \u6ca1\u6709\u53ef\u89e3\u5bc6\u7684\u52a0\u5bc6\u6587\u4ef6": "Failed to start decryption: no encrypted files to decrypt",
    "\u8bbe\u7f6e\u5b50\u8fdb\u7a0b\u7a7a\u95f2\u4f18\u5148\u7ea7\u5931\u8d25: %1": "Failed to set idle priority for child process: %1",
    "\u8be5 QQ \u97f3\u4e50\u683c\u5f0f\u5c5e\u4e8e QMCv1\uff0cum-cli-rs \u5b98\u65b9\u6d41\u7a0b\u672a\u8986\u76d6\uff1b\u8bf7\u5207\u6362\u56de um \u5f15\u64ce": "This QQ Music format is QMCv1, which the official um-cli-rs flow does not cover; please switch back to the um engine",
    "\u8bfb\u53d6\u9177\u72d7\u5bc6\u94a5\u5e93\u5931\u8d25\uff1a%1": "Failed to read Kugou key database: %1",
    "\u8c03\u7528 qmpc-mmkv-cli \u5931\u8d25\uff1a%1": "Failed to call qmpc-mmkv-cli: %1",
    "\u8df3\u8fc7\u4e0d\u5b58\u5728\u7684\u6587\u4ef6: %1": "Skipped missing file: %1",
    "\u8f93\u51fa\u76ee\u5f55\u626b\u63cf\u901a\u77e5\u5931\u8d25: \u4ee3\u6b21 %1, %2": "Output directory scan notification failed: generation %1, %2",
    "\u9000\u51fa\u6e05\u7406\u5f02\u5e38: %1": "Exception during exit cleanup: %1",
    "\u914d\u7f6e\u7684\u53ef\u6267\u884c\u6587\u4ef6\u4e0d\u5b58\u5728\uff1a%1": "Configured executable does not exist: %1",
    "\u9177\u6211 v2 \u9700\u8981 ADB \u4ece\u8bbe\u5907\u8bfb\u53d6\u5bc6\u94a5\uff0c\u672c\u9879\u76ee\u5c1a\u672a\u63a5\u5165 ADB\uff1b\u8bf7\u5207\u6362\u56de um \u5f15\u64ce": "Kuwo v2 requires ADB to read the key from the device; ADB is not integrated in this project. Please switch back to the um engine",
    "\u9177\u6211\u97f3\u9891\u4fe1\u606f\u7f3a\u5c11 version": "Kuwo audio info is missing version",
    "\u9177\u72d7 v5 \u97f3\u9891\u4fe1\u606f\u7f3a\u5c11 audioHash": "Kugou v5 audio info is missing audioHash",
    "\u9177\u72d7\u5bc6\u94a5\u5e93\u4e2d\u627e\u4e0d\u5230 audioHash=%1 \u5bf9\u5e94\u7684\u5bc6\u94a5": "No key for audioHash=%1 found in Kugou key database",
    "\u9177\u72d7\u97f3\u9891\u4fe1\u606f\u7f3a\u5c11 cryptoVersion": "Kugou audio info is missing cryptoVersion",
    "\u89e3\u5bc6\u6210\u529f: %1 -> %2": "Decryption succeeded: %1 -> %2",
    "\u89e3\u5bc6\u5931\u8d25: %1 (%2)": "Decryption failed: %1 (%2)",
    "\u4efb\u52a1\u6267\u884c\u5931\u8d25: %1": "Task failed: %1",
    "\u672a\u77e5\u6587\u4ef6": "unknown file",
    "\u8f93\u51fa\u6587\u4ef6": "output file",
    "\u672a\u77e5\u9519\u8bef": "unknown error",
    "\u8fd4\u56de HTML \u9875\u9762": "returned an HTML page",
    "\u7b2c%1\u8f6e": "attempt %1",
    "\u672a\u63a2\u6d4b\u5230": "none detected",
    "\u5355\u58f0\u9053": "Mono",
    "\u7acb\u4f53\u58f0": "Stereo",
    "5.1 \u58f0\u9053": "5.1 channels",
    "7.1 \u58f0\u9053": "7.1 channels",
}
TRANSLATIONS.update(_LOG_TRANSLATIONS)

# 计数组合模板：两页计数标签按状态词组合拼接（如「已解密 3 · 已添加 1 · 共 4」），
# 逐一手写会随状态数组合爆炸，这里按代码中的固定顺序程序化生成全部组合。
_WORD_EN = {
    "\u5df2\u89e3\u5bc6": "Decrypted",
    "\u5df2\u6dfb\u52a0": "Added",
    "\u5f85\u89e3\u5bc6": "Pending",
    "\u89e3\u5bc6\u4e2d": "Decrypting",
    "\u5931\u8d25": "Failed",
}
_COUNT_SUFFIXES = (
    (" \u00b7 \u5171 %1", " · Total %1"),
    (" \u00b7 \u5339\u914d %1/%1", " · Matching %1/%1"),
)
for _seq in (
    ("\u5df2\u89e3\u5bc6", "\u5df2\u6dfb\u52a0"),
    ("\u5f85\u89e3\u5bc6", "\u89e3\u5bc6\u4e2d", "\u5df2\u89e3\u5bc6", "\u5931\u8d25"),
):
    for _r in range(1, len(_seq) + 1):
        for _combo in itertools.combinations(_seq, _r):
            _zh = " · ".join(f"{_w} %1" for _w in _combo)
            _en = " · ".join(f"{_WORD_EN[_w]} %1" for _w in _combo)
            TRANSLATIONS[_zh] = _en
            for _szh, _sen in _COUNT_SUFFIXES:
                TRANSLATIONS[_zh + _szh] = _en + _sen
# 空摘要（无任何状态时显示 0）的组合
TRANSLATIONS["%1 \u00b7 \u5171 %1"] = "%1 · Total %1"
TRANSLATIONS["%1 \u00b7 \u5339\u914d %1/%1"] = "%1 · Matching %1/%1"

# 源码文案已统一为英文原文；中文模式按反向映射回填。重复英译取字典中首个中文。
EN_TO_ZH: dict[str, str] = {}
for _zh, _en in TRANSLATIONS.items():
    EN_TO_ZH.setdefault(_en, _zh)


def _source_files() -> list[str]:
    "\u62bd\u53d6\u8303\u56f4\uff1a\u5168\u90e8\u6e90\u7801\uff08resource_rc.py \u662f\u751f\u6210\u7269\uff0c\u8df3\u8fc7\uff09\u3002"
    files = [str(p.relative_to(ROOT)) for p in sorted((ROOT / "app").rglob("*.py"))]
    files = [f for f in files if not f.endswith("resource_rc.py")]
    files.append("main.py")
    return files


def _lupdate(language: str) -> Path:
    "\u7528 lupdate \u62bd\u53d6 self.tr()/translate_ui() \u5230 ts\u3002"
    ts_path = HERE / f"{language}.ts"
    ts_path.unlink(missing_ok=True)  # 避免旧 ts 的语言/obsolete 词条干扰抽取
    subprocess.run(
        [
            LUPDATE,
            "-extensions",
            "py",
            "-tr-function-alias",
            "tr+=translate_ui",
            "-source-language",
            "en_US",
            "-target-language",
            language,
            "-no-obsolete",
            "-locations",
            "none",
            *_source_files(),
            "-ts",
            str(ts_path),
        ],
        cwd=ROOT,
        check=True,
    )
    return ts_path


def _fill_translations(ts_path: Path, language: str) -> set[str]:
    "\u6309 EN_TO_ZH \u586b\u4e2d\u6587\u8bd1\u6587\uff1ben_US \u505a identity \u6620\u5c04\u3002\u8fd4\u56de\u7f3a\u4e2d\u6587\u8bd1\u6587\u7684\u82f1\u6587\u539f\u6587\u3002"
    tree = ET.parse(ts_path)
    root = tree.getroot()
    root.set("sourcelanguage", "en_US")
    root.set("language", language)

    missing: set[str] = set()
    for context in root.findall("context"):
        name_node = context.find("name")
        if name_node is None:
            name_node = ET.Element("name")
            context.insert(0, name_node)
        if not name_node.text:
            name_node.text = "UI"  # 模块级 translate_ui 落到这里
        for message in context.findall("message"):
            source = message.findtext("source") or ""
            node = message.find("translation")
            if node is None:
                node = ET.SubElement(message, "translation")
            if language == "en_US":
                node.text = source
            elif source in EN_TO_ZH:
                node.text = EN_TO_ZH[source]
            else:
                node.text = source
                missing.add(source)
            node.attrib.pop("type", None)

    # translate_ui() 运行时以 UI 上下文查表；把字典全量补进 UI 上下文
    ui_context = next(
        (c for c in root.findall("context") if c.findtext("name") == "UI"),
        None,
    )
    if ui_context is None:
        ui_context = ET.SubElement(root, "context")
        ET.SubElement(ui_context, "name").text = "UI"
    existing = {m.findtext("source") for m in ui_context.findall("message")}
    for source, target in EN_TO_ZH.items():
        if source in existing:
            continue
        message = ET.SubElement(ui_context, "message")
        ET.SubElement(message, "source").text = source
        ET.SubElement(message, "translation").text = source if language == "en_US" else target

    ET.indent(tree, space="  ")
    tree.write(ts_path, encoding="utf-8", xml_declaration=True)
    return missing


def main() -> None:
    all_missing: set[str] = set()
    for language in ("en_US", "zh_CN"):
        ts_path = _lupdate(language)
        all_missing |= _fill_translations(ts_path, language)
        subprocess.run(
            [LRELEASE, str(ts_path), "-qm", str(HERE / f"{language}.qm")],
            cwd=ROOT,
            check=True,
        )

    subprocess.run(
        [
            RCC,
            str(ROOT / "app" / "resource" / "resource.qrc"),
            "-o",
            str(ROOT / "app" / "resource" / "resource_rc.py"),
        ],
        cwd=ROOT,
        check=True,
    )

    if all_missing:
        print(
            f"\u8b66\u544a\uff1a{len(all_missing)} \u6761\u82f1\u6587\u6587\u6848\u65e0\u4e2d\u6587\u8bd1\u6587\uff0c\u4e2d\u6587\u6a21\u5f0f\u5c06\u663e\u793a\u82f1\u6587\uff1a"
        )
        for source in sorted(all_missing):
            print(f"  - {source}")
    print(f"generated {len(EN_TO_ZH)} translation entries -> en_US.qm / zh_CN.qm + resource_rc.py")


if __name__ == "__main__":
    main()
