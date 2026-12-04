"Windows \u6587\u4ef6\u5c5e\u6027\u7248\u672c\u8bfb\u53d6 \u2014\u2014 \u4ec5\u7528\u6807\u51c6\u5e93\uff0c\u4f9b\u5de5\u5177\u68c0\u6d4b\u4f18\u5148\u53d6\u7248\u672c\u53f7\u3002\n\n\u8d44\u6e90\u7ba1\u7406\u5668\u300c\u5c5e\u6027 \u2192 \u8be6\u7ec6\u4fe1\u606f \u2192 \u6587\u4ef6\u7248\u672c / \u4ea7\u54c1\u7248\u672c\u300d\u5bf9\u5e94 PE \u7684 VS_VERSIONINFO\n\u5b57\u7b26\u4e32\u8d44\u6e90\uff1bGo \u7f16\u8bd1\u7684 exe \u901a\u5e38\u6ca1\u6709\u8be5\u8d44\u6e90\uff0c\u6b64\u65f6\u8fd4\u56de ``None``\uff0c\u7531\u8c03\u7528\u65b9\u56de\u9000\u5230\n\u547d\u4ee4\u884c\u7248\u672c\u53c2\u6570\u3002\u975e Windows \u5e73\u53f0\u540c\u6837\u8fd4\u56de ``None``\u3002\n"

import ctypes
import struct
import sys
from pathlib import Path


def read_file_version(path) -> str | None:
    "\u4ece exe \u6587\u4ef6\u5c5e\u6027\u8bfb\u53d6\u7248\u672c\u53f7\uff0c\u65e0\u6cd5\u63d0\u53d6\u65f6\u8fd4\u56de ``None``\u3002\n\n    \u4f18\u5148\u7ea7\uff1aFileVersion \u2192 ProductVersion \u2192 VS_FIXEDFILEINFO \u6570\u5b57\u7248\u672c\u3002\n"
    if sys.platform != "win32":
        return None

    file_path = str(path or "")
    if not file_path or not Path(file_path).is_file():
        return None

    try:
        from ctypes import wintypes

        version_dll = ctypes.WinDLL("version", use_last_error=True)

        get_size = version_dll.GetFileVersionInfoSizeW
        get_size.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(wintypes.DWORD)]
        get_size.restype = wintypes.DWORD
        size = get_size(file_path, None)
        if not size:
            return None

        get_info = version_dll.GetFileVersionInfoW
        get_info.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p]
        get_info.restype = wintypes.BOOL
        buffer = ctypes.create_string_buffer(size)
        if not get_info(file_path, 0, size, buffer):
            return None

        query = version_dll.VerQueryValueW
        query.argtypes = [
            ctypes.c_void_p,
            wintypes.LPCWSTR,
            ctypes.POINTER(ctypes.c_void_p),
            ctypes.POINTER(wintypes.UINT),
        ]
        query.restype = wintypes.BOOL

        def _read_block(sub_block: str, as_text: bool = True):
            ptr = ctypes.c_void_p()
            length = wintypes.UINT()
            if not query(buffer, sub_block, ctypes.byref(ptr), ctypes.byref(length)):
                return None
            if not ptr.value or not length.value:
                return None
            if as_text:
                # 字符串以 WCHAR'\0' 结尾，按 wstring_at 读到结尾即可
                return ctypes.wstring_at(ptr.value).strip() or None
            return ctypes.string_at(ptr.value, length.value)

        # StringFileInfo 需先经 Translation 块拿到语言/代码页组合
        translations = _read_block("\\VarFileInfo\\Translation", as_text=False)
        if translations:
            for offset in range(0, len(translations) - 3, 4):
                lang, codepage = struct.unpack_from("<HH", translations, offset)
                key = f"{lang:04x}{codepage:04x}"
                for field in ("FileVersion", "ProductVersion"):
                    value = _read_block(f"\\StringFileInfo\\{key}\\{field}")
                    if value:
                        return value

        # 字符串资源缺失时退到 VS_FIXEDFILEINFO 的四段数字版本
        fixed = _read_block("\\", as_text=False)
        if fixed and len(fixed) >= 16:
            _, _, ms, ls = struct.unpack_from("<IIII", fixed, 0)
            parts = [str(ms >> 16), str(ms & 0xFFFF), str(ls >> 16), str(ls & 0xFFFF)]
            while len(parts) > 2 and parts[-1] == "0":
                parts.pop()
            return ".".join(parts)
        return None
    except (OSError, ValueError, struct.error, ctypes.ArgumentError):
        # 无版本资源 / 版本 DLL 不可用 / 字段异常：视为无法从文件属性提取
        return None
