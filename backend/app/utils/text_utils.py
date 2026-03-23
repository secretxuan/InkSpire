"""Text utility helpers shared across generation and editing flows."""

import re


def calculate_mixed_word_count(content: str) -> int:
    """
    Calculate word count for mixed Chinese and English content.

    The metric is defined as:
    - Chinese Han characters count as 1 each
    - English alphabetic tokens count as 1 each
    """
    if not content:
        return 0

    chinese_chars = len(re.findall(r"[\u4e00-\u9fff]", content))
    english_words = len(re.findall(r"[a-zA-Z]+", content))
    return chinese_chars + english_words
