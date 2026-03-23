"""
DialogueManager - Multi-turn dialogue for clarifying user intent

This module manages the dialogue phase where the system asks clarifying
questions to better understand the user's vision before generating the outline.
"""

from typing import Optional, List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import json
import logging
import os

logger = logging.getLogger(__name__)

from app.models.novel import Novel, NovelStatus
from app.services.llm.base import BaseLLM, GenerationConfig
from app.services.llm.factory import get_llm
from app.core.prompt_engine import PromptEngine
from app.utils.language_detector import LanguageDetector


class DialogueMessage:
    """A message in the dialogue"""

    def __init__(
        self,
        role: str,  # 'system', 'assistant', or 'user'
        content: str,
        timestamp: Optional[str] = None
    ):
        self.role = role
        self.content = content
        self.timestamp = timestamp


class DialogueManager:
    """
    Manages multi-turn dialogue to clarify user's novel idea

    This system:
    1. Analyzes the user's initial idea
    2. Identifies areas needing clarification (genre, characters, tone, themes, etc.)
    3. Asks targeted questions
    4. Collects and incorporates responses
    5. Builds comprehensive context for outline generation
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.prompt_engine = PromptEngine()

    async def start_dialogue(
        self,
        novel_id: int,
        llm_provider: Optional[str] = None
    ) -> List[str]:
        """
        Start dialogue by generating initial clarifying questions

        Args:
            novel_id: The novel ID
            llm_provider: The LLM provider to use

        Returns:
            List of clarifying questions

        Raises:
            ValueError: If novel not found
        """
        # Get novel
        result = await self.db.execute(
            select(Novel).where(Novel.id == novel_id)
        )
        novel = result.scalar_one_or_none()

        if not novel:
            raise ValueError(f"Novel {novel_id} not found")

        # Update status
        novel.status = NovelStatus.dialogue
        await self.db.commit()

        # Use default provider if not specified
        if llm_provider is None:
            llm_provider = os.getenv("DEFAULT_LLM_PROVIDER", "nvidia")

        # Try to generate questions with LLM, fall back to predefined questions
        try:
            llm = get_llm(llm_provider)
            questions = await self._generate_questions(
                idea=novel.original_idea,
                genre=novel.genre,
                llm=llm
            )
        except Exception as e:
            # LLM not available, use fallback questions
            logger.warning(f"LLM not available, using fallback questions: {e}")
            questions = self._get_fallback_questions(novel.genre, novel.original_idea)

        return questions

    async def _generate_questions(
        self,
        idea: str,
        genre: Optional[str],
        llm: BaseLLM
    ) -> List[str]:
        """Generate clarifying questions based on the idea"""

        try:
            system_prompt = """你是一位专业的小说编辑，正在帮助作者完善他们的小说构思。
你的任务是提出3-5个有针对性的澄清问题，以帮助生成更好的小说大纲。

分析故事构思，找出缺失或不清楚的地方：
- 类型惯例和期望
- 主角动机和成长弧线
- 背景设定和世界观细节
- 基调和风格偏好
- 情节结构和节奏
- 主题和情感共鸣
- 目标读者群

提出具体、深思熟虑的问题，表明你理解了这个构思，并希望帮助作者进一步完善它。
所有问题必须使用中文。"""

            user_prompt = f"""分析这个故事构思并生成3-5个澄清问题：

类型：{genre or '未指定'}

故事构思：
{idea}

请以编号列表形式生成问题（1. 2. 3. 等）。每个问题都应该具体且发人深省。
所有问题必须使用中文。

问题："""

            config = GenerationConfig(
                model=llm.DEFAULT_MODEL if hasattr(llm, 'DEFAULT_MODEL') else "claude-3-5-sonnet-20241022",
                temperature=0.7,
                max_tokens=1000,
            )

            response = await llm.generate(
                prompt=user_prompt,
                config=config,
                system_prompt=system_prompt
            )

            # Parse questions from response
            questions_text = response.content.strip()
            questions = self._parse_questions(questions_text)

            return questions

        except Exception as e:
            # Fallback to predefined questions if LLM call fails
            logger.warning(f"LLM call failed, using fallback questions: {e}")
            return self._get_fallback_questions(genre, idea)

    def _parse_questions(self, text: str) -> List[str]:
        """Parse numbered questions from text"""
        questions = []
        lines = text.split('\n')

        current_question = []
        for line in lines:
            line = line.strip()
            # Check if line starts with a number
            if line and (line[0].isdigit() or line.startswith('-')):
                if current_question:
                    questions.append(' '.join(current_question))
                current_question = [line]
            elif current_question:
                current_question.append(line)

        if current_question:
            questions.append(' '.join(current_question))

        return questions

    def _get_fallback_questions(self, genre: Optional[str], idea: str) -> List[str]:
        """Get fallback questions when LLM is not available"""
        # Genre-specific questions (中文)
        genre_questions = {
            'fantasy': [
                '你的世界里存在什么样的魔法系统？它是如何运作的？',
                '这个世界里主要的势力或王国有哪些？',
                '推动剧情发展的预言或古老历史是什么？',
            ],
            'sci_fi': [
                '你的世界中存在什么水平的科技？',
                '在这个设定中，太空旅行或未来社会如何运作？',
                '什么科学发现或事故引发了这些事件？',
            ],
            'mystery': [
                '需要解决的核心犯罪或谜题是什么？',
                '主要嫌疑人有哪些，他们的动机是什么？',
                '什么线索将逐步揭示真相？',
            ],
            'romance': [
                '什么阻碍了主角们在一起？',
                '他们如何相遇，第一印象如何？',
                '他们需要什么样的个人成长才能准备好迎接爱情？',
            ],
            'thriller': [
                '当前的威胁或危险是什么？',
                '反派是谁，他们想要什么？',
                '如果主角失败，会有什么后果？',
            ],
            'horror': [
                '恐惧或邪恶的源头是什么？',
                '在这种情况下生存的规则是什么？',
                '什么创伤或背景故事困扰着角色们？',
            ],
        }

        # Get genre-specific questions if available
        if genre and genre.lower() in genre_questions:
            base_questions = genre_questions[genre.lower()]
        else:
            # General questions for any genre (中文)
            base_questions = [
                '你的主角是谁，他们最想要什么？',
                '他们面临的主要冲突或障碍是什么？',
                '故事背景是什么，为什么它对故事很重要？',
            ]

        # Add universal questions (中文)
        additional_questions = [
            '你想探索什么主题或信息？',
            '你设想的故事结局是怎样的？',
        ]

        # Combine and limit to 5 questions
        all_questions = base_questions + additional_questions
        return all_questions[:5]

    async def process_response(
        self,
        novel_id: int,
        question: str,
        answer: str,
        llm_provider: Optional[str] = None
    ) -> Optional[str]:
        """
        Process user's response to a question

        Args:
            novel_id: The novel ID
            question: The question that was asked
            answer: The user's answer
            llm_provider: The LLM provider to use

        Returns:
            Follow-up question if needed, None if dialogue should end
        """
        # Get novel
        result = await self.db.execute(
            select(Novel).where(Novel.id == novel_id)
        )
        novel = result.scalar_one_or_none()

        if not novel:
            raise ValueError(f"Novel {novel_id} not found")

        # Store response
        if not novel.user_responses:
            novel.user_responses = json.dumps({})

        responses = json.loads(novel.user_responses)
        responses[question] = answer
        novel.user_responses = json.dumps(responses)
        await self.db.commit()

        # Check if user wants to stop questioning
        # Keywords that indicate user wants LLM to proceed without more questions
        stop_keywords = [
            "全部交给你", "全部由你", "别再问我", "别问了", "你决定",
            "你来决定", "你直接", "全部给你", "全部给你决定",
            "don't ask", "up to you", "your decision", "you decide",
            "stop asking", "no more questions", "交给你", "你来",
            "全部交给", "不要再问", "别再问了"
        ]

        answer_lower = answer.lower()
        for keyword in stop_keywords:
            if keyword.lower() in answer_lower:
                logger.info(f"User indicated they want to stop questioning: {answer}")
                return None

        # Check if we have enough questions (limit to 10 to prevent infinite questioning)
        num_responses = len(responses)
        if num_responses >= 10:
            logger.info(f"Reached maximum question limit ({num_responses}), ending dialogue")
            return None

        # Use default provider if not specified
        if llm_provider is None:
            llm_provider = os.getenv("DEFAULT_LLM_PROVIDER", "nvidia")

        # Try to generate follow-up with LLM, fall back to predefined questions
        try:
            llm = get_llm(llm_provider)
            follow_up = await self._generate_follow_up(
                idea=novel.original_idea,
                genre=novel.genre,
                previous_responses=responses,
                llm=llm
            )
        except Exception as e:
            # LLM not available, use fallback logic
            logger.warning(f"LLM not available for follow-up: {e}")
            # Get next fallback question
            all_fallback = self._get_fallback_questions(novel.genre, novel.original_idea)
            asked_questions = list(responses.keys())
            # Find a fallback question that hasn't been asked yet
            for fallback_q in all_fallback:
                if fallback_q not in asked_questions:
                    return fallback_q
            # If we've asked all fallback questions, end dialogue
            return None

        return follow_up

    async def _generate_follow_up(
        self,
        idea: str,
        genre: Optional[str],
        previous_responses: Dict[str, str],
        llm: BaseLLM
    ) -> Optional[str]:
        """Generate a follow-up question"""

        system_prompt = """你是一位专业的小说编辑，正在帮助作者完善他们的小说构思。
根据作者对之前问题的回答，提出一个深入的澄清问题。

重点关注：
- 角色动机和成长
- 情节发展和冲突
- 世界观细节
- 主题和情感
- 故事节奏

请直接提问，不要编号，不要有任何额外的解释或评论。
所有回复必须使用中文。"""

        # Format previous Q&A
        qa_text = "\n".join([
            f"问：{q}\n答：{a}\n"
            for q, a in previous_responses.items()
        ])

        user_prompt = f"""根据这段对话，提出一个深入的澄清问题：

类型：{genre or '未指定'}

故事构思：
{idea}

之前的问题和回答：
{qa_text}

请提出一个具体的、发人深省的澄清问题。直接提问，不要有任何额外说明。
所有回复必须使用中文。

问题："""

        config = GenerationConfig(
            model=llm.DEFAULT_MODEL if hasattr(llm, 'DEFAULT_MODEL') else "claude-3-5-sonnet-20241022",
            temperature=0.7,
            max_tokens=500,
        )

        response = await llm.generate(
            prompt=user_prompt,
            config=config,
            system_prompt=system_prompt
        )

        result = response.content.strip()

        # Always return the question, let user decide when to end
        return result

    async def end_dialogue(self, novel_id: int, llm_provider: Optional[str] = None) -> str:
        """
        End dialogue and generate brief outline for user confirmation

        Args:
            novel_id: The novel ID
            llm_provider: The LLM provider to use

        Returns:
            Brief outline for user confirmation
        """
        # Get novel
        result = await self.db.execute(
            select(Novel).where(Novel.id == novel_id)
        )
        novel = result.scalar_one_or_none()

        if not novel:
            raise ValueError(f"Novel {novel_id} not found")

        # Detect language from user responses and original idea
        detected_language = self._detect_language_from_dialogue(novel)

        # Update language
        novel.language = detected_language
        await self.db.commit()

        # Use default provider if not specified
        if llm_provider is None:
            llm_provider = os.getenv("DEFAULT_LLM_PROVIDER", "nvidia")

        # Generate brief outline
        try:
            llm = get_llm(llm_provider)
            brief_outline = await self._generate_brief_outline(
                novel=novel,
                llm=llm
            )
        except Exception as e:
            logger.error(f"Failed to generate brief outline: {e}")
            # Fallback: return a simple summary
            responses = json.loads(novel.user_responses) if novel.user_responses else {}
            brief_outline = f"类型：{novel.genre or '未指定'}\n\n构思：{novel.original_idea}\n\n已回答 {len(responses)} 个澄清问题。"

        return brief_outline

    async def _generate_brief_outline(
        self,
        novel: Novel,
        llm: BaseLLM
    ) -> str:
        """Generate a brief outline for user confirmation"""

        # Get user responses
        responses = json.loads(novel.user_responses) if novel.user_responses else {}

        # Format responses
        responses_text = "\n\n".join([
            f"Q: {q}\nA: {a}"
            for q, a in responses.items()
        ])

        # Determine language for prompt
        language = novel.language or "en"

        if language == "zh":
            system_prompt = """你是一位专业的小说编辑。根据用户提供的信息，生成一份简要的小说大纲。

大纲应包括：
1. 一句话故事梗概（logline）
2. 主要角色（2-3个）
3. 核心冲突
4. 故事走向（3-5个关键情节）

要求：
- 简洁明了，不超过500字
- 突出故事的核心看点
- 让用户能快速确认故事方向

请使用中文。"""

            user_prompt = f"""根据以下信息生成简要大纲：

类型：{novel.genre or '未指定'}

原始构思：
{novel.original_idea}

用户回答：
{responses_text}

请生成简要大纲（不超过500字）："""
        else:
            system_prompt = """You are a professional novel editor. Generate a brief novel outline based on user input.

The outline should include:
1. One-sentence story premise (logline)
2. Main characters (2-3)
3. Core conflict
4. Story arc (3-5 key plot points)

Requirements:
- Concise, under 500 words
- Highlight the story's core appeal
- Allow user to quickly confirm story direction

Please use English."""

            user_prompt = f"""Generate a brief outline based on the following information:

Genre: {novel.genre or 'Unspecified'}

Original idea:
{novel.original_idea}

User responses:
{responses_text}

Please generate a brief outline (under 500 words):"""

        config = GenerationConfig(
            model=llm.DEFAULT_MODEL if hasattr(llm, 'DEFAULT_MODEL') else "claude-3-5-sonnet-20241022",
            temperature=0.7,
            max_tokens=1000,
        )

        response = await llm.generate(
            prompt=user_prompt,
            config=config,
            system_prompt=system_prompt
        )

        return response.content.strip()

    def _detect_language_from_dialogue(self, novel: Novel) -> str:
        """
        Detect the primary language used in the dialogue

        Args:
            novel: The novel object

        Returns:
            'zh' for Chinese, 'en' for English
        """
        # Combine original idea and all user responses
        text_to_analyze = novel.original_idea

        if novel.user_responses:
            try:
                responses = json.loads(novel.user_responses)
                # Combine all user answers
                for answer in responses.values():
                    text_to_analyze += " " + str(answer)
            except (json.JSONDecodeError, TypeError):
                pass

        # Detect language
        return LanguageDetector.detect_from_string(text_to_analyze, threshold=0.3)

    async def get_dialogue_summary(self, novel_id: int) -> Dict:
        """
        Get a summary of the dialogue for outline generation

        Args:
            novel_id: The novel ID

        Returns:
            Dictionary with dialogue summary
        """
        # Get novel
        result = await self.db.execute(
            select(Novel).where(Novel.id == novel_id)
        )
        novel = result.scalar_one_or_none()

        if not novel:
            raise ValueError(f"Novel {novel_id} not found")

        responses = json.loads(novel.user_responses) if novel.user_responses else {}

        return {
            "original_idea": novel.original_idea,
            "genre": novel.genre,
            "clarification_responses": responses,
            "total_questions": len(responses),
        }
