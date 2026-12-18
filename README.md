# local_agent

一个最小可复用的本地电脑助手（LangChain 1.x）：
- 按文件名递归搜索文件
- 查看目录
- 读取文本文件
- 运行模型生成的 Python / MATLAB 代码

> 仅包含只读文件工具；没有写文件、删除文件或控制鼠标键盘的工具。

## 目录结构

```text
local_agent/
├── config.py          # 路径、模型名、超时等配置
├── prompts.py         # system prompt
├── agent.py           # 创建模型 + 注册工具 + create_agent
├── main.py            # 命令行入口
├── requirements.txt
├── .env.example       # 环境变量示例（不要在里面放假 key）
├── tools/
│   ├── __init__.py
│   ├── files.py       # list_files / search_files / read_file
│   ├── python_tool.py # run_python
│   └── matlab_tool.py # run_matlab
├── tests/
│   └── test_tools.py  # 不调用模型的工具自测
└── workspace/         # run_python 的临时工作目录
```

## 安装与配置

使用已经安装了 LangChain 的 Anaconda Python：

```powershell
cd "C:\Users\29770\Documents\deepseek-harness\default-workspace\local_agent"
C:\Users\29770\anaconda3\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

然后编辑 `.env`，填入：

```text
DEEPSEEK_API_KEY=sk-...
```

**不要把 `.env` 提交到 git 或发给别人。**

## 运行

```powershell
cd "C:\Users\29770\Documents\deepseek-harness\default-workspace\local_agent"
C:\Users\29770\anaconda3\python.exe main.py
```

示例问题：

```text
帮我找 C 盘里名字包含“简历”的文件
列出 local_agent 目录下有哪些文件
用 Python 计算 1 到 100 的素数之和
```

## 在 Jupyter / PyCharm 中使用

工作目录设为 `local_agent`，把解释器设为 `C:\Users\29770\anaconda3\python.exe`，然后：

```python
from agent import build_agent

agent = build_agent()
result = agent.invoke({
    "messages": [{"role": "user", "content": "帮我找 C 盘里名字包含‘简历’的文件"}]
})
print(result["messages"][-1].content)
```

## 工具自测（不调用模型、不消耗 token）

```powershell
cd "C:\Users\29770\Documents\deepseek-harness\default-workspace\local_agent"
C:\Users\29770\anaconda3\python.exe tests\test_tools.py
```

## 配置项

见 `config.py`：
- `MODEL_NAME`：默认 `deepseek:deepseek-flash`，可用环境变量 `AGENT_MODEL` 覆盖
- `SEARCH_ROOT`：默认 `C:/`，可用 `AGENT_SEARCH_ROOT` 覆盖
- `MAX_RESULTS`：搜索最多返回 20 条
- `MAX_OUTPUT_CHARS`：工具输出最多返回 4000 字符
- `RUN_TIMEOUT_SECONDS`：Python 执行超时 30 秒
- `MATLAB_TIMEOUT_SECONDS`：MATLAB 执行超时 120 秒
- `MATLAB_PATH`：默认 `E:\bin\matlab.exe`，可用环境变量 `MATLAB_PATH` 覆盖

## 安全说明

- 文件工具是**只读**的，默认搜索整个 C 盘，可能返回敏感路径；不要把输出随意发给不可信的人。
- `run_python` 和 `run_matlab` 会**执行模型生成的代码**，继承了当前用户的权限。虽然 `run_python` 会移除常见的 `API_KEY`、`TOKEN`、`SECRET` 环境变量，但**这不是完整沙箱**。
- 真正上线前请把代码执行放进 Docker/虚拟机/低权限账户，并给写文件、删除、联网、运行程序加人工审批。
