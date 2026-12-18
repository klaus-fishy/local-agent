"""工具函数的简单自测：不调用模型，不消耗 token。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.files import list_files, read_file, search_files


def test_list_files():
    result = list_files.invoke({"path": "."})
    assert isinstance(result, str)
    print(result)


def test_search_files():
    # 搜索一个很可能存在的扩展名，验证返回字符串
    result = search_files.invoke({"keyword": ".py", "root": ".", "max_results": 5})
    print(result)
    assert isinstance(result, str)


def test_read_file_missing():
    result = read_file.invoke({"path": "does-not-exist-xyz.txt"})
    assert "不是文件" in result
    print(result)


if __name__ == "__main__":
    test_list_files()
    test_search_files()
    test_read_file_missing()
    print("所有工具测试通过")
