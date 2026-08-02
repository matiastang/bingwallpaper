#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动生成 requirements.txt（跨平台版，替代 auto-requirements.sh）。
策略：
  1. 优先用项目下的虚拟环境 ./venv 或 ./.venv
  2. 其次用当前已激活的虚拟环境（VIRTUAL_ENV）
  3. 否则跳过，避免污染全局（沿用原脚本的安全行为）
"""
import os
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
SCRIPTS_DIR = "Scripts" if os.name == "nt" else "bin"
PYTHON_EXE = "python.exe" if os.name == "nt" else "python"


def find_venv_python() -> str | None:
    # 1) 项目目录下的虚拟环境（兼容 venv / .venv，以及 Windows 的 Scripts）
    for venv_name in ("venv", ".venv"):
        candidate = PROJECT_ROOT / venv_name / SCRIPTS_DIR / PYTHON_EXE
        if candidate.exists():
            return str(candidate)
    # 2) 当前已激活的虚拟环境
    if os.environ.get("VIRTUAL_ENV"):
        return sys.executable
    return None


def main() -> int:
    python = find_venv_python()
    if not python:
        print("警告: 未检测到虚拟环境，跳过 requirements.txt 更新")
        print("请激活虚拟环境或创建 ./venv 后再运行")
        return 0  # 非失败退出，避免阻断 commit（与原脚本一致）

    try:
        result = subprocess.run(
            [python, "-m", "pip", "freeze"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            check=True,
        )
        output = result.stdout.decode("utf-8", errors="replace")
        REQUIREMENTS.write_text(output, encoding="utf-8")
        print(f"已更新 requirements.txt（via {python}）")
    except subprocess.CalledProcessError as e:
        print(f"生成 requirements.txt 失败: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
