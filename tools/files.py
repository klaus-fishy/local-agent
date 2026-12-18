"""只读文件工具：列出目录、按文件名搜索、读取文件。"""
import os
from pathlib import Path

from langchain_core.tools import tool

from config import (
    MAX_OUTPUT_CHARS,
    MAX_RESULTS,
    SEARCH_ROOT,
    SEARCH_SKIP_DIRS,
    WORKSPACE,
)


def _resolve(path: str) -> Path:
    """相对路径按工作区解析；绝对路径保持不变。"""
    p = Path(path).expanduser()
    if not p.is_absolute():
        p = WORKSPACE / p
    return p.resolve()


@tool
def list_files(path: str = ".") -> str:
    """列出指定目录下直接包含的文件和文件夹（不递归）。

    path: 目录路径；相对路径相对于工作区，可传绝对路径如 C:/ 或 C:/Users。
    """
    try:
        target = _resolve(path)
        if not target.is_dir():
            return f"不是目录：{target}"

        entries = sorted(
            target.iterdir(),
            key=lambda p: (not p.is_dir(), p.name.lower()),
        )
        lines = [
            f"{'[DIR] ' if p.is_dir() else '[FILE]'} {p.name}"
            for p in entries[:200]
        ]
        return "\n".join(lines) or "目录为空"
    except PermissionError:
        return f"无权限访问：{path}"
    except OSError as exc:
        return f"读取失败：{exc}"


@tool
def search_files(
    keyword: str,
    root: str = SEARCH_ROOT,
    max_results: int = MAX_RESULTS,
) -> str:
    """递归搜索文件名中包含 keyword 的文件，返回完整路径。

    keyword: 文件名的一部分，例如 "简历"、"report"、".pdf"。
    root: 搜索起始目录，默认整个 C 盘。
    max_results: 最多返回多少条结果。
    """
    keyword = keyword.casefold()
    results = []
    root_path = _resolve(root)

    for dirpath, dirnames, filenames in os.walk(
        root_path, onerror=lambda e: None
    ):
        # 就地修改 dirnames，os.walk 才不会进入这些目录
        dirnames[:] = [
            d for d in dirnames if d not in SEARCH_SKIP_DIRS
        ]

        for name in filenames:
            if keyword in name.casefold():
                results.append(str(Path(dirpath) / name))
                if len(results) >= max_results:
                    return "\n".join(results)

    return "\n".join(results) if results else f"未找到包含 {keyword!r} 的文件"


@tool
def read_file(path: str, max_chars: int = MAX_OUTPUT_CHARS) -> str:
    """读取指定文本文件的内容，默认最多读取 4000 个字符。

    path: 文件路径，相对路径相对于工作区，可传绝对路径。
    """
    try:
        target = _resolve(path)
        if not target.is_file():
            return f"不是文件：{target}"

        with target.open("r", encoding="utf-8", errors="replace") as f:
            text = f.read(max_chars)

        return text if text else "文件为空"
    except PermissionError:
        return f"无权限访问：{path}"
    except OSError as exc:
        return f"读取失败：{exc}"
