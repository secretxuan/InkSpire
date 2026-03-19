"""
Language detection utilities for detecting user language preferences
"""
import re
from typing import Optional


class LanguageDetector:
    """Detect the primary language used in text"""

    # Common Chinese characters (simplified and traditional)
    CHINESE_CHARACTER_RANGES = [
        (0x4E00, 0x9FFF),   # CJK Unified Ideographs
        (0x3400, 0x4DBF),   # CJK Unified Ideographs Extension A
        (0x20000, 0x2A6DF), # CJK Unified Ideographs Extension B
        (0x2A700, 0x2B73F), # CJK Unified Ideographs Extension C
        (0x2B740, 0x2B81F), # CJK Unified Ideographs Extension D
        (0x2B820, 0x2CEAF), # CJK Unified Ideographs Extension E
        (0xF900, 0xFAFF),   # CJK Compatibility Ideographs
        (0x2F800, 0x2FA1F), # CJK Compatibility Ideographs Supplement
    ]

    # Common Chinese punctuation
    CHINESE_PUNCTUATION = '，。！？；：""''【】《》·…—'

    @classmethod
    def contains_chinese(cls, text: str) -> bool:
        """Check if text contains Chinese characters"""
        if not text:
            return False

        for char in text:
            code_point = ord(char)
            for start, end in cls.CHINESE_CHARACTER_RANGES:
                if start <= code_point <= end:
                    return True
        return False

    @classmethod
    def count_chinese_characters(cls, text: str) -> int:
        """Count the number of Chinese characters in text"""
        count = 0
        for char in text:
            code_point = ord(char)
            for start, end in cls.CHINESE_CHARACTER_RANGES:
                if start <= code_point <= end:
                    count += 1
                    break
        return count

    @classmethod
    def count_chinese_punctuation(cls, text: str) -> int:
        """Count Chinese punctuation marks"""
        return sum(1 for char in text if char in cls.CHINESE_PUNCTUATION)

    @classmethod
    def detect_language(cls, text: str, threshold: float = 0.3) -> str:
        """
        Detect the primary language of text

        Args:
            text: The text to analyze
            threshold: Minimum ratio of Chinese characters to classify as Chinese (default 0.3)

        Returns:
            'zh' for Chinese, 'en' for English
        """
        if not text or not text.strip():
            return 'en'  # Default to English

        # Remove whitespace and punctuation for counting
        clean_text = re.sub(r'\s+', '', text)
        total_chars = len(clean_text)

        if total_chars == 0:
            return 'en'

        # Count Chinese characters
        chinese_chars = cls.count_chinese_characters(clean_text)
        chinese_punct = cls.count_chinese_punctuation(clean_text)
        total_chinese = chinese_chars + chinese_punct

        # Calculate ratio
        chinese_ratio = total_chinese / total_chars

        # If more than threshold% Chinese, classify as Chinese
        if chinese_ratio >= threshold:
            return 'zh'
        else:
            return 'en'

    @classmethod
    def detect_from_messages(cls, messages: list[dict], threshold: float = 0.3) -> str:
        """
        Detect language from a list of chat messages

        Args:
            messages: List of message dicts with 'content' field
            threshold: Minimum ratio to classify as Chinese

        Returns:
            'zh' for Chinese, 'en' for English
        """
        if not messages:
            return 'en'

        # Combine all user messages
        combined_text = ' '.join(
            msg.get('content', '') for msg in messages
            if msg.get('role') == 'user'
        )

        return cls.detect_language(combined_text, threshold)

    @classmethod
    def detect_from_string(cls, text: str, threshold: float = 0.3) -> str:
        """
        Detect language from a single string

        Args:
            text: The text to analyze
            threshold: Minimum ratio to classify as Chinese

        Returns:
            'zh' for Chinese, 'en' for English
        """
        return cls.detect_language(text, threshold)
