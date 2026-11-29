# coding: utf-8
"""工具自动下载服务 —— 从官方发布页获取缺失的 exe，解压后放入项目 tools 目录。

分层：只依赖 common，不 import view；结果全部经 signalBus 广播。

URL 来源（用户 2026-11-27 指定）：
- um:        https://git.um-react.app/um/cli/releases
- ffmpeg:    https://github.com/jellyfin/jellyfin-ffmpeg/releases/
- qmpc:      https://git.um-react.app/um/qmpc-mmkv/releases
- um_cli_rs: https://git.um-react.app/um/lib_um_crypto_rust/releases/

实现要点：
- 发布信息走各站 API（Gitea: /api/v1/repos/.../releases?limit=1；GitHub:
  /repos/.../releases/latest），避免解析 HTML；资产按 Windows x64 优先匹配。
- 线路探测（用户 2026-11-27 追加）：下载前并发探测所有候选线路（镜像前缀 +
  官方直连），各自读前 256KB 测首包延迟与实测速率；返回 HTML 错误页、403/404、
  超时的线路直接剔除。整体只等 2.5 秒预算，超预算用已返回结果先开工，挂住的
  镜像不阻塞下载。排序时镜像优先：镜像速率达到最佳线路的 70% 就优先使用，
  否则用更快的那条，保证「优先镜像」又不多花时间。
- 提速：多个缺失工具并发下载；选中线路支持 Range 时按文件大小自适应 4/6/8 段
  并行写入同一文件，不支持、文件过小或服务器拒绝并发时回退单连接。重试/取消照旧生效。
- 下载进度只通过 tool_download_progress 发给弹窗（含速度与剩余秒数），不写入
  运行日志；日志仅保留开始 / 单工具成功或失败 / 安装完成等关键节点，失败时
  额外记录 URL、来源、重试轮次、HTTP 状态与耗时。
- 弹窗的「取消下载」通过 ToolDownloader.cancel_async() 设置线程事件，
  任务在发布信息重试、每个下载分块及解压前检查，立即中止并回包。
- 压缩包先下载到临时缓存目录（cfg.temp_dir），校验后只复制目标 exe 到 tools/；
  目录不存在时自动新建。配置路径在 view 层（MainWindow）写回并触发重新检测。
"""

import json
import os
import re
import shutil
import socket
import tempfile
import threading
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, QThreadPool

from ..common.config import PROJECT_ROOT, TOOL_LABELS, cfg
from ..common.i18n import translate_ui
from ..common.logger import logger
from ..common.signal_bus import signalBus

# 网络超时（秒）：发布信息 / 下载单个压缩包（Gitea 大文件首字节偶发很慢，留足余量）
_API_TIMEOUT_S = 30
_DOWNLOAD_TIMEOUT_S = 90
# 连接超时单独收紧：socket 建连/TLS 握手阶段没有 response 可关闭，
# 缩短它可保证「取消下载」不会长时间卡在握手上。
_CONNECT_TIMEOUT_S = 15
# Gitea 直连重试次数（TLS 握手偶发超时，重试即可恢复）
_DIRECT_RETRIES = 3
# GitHub 加速前缀：拼上完整 GitHub 链接即可。2026-11-27 用真实 Release 资产
# （jellyfin-ffmpeg 68MB）跑 3 轮取中位数，最终只留 4 条「常用 + 实测快」：
#   gh.monlor.com   140 KB/s  首包 1.4s（最稳）
#   gh-proxy.org    134 KB/s  首包 1.3s（最稳）
#   gh-proxy.com     68 KB/s  首包 1.8s（老牌常用）
#   hk.gh-proxy.org  71 KB/s  首包 1.6s（香港节点）
# 淘汰：ghfast.top 49 KB/s 首包 4.1s、ghproxy.net 44 KB/s 波动大，
#       gitproxy.mrhjx.cn 握手超时、edgeone.gh-proxy.org TLS EOF、
#       gh.ddlc.top 429 限流、gh.llkk.cc / github.moeyy.xyz 502。
# 具体用哪条仍由下载前探测决定（镜像达标优先）。若你的网络里 ghfast.top 更快，
# 直接把它加回这里即可。
_GITHUB_MIRRORS = (
    "https://gh.monlor.com/",
    "https://gh-proxy.org/",
    "https://gh-proxy.com/",
    "https://hk.gh-proxy.org/",
)
# Gitea 站点（git.um-react.app）：多数 GitHub 代理不转发，探测会识别 403/404 并剔除；
# 留两条碰运气，直连兜底。
_GITEA_MIRRORS = (
    "https://gh-proxy.org/",
    "https://gh-proxy.com/",
)
# 下载分块大小：64KB，兼顾进度反馈与系统调用开销
_CHUNK_SIZE = 64 * 1024
# 线路探测：每条约读 256KB 估算速率；单条最多等 5 秒，整体只等 2.5 秒预算，
# 超预算就先用手上结果开始下载（不让一条挂掉的镜像拖住整个下载）。
_PROBE_BYTES = 256 * 1024
_PROBE_CHUNK = 32 * 1024
_PROBE_TIMEOUT_S = 5
_PROBE_READ_TIMEOUT_S = 2
_PROBE_BUDGET_S = 2.5
# 镜像优先系数：镜像实测速率 ≥ 最佳线路的 70% 就优先用镜像
_MIRROR_PREFERENCE = 0.7
# 分段并行：按文件大小自适应段数；小于 2MB 时单连接更快，跳过分段开销
_SEGMENT_MIN_BYTES = 2 * 1024 * 1024
_SEGMENT_TIERS = ((64 * 1024 * 1024, 8), (16 * 1024 * 1024, 6))
_SEGMENT_COUNT = 4
# 进度上报最小间隔（秒）：避免高速下载时信号过密
_PROGRESS_INTERVAL_S = 0.2
# 读轮询超时：socket 每 1 秒返回一次，取消请求最多等 1 秒即可生效；
# 超时不算失败，由 _read_chunk 在总读超时内继续等待慢速源。
_READ_POLL_TIMEOUT_S = 1


class DownloadCancelled(Exception):
    """用户点击「取消下载」时由后台任务抛出，不算失败日志。"""


# 正在读取的响应集合：取消时从 UI 线程直接 close()，立刻打断阻塞中的
# socket.read()，避免弹窗长时间停在「正在取消…」。
_ACTIVE_RESPONSES = set()
_RESPONSE_LOCK = threading.Lock()


@contextmanager
def _tracked_response(response):
    with _RESPONSE_LOCK:
        _ACTIVE_RESPONSES.add(response)
    try:
        yield response
    finally:
        with _RESPONSE_LOCK:
            _ACTIVE_RESPONSES.discard(response)


def _error_detail(exc: Exception) -> str:
    """把网络异常压成一行可读信息（带 HTTP 状态码 / 底层原因）。"""
    code = getattr(exc, "code", None)
    reason = getattr(exc, "reason", None)
    detail = f"{type(exc).__name__}: {exc}"
    if code is not None:
        return f"HTTP {code} {detail}"
    if reason:
        return f"{reason} | {detail}"
    return detail


def _socket_of(response):
    """取出 urllib / http.client 多层包装下的真实 socket。"""
    fp = getattr(response, "fp", None)          # addinfourl → HTTPResponse
    candidates = (
        getattr(getattr(fp, "raw", None), "_sock", None),
        getattr(fp, "_sock", None),
        getattr(getattr(fp, "fp", None), "_sock", None),
        getattr(getattr(response, "_sock", None), "_sock", None),
    )
    return next((sock for sock in candidates if sock is not None), None)


def _close_active_responses():
    """关闭所有在途响应：用户取消或某分段失败时立刻打断阻塞的 socket 读。

    仅 ``close()`` 在 Windows 上不一定能唤醒另一线程里阻塞的 ``recv()``，
    先对底层 socket 做 ``shutdown(SHUT_RDWR)`` 再关闭。
    """
    with _RESPONSE_LOCK:
        responses = list(_ACTIVE_RESPONSES)
    for response in responses:
        try:
            sock = _socket_of(response)
            if sock is not None:
                try:
                    sock.shutdown(socket.SHUT_RDWR)
                except Exception:  # noqa: BLE001 - 已断开的 socket 忽略
                    pass
            response.close()
        except Exception:  # noqa: BLE001 - 已关闭的响应忽略
            pass


def _relax_read_timeout(response, timeout: int):
    """urlopen 的 timeout 同时管连接与读取；连上后把读超时放宽。"""
    sock = _socket_of(response)
    if sock is not None:
        try:
            sock.settimeout(timeout)
        except Exception:  # noqa: BLE001 - 非标准响应对象忽略
            pass


def _read_chunk(response, size: int, cancel_event=None):
    """读分块：短轮询保证取消最多等 1 秒，超时本身不算下载失败。"""
    deadline = time.monotonic() + _DOWNLOAD_TIMEOUT_S
    while True:
        if cancel_event is not None and cancel_event.is_set():
            raise DownloadCancelled()
        try:
            # read1 只取当前可读字节，避免 read(n) 等待满 n 字节时超时丢半包
            reader = getattr(response, "read1", None)
            return reader(size) if reader is not None else response.read(size)
        except TimeoutError as exc:
            if cancel_event is not None and cancel_event.is_set():
                raise DownloadCancelled() from exc
            if time.monotonic() >= deadline:
                raise
        except OSError as exc:
            if cancel_event is not None and cancel_event.is_set():
                raise DownloadCancelled() from exc
            raise


def _safe_emit(signal_name: str, *args):
    """后台任务晚于信号总线析构时静默跳过（退出阶段已无 UI 可接收）。

    PySide6 在应用退出、全局 QObject 被回收后再从工作线程 emit，会抛出
    ``RuntimeError: Signal source has been deleted``；这类尾帧不应产生 traceback。
    """
    try:
        getattr(signalBus, signal_name).emit(*args)
    except (RuntimeError, AttributeError) as exc:
        logger.debug(f"下载信号已跳过（信号源不可用）: {signal_name} - {exc}")


def _emit_progress(key, message, percent=0, speed=0.0, eta=0):
    """统一发送进度信号，避免各处遗漏速度与剩余时间参数。"""
    _safe_emit(
        "tool_download_progress", key, message, int(percent), float(speed), int(eta)
    )


@dataclass(frozen=True)
class ToolAssetSpec:
    """单个工具的发布信息地址与资产匹配规则。"""

    api_url: str
    asset_pattern: str
    exe_name: str
    mirrors: tuple


SPECS = {
    "um": ToolAssetSpec(
        api_url="https://git.um-react.app/api/v1/repos/um/cli/releases?limit=1",
        # 优先 Windows x64，其次 arm64；zip 内含 um.exe
        asset_pattern=r"um-windows-(amd64|arm64)-v[\d.]+\.zip$",
        exe_name=TOOL_LABELS["um"],
        mirrors=_GITEA_MIRRORS,
    ),
    "ffmpeg": ToolAssetSpec(
        api_url="https://api.github.com/repos/jellyfin/jellyfin-ffmpeg/releases/latest",
        # jellyfin portable win64 zip 内含 ffmpeg.exe / ffprobe.exe 等
        asset_pattern=r"jellyfin-ffmpeg_.*_portable_win(64|arm64)-.*\.zip$",
        exe_name=TOOL_LABELS["ffmpeg"],
        mirrors=_GITHUB_MIRRORS,
    ),
    "qmpc": ToolAssetSpec(
        api_url="https://git.um-react.app/api/v1/repos/um/qmpc-mmkv/releases?limit=1",
        asset_pattern=r"qmpc-mmkv-cli-v[\d.]+-amd64\.zip$",
        exe_name=TOOL_LABELS["qmpc"],
        mirrors=_GITEA_MIRRORS,
    ),
    "um_cli_rs": ToolAssetSpec(
        api_url="https://git.um-react.app/api/v1/repos/um/lib_um_crypto_rust/releases?limit=1",
        asset_pattern=r"um_cli_rs-win32-[\d.]+\.zip$",
        exe_name=TOOL_LABELS["um_cli_rs"],
        mirrors=_GITEA_MIRRORS,
    ),
}


def _http_get(url: str, timeout: int, binary: bool = False, cancel_event=None):
    """带 UA 的 GET；binary=True 返回 bytes，否则按 UTF-8 解码。

    Gitea 偶发 TLS 握手超时，发布信息也按 _DIRECT_RETRIES 重试；
    每次重试前检查取消事件。
    """
    last_error = None
    for round_index in range(_DIRECT_RETRIES):
        if cancel_event is not None and cancel_event.is_set():
            raise DownloadCancelled()
        try:
            request = urllib.request.Request(
                url, headers={"User-Agent": "unclock/1.0", "Accept": "*/*"}
            )
            response = urllib.request.urlopen(request, timeout=timeout)
            with _tracked_response(response), response:
                payload = response.read()
            if cancel_event is not None and cancel_event.is_set():
                raise DownloadCancelled()
            return payload if binary else payload.decode("utf-8", "replace")
        except DownloadCancelled:
            raise
        except Exception as exc:  # noqa: BLE001 - 网络异常类型众多
            last_error = exc
            logger.warning(
                f"发布信息请求失败（第 {round_index + 1}/{_DIRECT_RETRIES} 次）: "
                f"{url} | {_error_detail(exc)}"
            )
    raise last_error


def _parse_release(data) -> tuple:
    """兼容 Gitea（list）与 GitHub（dict）两种发布信息结构。"""
    release = data[0] if isinstance(data, list) and data else data
    if not isinstance(release, dict):
        raise ValueError("无法解析发布信息")
    assets = release.get("assets") or []
    tag = release.get("tag_name") or ""
    return assets, tag


def _find_asset(assets, pattern: str) -> tuple:
    """按 Windows x64 优先匹配资产；返回 (文件名, 下载地址)。"""
    candidates = []
    for asset in assets:
        name = asset.get("name", "")
        url = asset.get("browser_download_url", "")
        if re.match(pattern, name, re.I) and url:
            # amd64 排前，arm64 兜底
            rank = 0 if "arm64" not in name.lower() else 1
            candidates.append((rank, name, url))
    if not candidates:
        raise RuntimeError("发布页没有匹配 Windows x64 的压缩包资产")
    candidates.sort(key=lambda item: item[0])
    return candidates[0][1], candidates[0][2]


@dataclass(frozen=True)
class LineProbe:
    """单条下载线路的探测结果（用于排序与分段决策）。"""

    url: str
    is_mirror: bool
    ok: bool
    supports_range: bool
    total: int
    speed: float
    latency: float
    error: str = ""

    @property
    def label(self) -> str:
        return translate_ui("国内源加速") if self.is_mirror else translate_ui("官方源直连")

    def summary(self) -> str:
        """一行诊断文案：源 / 速率 / 首包延迟 / 是否支持分段。"""
        if not self.ok:
            return f"{self.label} {self.url} 不可用（{self.error}）"
        return (
            f"{self.label} {self.url} "
            f"{self.speed / 1024:.0f} KB/s 首包 {self.latency * 1000:.0f}ms "
            f"Range={'是' if self.supports_range else '否'} 共{self.total}字节"
        )


def _probe_line(url: str, is_mirror: bool, cancel_event=None, deadline=None) -> LineProbe:
    """探测一条线路：只读前 ``_PROBE_BYTES`` 字节，测首包延迟与实测速率。

    镜像前缀对某些站点只返回 403/404 或 HTML 错误页，这类结果标记为不可用，
    后续不会浪费时间在它上面重试。``deadline`` 到点即用已读字节收尾，
    保证一条慢线路不会把整体选路拖长。
    """
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "unclock/1.0",
            "Accept": "*/*",
            "Range": f"bytes=0-{_PROBE_BYTES - 1}",
        },
    )
    started = time.monotonic()
    first_byte_at = None
    try:
        response = urllib.request.urlopen(request, timeout=_PROBE_TIMEOUT_S)
        with _tracked_response(response), response:
            content_type = (response.headers.get("Content-Type") or "").lower()
            if "text/html" in content_type:
                return LineProbe(
                    url, is_mirror, False, False, 0, 0.0, 0.0, "返回 HTML 页面"
                )
            _relax_read_timeout(response, _PROBE_READ_TIMEOUT_S)
            status = getattr(response, "status", None)
            content_range = response.headers.get("Content-Range") or ""
            supports_range = status == 206 and "/" in content_range
            if supports_range:
                total = int(content_range.rsplit("/", 1)[-1] or 0)
            else:
                total = int(response.headers.get("Content-Length") or 0)

            received = 0
            reader = getattr(response, "read1", None) or response.read
            while received < _PROBE_BYTES:
                if cancel_event is not None and cancel_event.is_set():
                    raise DownloadCancelled()
                if deadline is not None and time.monotonic() >= deadline:
                    break
                try:
                    chunk = reader(min(_PROBE_CHUNK, _PROBE_BYTES - received))
                except (TimeoutError, OSError):
                    # 首包慢或中途卡住：用已拿到的字节估算，不拖住其它线路
                    break
                if not chunk:
                    break
                if first_byte_at is None:
                    first_byte_at = time.monotonic()
                received += len(chunk)
        elapsed = max(1e-4, time.monotonic() - started)
        latency = (first_byte_at or started) - started
        return LineProbe(
            url, is_mirror, True, supports_range, total, received / elapsed, latency
        )
    except DownloadCancelled:
        raise
    except Exception as exc:  # noqa: BLE001 - 探测失败仅影响线路选择
        return LineProbe(
            url, is_mirror, False, False, 0, 0.0, 0.0, _error_detail(exc)
        )


def _collect_probe(future, item) -> LineProbe:
    """取回单条探测结果；线程内异常（含取消）统一折算。"""
    url, is_mirror = item
    try:
        return future.result()
    except DownloadCancelled:
        raise
    except Exception as exc:  # noqa: BLE001 - 退化成「该线路不可用」
        return LineProbe(url, is_mirror, False, False, 0, 0.0, 0.0, str(exc))


def _probe_lines(candidates, cancel_event=None) -> list:
    """并发探测所有候选线路，最多等 ``_PROBE_BUDGET_S`` 秒。

    探测只是为了排序：预算到了就用手上结果开始下载，挂住的镜像被丢在后面，
    不会把「开始下载」卡住十几秒。
    """
    if not candidates:
        return []
    deadline = time.monotonic() + _PROBE_BUDGET_S
    probes = []
    futures = {}
    pool = ThreadPoolExecutor(max_workers=min(len(candidates), 6))
    try:
        for url, is_mirror in candidates:
            futures[pool.submit(_probe_line, url, is_mirror, cancel_event, deadline)] = (
                url,
                is_mirror,
            )
        try:
            for future in as_completed(futures, timeout=_PROBE_BUDGET_S):
                probes.append(_collect_probe(future, futures[future]))
        except TimeoutError:
            logger.debug(
                f"线路探测超出 {_PROBE_BUDGET_S:g}s 预算，先用已返回的 "
                f"{len(probes)}/{len(futures)} 条结果"
            )
    finally:
        for future in futures:
            future.cancel()
        # 不让挂住的探测线程拖住调用方（线程自身的 deadline 会很快收尾）
        pool.shutdown(wait=False, cancel_futures=True)
    return probes


def _rank_lines(probes) -> list:
    """排序候选线路：镜像达标优先，其次按实测速率降序。

    「镜像优先」不等于「镜像必用」——镜像速率若不足最佳的 70%，说明它明显更慢，
    此时用最快的直连才符合提速目标。
    """
    usable = [probe for probe in probes if probe.ok]
    if not usable:
        return []
    best = max(probe.speed for probe in usable)
    return sorted(
        usable,
        key=lambda probe: (
            0 if probe.is_mirror and probe.speed >= best * _MIRROR_PREFERENCE else 1,
            -probe.speed,
        ),
    )


def _segment_count(total: int) -> int:
    """按文件大小决定并行段数：越大越多段，避免小文件被握手开销拖慢。"""
    for threshold, count in _SEGMENT_TIERS:
        if total >= threshold:
            return count
    return _SEGMENT_COUNT


def _download_single(url: str, destination: Path, key: str, cancel_event=None):
    """单连接下载压缩包，末尾补一次 100% 让速度可见。"""
    request = urllib.request.Request(
        url, headers={"User-Agent": "unclock/1.0", "Accept": "*/*"}
    )
    response = urllib.request.urlopen(request, timeout=_CONNECT_TIMEOUT_S)
    _relax_read_timeout(response, _READ_POLL_TIMEOUT_S)
    started = time.monotonic()
    last_report = started
    last_received = 0
    speed = 0.0
    with _tracked_response(response), response:
        total = int(response.headers.get("Content-Length") or 0)
        received = 0
        with open(destination, "wb") as file:
            while True:
                if cancel_event is not None and cancel_event.is_set():
                    raise DownloadCancelled()
                chunk = _read_chunk(response, _CHUNK_SIZE, cancel_event)
                if not chunk:
                    break
                file.write(chunk)
                received += len(chunk)
                now = time.monotonic()
                if now - last_report >= _PROGRESS_INTERVAL_S:
                    window = now - last_report
                    instant = (received - last_received) / window
                    speed = instant if instant > 0 else speed
                    percent = min(100, received * 100 // total) if total else 0
                    eta = (
                        int((total - received) / speed)
                        if total and speed > 0
                        else -1
                    )
                    _emit_progress(key, translate_ui("下载中"), percent, speed, eta)
                    last_report = now
                    last_received = received
    elapsed = time.monotonic() - started
    if elapsed > 0:
        speed = received / elapsed
    _emit_progress(key, translate_ui("下载中"), 100, speed, -1)
    if destination.stat().st_size == 0:
        raise RuntimeError("下载结果为空文件")


def _download_segment(
    url, start, end, destination, index, counters, counter_lock, abort, cancel_event, failures
):
    """单个 Range 分段：各自写文件的固定区间，异常记入 failures 并中止其余段。"""
    try:
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": "unclock/1.0",
                "Accept": "*/*",
                "Range": f"bytes={start}-{end}",
            },
        )
        response = urllib.request.urlopen(request, timeout=_CONNECT_TIMEOUT_S)
        _relax_read_timeout(response, _READ_POLL_TIMEOUT_S)
        with _tracked_response(response), response:
            if getattr(response, "status", None) != 206:
                raise RuntimeError(
                    f"分段请求未返回 206（HTTP {getattr(response, 'status', '?')}）"
                )
            with open(destination, "r+b") as file:
                file.seek(start)
                while True:
                    if (cancel_event is not None and cancel_event.is_set()) or abort.is_set():
                        raise DownloadCancelled()
                    chunk = _read_chunk(response, _CHUNK_SIZE, cancel_event)
                    if not chunk:
                        break
                    file.write(chunk)
                    with counter_lock:
                        counters[index] += len(chunk)
    except Exception as exc:  # noqa: BLE001 - 由主循环统一处理
        failures[index] = exc
        if not isinstance(exc, DownloadCancelled):
            abort.set()
            _close_active_responses()


def _download_parallel(
    url: str, destination: Path, total: int, key: str, cancel_event=None, segments: int = 0
):
    """多段并行写入预分配文件；进度按各段累计字节汇总。"""
    segments = max(1, int(segments or _SEGMENT_COUNT))
    step = (total + segments - 1) // segments
    bounds = []
    for index in range(segments):
        start = index * step
        end = min(total - 1, start + step - 1)
        if start > end:
            break
        bounds.append((start, end))
    with open(destination, "wb") as file:
        file.truncate(total)

    counters = [0] * len(bounds)
    failures = [None] * len(bounds)
    abort = threading.Event()
    counter_lock = threading.Lock()
    threads = []
    for index, (start, end) in enumerate(bounds):
        thread = threading.Thread(
            target=_download_segment,
            args=(
                url, start, end, destination, index, counters, counter_lock,
                abort, cancel_event, failures,
            ),
            daemon=True,
        )
        threads.append(thread)
        thread.start()

    started = time.monotonic()
    last_report = started
    last_received = 0
    try:
        while any(thread.is_alive() for thread in threads):
            if cancel_event is not None and cancel_event.is_set():
                raise DownloadCancelled()
            failure = next((item for item in failures if item is not None), None)
            if failure is not None:
                raise failure
            now = time.monotonic()
            if now - last_report >= _PROGRESS_INTERVAL_S:
                with counter_lock:
                    received = sum(counters)
                window = now - last_report
                instant = (received - last_received) / window
                speed = instant if instant > 0 else 0.0
                percent = min(100, received * 100 // total) if total else 0
                eta = int((total - received) / speed) if total and speed > 0 else -1
                _emit_progress(key, translate_ui("下载中"), percent, speed, eta)
                last_report = now
                last_received = received
            time.sleep(0.05)
        for thread in threads:
            thread.join(timeout=1)
        if cancel_event is not None and cancel_event.is_set():
            raise DownloadCancelled()
        failure = next((item for item in failures if item is not None), None)
        if failure is not None:
            raise failure
        with counter_lock:
            received = sum(counters)
        if received != total or destination.stat().st_size != total:
            raise RuntimeError(f"分段下载大小不符: {received}/{total}")
        elapsed = time.monotonic() - started
        _emit_progress(key, translate_ui("下载中"), 100, received / elapsed if elapsed else 0, -1)
    finally:
        if any(thread.is_alive() for thread in threads):
            abort.set()
            _close_active_responses()
            for thread in threads:
                thread.join(timeout=1)


def _candidate_lines(url: str, mirrors: tuple) -> list:
    """候选线路：镜像前缀在前、官方直连兜底；去重后保持顺序。"""
    candidates = []
    seen = set()
    for prefix in mirrors:
        candidate = prefix + url
        if candidate in seen:
            continue
        seen.add(candidate)
        candidates.append((candidate, True))
    if url not in seen:
        candidates.append((url, False))
    return candidates


def _download_archive(
    url: str, destination: Path, key: str, mirrors: tuple, cancel_event=None
) -> str:
    """探测候选线路后挑最快（镜像达标则优先镜像）下载压缩包，返回实际使用的地址。

    镜像前缀对 GitHub 有效、对部分自建 Gitea 只返回 403/404 或 HTML 错误页；
    统一走「先探测再选路」，探测不合格的线路直接剔除，合格线路按速率排序，
    既保证镜像优先，也不会被不可用的镜像拖慢。
    """
    candidates = _candidate_lines(url, mirrors)
    _emit_progress(key, translate_ui("正在探测下载线路…"))
    probes = _probe_lines(candidates, cancel_event)
    if cancel_event is not None and cancel_event.is_set():
        raise DownloadCancelled()
    for probe in probes:
        logger.debug(f"线路探测 {key}: {probe.summary()}")

    ranked = _rank_lines(probes)
    if not ranked:
        # 探测失败不等于不能下载（站点可能限制 Range 或限流探测请求），
        # 仍按官方直连重试一遍兜底。
        logger.warning(
            f"线路探测全部失败 {key}: " + " ; ".join(p.summary() for p in probes)
        )
        ranked = [LineProbe(url, False, True, False, 0, 0.0, 0.0)]
    elif ranked[0].is_mirror:
        logger.debug(f"线路选择 {key}: 镜像优先 → {ranked[0].url}")

    last_error = None
    attempted = []
    for probe in ranked:
        retries = 1 if probe.is_mirror else _DIRECT_RETRIES
        for round_index in range(retries):
            if cancel_event is not None and cancel_event.is_set():
                raise DownloadCancelled()
            attempted.append(f"{probe.label} {probe.url} 第{round_index + 1}轮")
            # 换源/重试时进度条归零，详情写明当前使用的源与文件名
            _emit_progress(key, f"{probe.label}: {Path(url).name}")
            try:
                segments = _segment_count(probe.total)
                if probe.supports_range and probe.total >= _SEGMENT_MIN_BYTES:
                    logger.debug(
                        f"分段并行下载 {key}: {segments} 段 / {probe.total} 字节 / {probe.url}"
                    )
                    try:
                        _download_parallel(
                            probe.url, destination, probe.total, key, cancel_event, segments
                        )
                    except DownloadCancelled:
                        raise
                    except Exception as exc:  # noqa: BLE001 - 服务器限制并发连接等
                        # 分段失败不代表这条线路不可用：改用单连接再试一次，
                        # 避免因为「并发被拒」白白换源。
                        logger.warning(
                            f"分段并行失败，改用单连接（{key} / {segments} 段）: "
                            f"{_error_detail(exc)}"
                        )
                        if cancel_event is not None and cancel_event.is_set():
                            raise DownloadCancelled()
                        destination.unlink(missing_ok=True)
                        _download_single(probe.url, destination, key, cancel_event)
                else:
                    _download_single(probe.url, destination, key, cancel_event)
                logger.info(f"工具已下载 {key}: {probe.summary()}")
                return probe.url
            except DownloadCancelled:
                destination.unlink(missing_ok=True)
                raise
            except Exception as exc:  # noqa: BLE001 - 网络异常类型众多，统一换源/重试
                destination.unlink(missing_ok=True)
                # 取消导致的 socket 关闭异常视作主动取消，不再换源重试
                if cancel_event is not None and cancel_event.is_set():
                    raise DownloadCancelled()
                last_error = exc
                logger.warning(
                    f"工具下载失败（{key} / {probe.label} / 第 {round_index + 1}/{retries} 轮）: "
                    f"{probe.url} | {_error_detail(exc)}"
                )
                if round_index + 1 < retries:
                    _emit_progress(key, translate_ui("下载中断，正在重试…"))
    raise RuntimeError(
        f"全部下载源均失败: {_error_detail(last_error)} | 尝试: {' ; '.join(attempted)}"
    )


def _extract_exe(archive: Path, tools_dir: Path, exe_name: str) -> Path:
    """校验压缩包并只复制目标 exe 到 tools/；返回最终路径。"""
    if not zipfile.is_zipfile(archive):
        raise RuntimeError("下载文件不是有效的 zip 压缩包")
    with zipfile.ZipFile(archive) as bundle:
        names = bundle.namelist()
        target = next(
            (name for name in names
             if Path(name).name.lower() == exe_name.lower() and not name.endswith("/")),
            None,
        )
        if target is None:
            raise RuntimeError(f"压缩包中未找到 {exe_name}")
        tools_dir.mkdir(parents=True, exist_ok=True)
        destination = tools_dir / exe_name
        # 先写临时文件再替换，避免解压失败留下半截 exe
        staging = destination.with_suffix(destination.suffix + ".part")
        with bundle.open(target) as source, open(staging, "wb") as output:
            shutil.copyfileobj(source, output, _CHUNK_SIZE)
        os.replace(staging, destination)
    return destination


class _DownloadTask(QRunnable):
    """后台下载任务：整批结果通过 signalBus 广播，不直接触碰 UI。"""

    def __init__(self, keys, cancel_event=None, done_event=None):
        super().__init__()
        self._keys = list(keys)
        self._cancel_event = cancel_event
        self._done_event = done_event

    def run(self):
        results = {}
        try:
            pending = []
            for key in self._keys:
                if self._cancel_event is not None and self._cancel_event.is_set():
                    results[key] = (False, "", translate_ui("已取消"))
                    continue
                spec = SPECS.get(key)
                if spec is None:
                    results[key] = (False, "", "未知工具")
                    continue
                pending.append((key, spec))

            # 多个缺失工具并发拉取：发布信息与压缩包下载都不再互相等待
            if len(pending) == 1:
                key, spec = pending[0]
                results[key] = self._download_one(key, spec, self._cancel_event)
            elif pending:
                logger.info(f"并发下载 {len(pending)} 个工具: {', '.join(k for k, _ in pending)}")
                with ThreadPoolExecutor(max_workers=min(len(pending), 8)) as pool:
                    futures = {
                        pool.submit(self._download_one, key, spec, self._cancel_event): key
                        for key, spec in pending
                    }
                    for future in as_completed(futures):
                        key = futures[future]
                        try:
                            results[key] = future.result()
                        except Exception as exc:  # noqa: BLE001 - 兜底，保证每 key 回包
                            logger.error(f"工具 {key} 下载线程异常: {_error_detail(exc)}")
                            results[key] = (False, "", str(exc))
        except RuntimeError as exc:
            logger.debug(f"工具下载任务退出: {exc}")
        except Exception as exc:  # noqa: BLE001
            logger.warning(f"工具下载任务异常: {exc}")
        finally:
            # 未成功处理到的工具也要回包，避免 MainWindow 永远等不到结果
            for key in self._keys:
                results.setdefault(key, (False, "", translate_ui("已取消")))
            _safe_emit("tool_download_done", results)
            if self._done_event is not None:
                self._done_event.set()

    @staticmethod
    def _download_one(key: str, spec: ToolAssetSpec, cancel_event=None) -> tuple:
        label = TOOL_LABELS.get(key, key)
        cancelled = translate_ui("已取消")
        asset_name = download_url = tag = used_url = ""
        started = time.monotonic()
        try:
            _emit_progress(key, translate_ui("正在获取发布信息"))
            raw = _http_get(spec.api_url, _API_TIMEOUT_S, cancel_event=cancel_event)
            assets, tag = _parse_release(json.loads(raw))
            asset_name, download_url = _find_asset(assets, spec.asset_pattern)

            _emit_progress(
                key, f"{translate_ui('正在下载')}: {asset_name} ({tag})"
            )
            cache_root = Path(cfg.temp_dir.value or tempfile.gettempdir())
            cache_root.mkdir(parents=True, exist_ok=True)
            work_dir = Path(tempfile.mkdtemp(prefix="umrs-download-", dir=cache_root))
            try:
                archive = work_dir / asset_name
                used_url = _download_archive(
                    download_url, archive, key, spec.mirrors, cancel_event
                )
                if cancel_event is not None and cancel_event.is_set():
                    raise DownloadCancelled()
                _emit_progress(key, translate_ui("正在解压并安装"), 99)
                tools_dir = PROJECT_ROOT / "tools"
                target = _extract_exe(archive, tools_dir, spec.exe_name)
                # exe 已落盘就立刻回 100% + 成功文案：同一批里可能有慢工具还在
                # 下载，不能让已完成的项一直停在 99% 等整批结束才 show_results。
                success_text = translate_ui("工具下载完成: %1").replace("%1", label)
                _emit_progress(key, success_text, 100, 0, -1)
            finally:
                shutil.rmtree(work_dir, ignore_errors=True)

            source = (
                translate_ui("国内源加速")
                if used_url != download_url
                else translate_ui("官方源直连")
            )
            _safe_emit("log_emitted", f"{success_text}（{tag} / {source}）", "success")
            return True, str(target), tag
        except DownloadCancelled:
            return False, "", cancelled
        except Exception as exc:  # noqa: BLE001 - 任何失败都要回包给 view
            detail = _error_detail(exc)
            logger.error(
                f"工具下载失败 {label}: {detail} | 发布页={spec.api_url} | "
                f"资产={asset_name or '未解析'} | 下载地址={download_url or '未解析'} | "
                f"实际源={used_url or '未使用'} | 耗时={time.monotonic() - started:.1f}s"
            )
            message = translate_ui("工具下载失败: %1").replace("%1", label)
            _safe_emit("log_emitted", f"{message}（{detail}）", "error")
            return False, "", detail


class ToolDownloader(QObject):
    """工具下载服务入口（MainWindow 持有实例保证生命周期）。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._cancel_event = threading.Event()
        self._done_event = threading.Event()
        self._done_event.set()
        self._task = None  # 持有 QRunnable：避免工作线程运行中被 Python GC 回收

    def download_async(self, keys):
        """后台下载指定 key 列表（um / ffmpeg / qmpc / um_cli_rs）。"""
        pending = [key for key in keys if key in SPECS]
        if not pending:
            return
        self._cancel_event.clear()
        self._done_event.clear()
        _safe_emit("log_emitted", translate_ui("开始自动下载缺失工具。"), "info")
        self._task = _DownloadTask(pending, self._cancel_event, self._done_event)
        QThreadPool.globalInstance().start(self._task)

    def cancel_async(self):
        """请求取消当前批次，并立即关闭在途响应打断阻塞的 socket 读。"""
        self._cancel_event.set()
        _close_active_responses()

    def shutdown(self, timeout: float = 3.0):
        """退出前取消并等待在途任务收尾，信号总线拆除后不再有后台 emit。"""
        self.cancel_async()
        self._done_event.wait(timeout)
        self._task = None
