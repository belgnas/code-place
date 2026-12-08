"""评测数据生成器共享的简单数据结构。"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    input_text: str
    output_text: str
    label: str
    tags: tuple[str, ...] = ()
