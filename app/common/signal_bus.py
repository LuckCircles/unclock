# coding: utf-8
"""全局信号总线 —— 解耦 view / service / components 之间的通信。

view 与 service 之间不持有对方引用，统一通过 ``signalBus`` 收发事件。
"""

from PySide6.QtCore import QObject, Signal


class SignalBus(QObject):
    """跨层事件总线（全局单例 ``signalBus``）。"""

    # ===== 转换控制（view → service） =====
    request_start = Signal()
    request_stop = Signal()

    # ===== 转换事件（service → view） =====
    conversion_started = Signal(int)          # total（本轮任务文件总数，供进度条计算）
    conversion_finished = Signal(int)        # exit_code
    file_started = Signal(str)              # file_path
    file_finished = Signal(str, bool)       # file_path, success
    file_cancelled = Signal(str)            # file_path（用户停止任务时未处理完的文件）
    log_emitted = Signal(str, str)          # message, level
    toast_requested = Signal(str, str)      # message, level（请求首页弹 InfoBar 浮层）

    # ===== 工具检测（service → home / main window） =====
    tools_detected = Signal(object)           # ToolsReport（见 service/tool_detector.py）
    # 单个工具的检查/版本结果：key, version, ready, source（逐卡回填，不等整批完成）
    tool_status = Signal(str, str, bool, str)
    # 检测结束时缺失的工具 key 列表（service → main window，弹出下载提示）
    tools_missing = Signal(object)
    # 单个工具下载进度：key, 详情文案, 百分比(0-100), 速度(B/s), 剩余秒数(-1=未知)
    # （service → main window → 弹窗；速度与剩余时间显示在进度条右侧）
    tool_download_progress = Signal(str, str, int, float, int)
    # 整批下载结果：dict[key] = (success, path, message)
    tool_download_done = Signal(object)
    # 设置页手动指定工具路径后触发重新检测（view → main window → service）
    tool_paths_changed = Signal()

    # ===== 路径变更 / 队列管理 =====
    paths_changed = Signal()                # 输入/输出目录变更
    queue_remove = Signal(str)              # file_path（从解密待处理队列移除，移交出列表/删除）


signalBus = SignalBus()
