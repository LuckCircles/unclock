"""Nuitka 打包脚本：.venv/Scripts/python.exe build.py
产物：releases/main.dist/音乐解锁工具.exe

图标 app/resource/img/icon.ico 与资源 app/resource/resource_rc.py 均已入库，
直接复用，不再在构建时重新生成。
"""

import os
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]

# tools/*.exe 必须内嵌，否则产物缺少 um / ffmpeg / qmpc-mmkv-cli / um_cli_rs
DATA_FILES = [
    f"--include-data-file=tools/{p.name}=tools/{p.name}"
    for p in sorted((ROOT / "tools").glob("*.exe"))
]

# 体积排除项（实测）。QtXml / pywin32 / qjpeg / OpenSSL(HTTPS 下载依赖) 为硬依赖，不可排除；
# qwindows 平台插件与 png/ico/svg/jpeg 图片插件必须保留。
EXCLUDES = [
    "--noinclude-dlls=Qt6Pdf*",
    "--noinclude-dlls=*Qt6Network*",
    "--noinclude-dlls=**/tls/*",
    "--nofollow-import-to=PySide6.QtNetwork",
    "--noinclude-dlls=**/qdirect2d.dll",
    "--noinclude-dlls=**/qminimal.dll",
    "--noinclude-dlls=**/qoffscreen.dll",
    "--noinclude-dlls=**/imageformats/qwebp.dll",
    "--noinclude-dlls=**/imageformats/qtiff.dll",
    "--noinclude-dlls=**/imageformats/qicns.dll",
    "--noinclude-dlls=**/imageformats/qtga.dll",
    "--noinclude-dlls=**/imageformats/qgif.dll",
    "--noinclude-dlls=**/imageformats/qpdf.dll",
]


def build_command() -> list[str]:
    if sys.platform == "win32":
        return [
            sys.executable,
            "-m",
            "nuitka",
            "--standalone",
            "--remove-output",
            "--output-dir=releases",
            "--output-filename=音乐解锁工具.exe",
            "--windows-console-mode=disable",
            "--enable-plugins=pyside6",
            "--include-package-data=qfluentwidgets",
            "--follow-imports",
            "--assume-yes-for-downloads",
            "--msvc=latest",
            f"--jobs={os.cpu_count() or 8}",
            "--windows-icon-from-ico=app/resource/img/icon.ico",
            "--windows-company-name=unclock",
            "--windows-product-name=音乐解锁工具",
            "--file-description=Unlock Music GUI",
            f"--file-version={VERSION}",
            f"--product-version={VERSION}",
            "--include-windows-runtime-dlls=yes",
            *EXCLUDES,
            *DATA_FILES,
            "main.py",
        ]
    if sys.platform == "darwin":
        # 本项目 tools/ 内嵌的是 Windows exe，macOS 分支仅作兜底，无图标
        return [
            sys.executable,
            "-m",
            "nuitka",
            "--standalone",
            "--enable-plugins=pyside6",
            "--include-package-data=qfluentwidgets",
            "--assume-yes-for-downloads",
            "--macos-create-app-bundle",
            "--macos-disable-console",
            f"--macos-app-version={VERSION}",
            "--macos-app-name=音乐解锁工具",
            "--output-dir=releases",
            "main.py",
        ]
    return ["pyinstaller", "-w", "main.py"]


if __name__ == "__main__":
    command = build_command()
    print(f"版本 {VERSION}，执行命令：\n{' '.join(command)}\n")
    subprocess.run(command, check=True, cwd=str(ROOT))
