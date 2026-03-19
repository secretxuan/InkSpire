"""
Mock LLM for testing purposes
"""

from typing import AsyncGenerator
from app.services.llm.base import BaseLLM, GenerationConfig, LLMResponse


class MockLLM(BaseLLM):
    """
    Mock LLM implementation for testing

    This returns pre-defined responses without calling any actual API.
    """

    DEFAULT_MODEL = "mock-model"

    def __init__(self, api_key: str = None):
        # Mock doesn't need an API key
        pass

    async def generate(
        self,
        prompt: str,
        config: GenerationConfig,
        system_prompt: str = None
    ) -> LLMResponse:
        """Generate a mock response"""

        # Return different responses based on the prompt content
        if "outline" in prompt.lower() or "outline" in (system_prompt or "").lower():
            content = self._generate_mock_outline()
        elif "chapter" in prompt.lower():
            content = self._generate_mock_chapter()
        else:
            content = "This is a mock response for testing purposes."

        return LLMResponse(
            content=content,
            model=config.model or self.DEFAULT_MODEL,
            tokens_used=100,
        )

    async def stream_generate(
        self,
        prompt: str,
        config: GenerationConfig,
        system_prompt: str = None
    ) -> AsyncGenerator[str, None]:
        """Generate a mock streaming response"""

        if "outline" in prompt.lower() or "outline" in (system_prompt or "").lower():
            content = self._generate_mock_outline()
        elif "chapter" in prompt.lower():
            content = self._generate_mock_chapter()
        else:
            content = "This is a mock response for testing purposes."

        # Stream the content word by word
        words = content.split()
        for i, word in enumerate(words):
            if i > 0:
                yield " "
            yield word

    def _generate_mock_outline(self) -> str:
        """Generate a mock novel outline"""
        return """# Novel Outline: The Last Guardian

## Overview
A fantasy epic about a young guardian who must protect the last remaining dragon from those who seek to destroy it.

## Chapter Outline

### Chapter 1: The Awakening
- Introduction to protagonist, Elena
- Discovery of the ancient prophecy
- First encounter with the last dragon, Pyroth
- Setting: The mountain village of Stonebrook

### Chapter 2: The Hidden Threat
- Elena learns about the Dragon Hunters
- Meeting with the village elder
- Discovery of her own powers
- Decision to leave on the quest

### Chapter 3: Into the Wilderness
- Journey begins through the Dark Forest
- First confrontation with minor antagonists
- Building bond with Pyroth
- Learning about dragon lore

### Chapter 4: The City of Shadows
- Arrival at the capital city
- Infiltrating the Dragon Hunters' guild
- Close call and narrow escape
- Gaining crucial information

### Chapter 5: The Betrayal
- Trusted ally revealed as traitor
- Pyroth captured
- Elena must choose between her life and the dragon
- Cliffhanger ending

## Themes
- Friendship and loyalty
- Environmental conservation
- Coming of age
- Sacrifice and duty

## Target Length: 20 chapters
## Estimated Word Count: 60,000 words
"""

    def _generate_mock_chapter(self) -> str:
        """Generate a mock chapter"""
        return """# Chapter 1: The Awakening

The morning sun cast long shadows across the mountain village of Stonebrook as Elena hurried through the cobblestone streets. She was late—again—for her apprenticeship at the village archive.

"Elena!" called Master Aldric from the archive doorway. "The scrolls won't dust themselves."

"I know, I know," she replied, breathless. "But something strange happened on the way here."

Master Aldric raised an eyebrow. "Strange? How so?"

"I heard something," Elena said, lowering her voice. "From the old caves above the village. It sounded like... breathing."

The old archivist's eyes widened. For a moment, he said nothing. Then, in a voice barely above a whisper: "The prophecy."

"What prophecy?"

Master Aldric led her to the deepest part of the archive, where scrolls thousands of years old were stored. He pulled out a dusty parchment and unrolled it.

"In the time of greatest darkness," he read, "when the world has forgotten its magic, a young guardian shall awaken. One who can hear the dragon's call, and protect the last of its kind from those who would see it destroyed."

Elena felt a chill run down her spine. "You think... this is about me?"

"I have been waiting for this moment for forty years," Aldric said. "Come with me. There is something you must see."

They climbed the winding path to the old caves, Elena's heart pounding with each step. As they entered the largest cavern, she heard it again—the sound of breathing. But louder now.

And then she saw it.

A dragon. Not the mindless beasts from stories, but a magnificent creature with scales like rubies and eyes that held ancient wisdom. It was chained, weakened, but alive.

"Pyroth," Aldric whispered. "The last of his kind."

The dragon turned its massive head toward them. When its golden eyes met Elena's, she felt something awaken inside her—a power she never knew she had.

"Elena," the dragon spoke directly into her mind. "I have been waiting for you."

[End of Chapter 1]
"""

    def count_tokens(self, text: str) -> int:
        """Mock token count - approximate by dividing by 4"""
        return len(text) // 4

    @property
    def provider_name(self) -> str:
        """Return provider name"""
        return "mock"
