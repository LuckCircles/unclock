"\u5168\u5c40\u4fe1\u53f7\u603b\u7ebf \u2014\u2014 \u89e3\u8026 view / service / components \u4e4b\u95f4\u7684\u901a\u4fe1\u3002\n\nview \u4e0e service \u4e4b\u95f4\u4e0d\u6301\u6709\u5bf9\u65b9\u5f15\u7528\uff0c\u7edf\u4e00\u901a\u8fc7 ``signalBus`` \u6536\u53d1\u4e8b\u4ef6\u3002\n"

from PySide6.QtCore import QObject, Signal


class SignalBus(QObject):
    "\u8de8\u5c42\u4e8b\u4ef6\u603b\u7ebf\uff08\u5168\u5c40\u5355\u4f8b ``signalBus``\uff09\u3002"

    # ===== 转换控制（view → service） =====
    request_start = Signal()
    request_stop = Signal()

    # ===== 转换事件（service → view） =====
    conversion_started = Signal(int)  # total（本轮任务文件总数，供进度条计算）
    conversion_finished = Signal(int)  # exit_code
    file_started = Signal(str)  # file_path
    file_finished = Signal(str, bool)  # file_path, success
    file_cancelled = Signal(str)  # file_path（用户停止任务时未处理完的文件）
    log_emitted = Signal(str, str)  # message, level
    toast_requested = Signal(str, str)  # message, level（请求首页弹 InfoBar 浮层）

    # ===== 工具检测（service → home / main window） =====
    tools_detected = Signal(object)  # ToolsReport（见 service/tool_detector.py）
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
    paths_changed = Signal()  # 输入/输出目录变更
    queue_remove = Signal(str)  # file_path（从解密待处理队列移除，移交出列表/删除）


signalBus = SignalBus()
