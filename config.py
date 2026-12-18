"""项目配置：路径、模型、超时等集中在这里。"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE = (BASE_DIR / "workspace").resolve()
WORKSPACE.mkdir(parents=True, exist_ok=True)

# 模型名可通过环境变量覆盖
MODEL_NAME = os.environ.get("AGENT_MODEL", "deepseek:deepseek-flash")

# 文件搜索默认从哪里开始
SEARCH_ROOT = os.environ.get("AGENT_SEARCH_ROOT", "C:/")

# 搜索结果最多返回多少条
MAX_RESULTS = 20

# 工具输出最多返回给模型多少字符（防止塞爆上下文）
MAX_OUTPUT_CHARS = 4000

# 运行时超时
RUN_TIMEOUT_SECONDS = 30
MATLAB_TIMEOUT_SECONDS = 120

# MATLAB 可执行文件路径；未设置时从 PATH 查找 matlab
MATLAB_PATH = os.environ.get("MATLAB_PATH", "matlab")

# 搜索时跳过的目录名
SEARCH_SKIP_DIRS = {
    "$Recycle.Bin",
    "System Volume Information",
    "node_modules",
    ".git",
}
