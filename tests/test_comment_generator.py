import os
import random
import re
import sys

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests

from src.core.signer import Signer
from src.utils.logger import Logger


class _DummyConfig:
    """轻量配置对象，仅用于本地生成评论的自检脚本。"""

    def __init__(self, enable_auto_comment=True, comment_min_length=4, templates=None):
        self._data = {
            "enable_auto_comment": enable_auto_comment,
            "comment_min_length": comment_min_length,
        }
        if templates is not None:
            self._data["comment_templates"] = templates

    def get(self, key, default=None):
        return self._data.get(key, default)

    def get_wait_time(self):
        return 0.0


def validate_comment(text: str, min_len: int) -> bool:
    if not isinstance(text, str):
        return False
    if len(text) < min_len:
        return False
    # 过滤不可见控制字符（如换行等）
    if any(ch in text for ch in ("\n", "\r", "\t")):
        return False
    return True


def main():
    print("=== 自检：随机评论生成与校验 ===")

    # 支持通过环境变量覆盖最小长度
    min_len = 4
    if os.getenv("COMMENT_MIN_LENGTH"):
        try:
            min_len = int(os.getenv("COMMENT_MIN_LENGTH"))
        except ValueError:
            pass

    enable = True
    if os.getenv("ENABLE_AUTO_COMMENT"):
        enable = os.getenv("ENABLE_AUTO_COMMENT").lower() in ("1", "true", "yes")

    cfg = _DummyConfig(enable_auto_comment=enable, comment_min_length=min_len)
    logger = Logger()
    signer = Signer(requests.Session(), task_id="", logger=logger, config=cfg)  # 仅用于生成评论

    # 构造一个最小 work 对象
    work = {"name": "测试歌曲", "authorName": "测试作者"}

    samples = []
    for i in range(20):
        c = signer._generate_comment(work)
        ok = validate_comment(c, min_len)
        samples.append((c, ok))

    all_ok = all(ok for _, ok in samples)
    for idx, (c, ok) in enumerate(samples, 1):
        print(f"[{idx:02d}] len={len(c):>2}  校验={'通过' if ok else '失败'}  |  {c}")

    print("\n最小长度:", min_len)
    print("启用自动评论:", "是" if enable else "否")

    if all_ok:
        print("\n自检通过：所有示例均满足最小长度与字符校验。")
        return True
    else:
        print("\n自检失败：存在不满足约束的示例，请检查模板或最小长度设置。")
        return False


if __name__ == "__main__":
    ok = main()
    sys.exit(0 if ok else 1)
