"\u5e94\u7528\u5165\u53e3\u7684 Application \u5305\u88c5\uff08\u542b Windows \u5355\u5b9e\u4f8b\u9501\uff09\u3002"

import ctypes
import sys
from ctypes import wintypes

from PySide6.QtWidgets import QApplication

# 单实例互斥体名（本会话命名空间，足够防止同一用户重复启动）
_MUTEX_NAME = "unclock_single_instance_mutex"
_ERROR_ALREADY_EXISTS = 183


class SingletonApplication(QApplication):
    "\u5e94\u7528\u5bf9\u8c61\uff1a\u5e26\u5355\u5b9e\u4f8b\u9501\u2014\u2014\u5df2\u6709\u5b9e\u4f8b\u5728\u8fd0\u884c\u65f6\uff0c\u518d\u542f\u52a8\u5219\u63d0\u793a\u5e76\u9000\u51fa\u3002\n\n    \u975e Windows \u5e73\u53f0\u4e0d\u53d6\u9501\uff08\u9000\u56de\u5141\u8bb8\u591a\u5f00\uff09\uff1b\u53d6\u9501\u5931\u8d25\u4e5f\u4e0d\u81f4\u547d\u3002\n"

    def __init__(self, argv, name: str = "unclock"):
        super().__init__(argv)
        self.setApplicationName(name)
        self.setApplicationDisplayName("Music Unlock Tool")
        self._mutex_handle = None
        self._already_running = False
        self._acquire_single_instance()

    def _acquire_single_instance(self):
        "\u521b\u5efa\u547d\u540d\u4e92\u65a5\u4f53\uff1b\u82e5\u5df2\u5b58\u5728\uff08GetLastError==ERROR_ALREADY_EXISTS\uff09\u5219\u5df2\u6709\u5b9e\u4f8b\u3002\n\n        \u4e92\u65a5\u4f53\u53e5\u67c4\u987b\u5728\u8fdb\u7a0b\u751f\u547d\u5468\u671f\u5185\u4fdd\u6301\u4e0d\u5173\uff0c\u6545\u5b58\u4e3a\u5b9e\u4f8b\u5c5e\u6027\u3002\n"
        if sys.platform != "win32":
            return
        try:
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.CreateMutexW.restype = wintypes.HANDLE
            kernel32.CreateMutexW.argtypes = (
                wintypes.LPCVOID,
                wintypes.BOOL,
                wintypes.LPCWSTR,
            )
            self._mutex_handle = kernel32.CreateMutexW(None, False, _MUTEX_NAME)
            self._already_running = ctypes.get_last_error() == _ERROR_ALREADY_EXISTS
        except Exception as exc:  # noqa: BLE001
            # 取锁失败不致命：退回允许多开
            self._mutex_handle = None
            self._already_running = False
            print(f"[app] Failed to acquire the single-instance lock: {exc}")

    @property
    def already_running(self) -> bool:
        "\u662f\u5426\u5df2\u6709\u53e6\u4e00\u4e2a\u5b9e\u4f8b\u5728\u8fd0\u884c\u3002"
        return self._already_running
