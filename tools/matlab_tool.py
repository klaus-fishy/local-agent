"""运行模型生成的 MATLAB 代码（需要本机安装 MATLAB）。"""
import os
import subprocess

from langchain_core.tools import tool

from config import (
    MATLAB_PATH,
    MATLAB_TIMEOUT_SECONDS,
    MAX_OUTPUT_CHARS,
    WORKSPACE,
)


def _clean_env() -> dict:
    env = os.environ.copy()
    for key in list(env):
        upper = key.upper()
        if any(token in upper for token in ("API_KEY", "SECRET", "TOKEN")):
            env.pop(key, None)
    return env


@tool
def run_matlab(code: str) -> str:
    """在 MATLAB 无界面批处理模式下执行代码，返回 exit_code 和输出。

    画图请用 exportgraphics/saveas 保存文件，不要依赖弹窗。
    """
    if not MATLAB_PATH.exists():
        return f"找不到 MATLAB 可执行文件：{MATLAB_PATH}"

    try:
        proc = subprocess.run(
            [str(MATLAB_PATH), "-batch", code],
            cwd=str(WORKSPACE),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=MATLAB_TIMEOUT_SECONDS,
            env=_clean_env(),
        )
    except subprocess.TimeoutExpired:
        return f"MATLAB 执行超时（{MATLAB_TIMEOUT_SECONDS} 秒）"
    except OSError as exc:
        return f"启动 MATLAB 失败：{exc}"

    output = (proc.stdout or "") + (proc.stderr or "")
    return f"exit_code={proc.returncode}\n{output[:MAX_OUTPUT_CHARS]}"
