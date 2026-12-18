"""命令行入口：启动本地 Agent 并循环对话。"""
from dotenv import load_dotenv

# 必须在创建模型之前加载环境变量
load_dotenv()

from agent import build_agent


def main():
    agent = build_agent()
    history = []

    print("本地 Agent 已启动（输入 exit / quit / 退出 结束）")
    while True:
        try:
            question = input("\n你> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n已退出。")
            break

        if question.lower() in {"exit", "quit", "退出"}:
            print("已退出。")
            break
        if not question:
            continue

        # 每次把完整历史传给 Agent，从而保留上下文
        history.append({"role": "user", "content": question})
        result = agent.invoke({"messages": history})
        history = result["messages"]

        final = result["messages"][-1].content
        print(f"\nAgent> {final}")


if __name__ == "__main__":
    main()
