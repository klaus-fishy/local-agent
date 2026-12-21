"""保存并运行模型生成的 Python 代码。"""
import datetime
import os
import subprocess
import sys
import uuid
from pathlib import Path

from langchain_core.tools import tool

from config import MAX_OUTPUT_CHARS, RUN_TIMEOUT_SECONDS, WORKSPACE

SCRIPTS_DIR = (WORKSPACE / "scripts").resolve()
SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)


def _clean_env() -> dict:
    """从子进程环境中去掉常见 API Key，避免被模型生成的代码读到。"""
    env = os.environ.copy()
    for key in list(env):
        upper = key.upper()
        if any(token in upper for token in ("API_KEY", "SECRET", "TOKEN")):
            env.pop(key, None)
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def _script_path(filename: str) -> Path:
    """只允许在 workspace/scripts 下生成文件名，防止路径穿越。"""
    if filename:
        name = Path(filename).name.strip()
        if not name:
            raise ValueError("文件名不能为空")
        if not name.lower().endswith(".py"):
            name += ".py"
    else:
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        name = f"run_{stamp}_{uuid.uuid4().hex[:6]}.py"
    return SCRIPTS_DIR / name


@tool
def run_python(code: str, filename: str = "") -> str:
    """先把 Python 代码保存为 workspace/scripts 下的 .py 文件，再运行它。

    code: 要执行的 Python 代码，代码中请用 print 输出结果。
    filename: 可选，脚本文件名；不传会自动生成 run_时间戳_随机.py。
    返回脚本路径、exit_code 和输出。
    """
    try:
        script = _script_path(filename)
        script.write_text(code, encoding="utf-8")
    except (OSError, ValueError) as exc:
        return f"保存脚本失败：{exc}"

    try:
        proc = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(WORKSPACE),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=RUN_TIMEOUT_SECONDS,
            env=_clean_env(),
        )
    except subprocess.TimeoutExpired:
        return f"脚本已保存：{script}\n执行超时（{RUN_TIMEOUT_SECONDS} 秒）"
    except OSError as exc:
        return f"脚本已保存：{script}\n启动 Python 失败：{exc}"

    output = (proc.stdout or "") + (proc.stderr or "")
    return (
        f"script={script}\n"
        f"exit_code={proc.returncode}\n"
        f"{output[:MAX_OUTPUT_CHARS]}"
    )
