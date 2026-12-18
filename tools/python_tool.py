"""运行模型生成的 Python 代码。"""
import os
import shutil
import subprocess
import sys
import tempfile

from langchain_core.tools import tool

from config import MAX_OUTPUT_CHARS, RUN_TIMEOUT_SECONDS, WORKSPACE


def _clean_env() -> dict:
    """从子进程环境中去掉常见 API Key，避免被模型生成的代码读到。"""
    env = os.environ.copy()
    for key in list(env):
        upper = key.upper()
        if any(token in upper for token in ("API_KEY", "SECRET", "TOKEN")):
            env.pop(key, None)
    env["PYTHONIOENCODING"] = "utf-8"
    return env


@tool
def run_python(code: str) -> str:
    """在临时目录中运行一段 Python 代码，返回 exit_code 和输出。

    用于计算、数据处理等任务。代码中要用 print 输出结果。
    """
    tmp = tempfile.mkdtemp(dir=str(WORKSPACE))
    try:
        try:
            proc = subprocess.run(
                [sys.executable, "-c", code],
                cwd=tmp,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=RUN_TIMEOUT_SECONDS,
                env=_clean_env(),
            )
        except subprocess.TimeoutExpired:
            return f"执行超时（{RUN_TIMEOUT_SECONDS} 秒）"
        except OSError as exc:
            return f"启动 Python 失败：{exc}"

        output = (proc.stdout or "") + (proc.stderr or "")
        return f"exit_code={proc.returncode}\n{output[:MAX_OUTPUT_CHARS]}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
