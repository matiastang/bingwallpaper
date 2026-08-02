#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动生成 requirements.txt（跨平台，基于 uv）。
从 uv.lock 导出运行依赖（排除 dev 工具），作为 Docker/生产路径的依赖清单。
策略：
  1. 需要 uv 可用且存在 uv.lock
  2. 否则跳过，避免阻断 commit
"""

import shutil
import subprocess
import sys
from pathlib import Path

# Windows 控制台默认编码可能是 GBK，统一为 UTF-8，避免中文日志乱码
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REQUIREMENTS = PROJECT_ROOT / "requirements.txt"
UV_LOCK = PROJECT_ROOT / "uv.lock"


def main() -> int:
    # 需要 uv 可用 + uv.lock 存在，二者缺一则安全跳过（不阻断 commit）
    if not shutil.which("uv"):
        print("警告: 未检测到 uv，跳过 requirements.txt 更新")
        print("请安装 uv (https://docs.astral.sh/uv/) 后再运行")
        return 0
    if not UV_LOCK.exists():
        print("警告: 未检测到 uv.lock，跳过 requirements.txt 更新")
        print("请先运行 `uv sync` 生成 uv.lock")
        return 0

    # 从 uv.lock 导出运行依赖
    #   --frozen   : 用现有 lock 导出，不自动改动 lock（pre-commit 场景不污染 commit）
    #   --no-dev   : 排除 dev 工具（requirements.txt 仅含运行依赖）
    #   --no-hashes: 保持干净的 requirements 格式（贴近历史风格）
    try:
        result = subprocess.run(
            [
                "uv",
                "export",
                "--frozen",
                "--no-dev",
                "--no-hashes",
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            check=True,
        )
        # 直接写 stdout（保持 LF），不传 --output-file：
        # 否则 uv 会把绝对输出路径写进文件头部注释，导致 Windows/CI 之间产生 diff 而阻断提交
        REQUIREMENTS.write_text(
            result.stdout.decode("utf-8"),
            encoding="utf-8",
            newline="",
        )
        print("已更新 requirements.txt（via uv export）")
    except subprocess.CalledProcessError as e:
        print(f"生成 requirements.txt 失败: {e}", file=sys.stderr)
        if e.stderr:
            print(e.stderr.decode("utf-8", errors="replace"), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
