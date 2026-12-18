"""创建并组装 Agent：模型 + 工具 + system prompt。"""
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

from config import MODEL_NAME
from prompts import SYSTEM_PROMPT
from tools import list_files, read_file, run_matlab, run_python, search_files


def build_agent():
    """构建一个可直接调用的本地电脑助手 Agent。

    调用前需保证环境变量 DEEPSEEK_API_KEY 已设置。
    """
    model = init_chat_model(MODEL_NAME)
    return create_agent(
        model=model,
        tools=[list_files, search_files, read_file, run_python, run_matlab],
        system_prompt=SYSTEM_PROMPT,
    )
