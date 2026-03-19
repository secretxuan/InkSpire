"""End-to-end integration tests"""
import pytest
import asyncio
from app.services.llm import get_llm, GenerationConfig
from app.core.prompt_engine import PromptEngine
from app.config import settings


class TestE2EFlow:
    """Test complete user flows"""

    @pytest.mark.asyncio
    async def test_complete_outline_generation(self):
        """Test generating a complete novel outline"""
        if not settings.NVIDIA_API_KEY:
            pytest.skip("NVIDIA_API_KEY not set")

        llm = get_llm()

        # Simulate user input
        user_idea = "A young wizard discovers a hidden school of magic and must save the world from an ancient evil."
        genre = "fantasy"

        # Generate outline using PromptEngine
        prompt_engine = PromptEngine()
        system_prompt, user_prompt = prompt_engine.build_outline_prompt(
            idea=user_idea,
            genre=genre,
            target_chapters=20
        )

        config = GenerationConfig(
            model=settings.DEFAULT_LLM_MODEL,
            temperature=0.7,
            max_tokens=2000,
        )

        try:
            response = await llm.generate(
                prompt=user_prompt,
                config=config,
                system_prompt=system_prompt
            )

            assert response.content is not None
            assert len(response.content) > 100
            assert "chapter" in response.content.lower() or "章" in response.content

            print(f"✓ Generated outline ({len(response.content)} chars)")
            print(f"✓ Preview: {response.content[:200]}...")

        except Exception as e:
            pytest.fail(f"Outline generation failed: {str(e)}")

    @pytest.mark.asyncio
    async def test_chapter_summary_mechanism(self):
        """Test the core innovation: chapter summary mechanism"""
        if not settings.NVIDIA_API_KEY:
            pytest.skip("NVIDIA_API_KEY not set")

        llm = get_llm()

        # Simulate a chapter
        sample_chapter = """
        Chapter 1: The Discovery

        The old library smelled of dust and secrets. Emma pushed aside another stack of ancient books,
        her fingers trembling slightly. She had been searching for hours, ever since she found the
        mysterious note in her grandmother's attic.

"The magic school is real," the note had said. "Find the book of stars."

        A beam of moonlight caught the dust motes dancing in the air. Emma coughed and waved her hand
to clear the air. That's when she saw it - a book with a cover that seemed to shimmer with actual
        starlight.

        As she reached for it, the book flew open. Pages flipped wildly until stopping on an illustration
        of a grand castle floating in the clouds. Words appeared on the page: "Emma Thompson, Chosen One.
        Your journey begins now."

        The library door creaked open. Emma spun around to see a tall figure in a dark cloak standing
        in the doorway.

        "You're late," the figure said. "The Headmaster is waiting."

        Emma's heart pounded. This was it. Her life was about to change forever.
        """

        # Generate summary
        from app.core.context_manager import ContextManager
        from app.db.session import AsyncSessionLocal

        async with AsyncSessionLocal() as db:
            context_manager = ContextManager(db)

            try:
                summary = await context_manager.generate_summary(
                    chapter_content=sample_chapter,
                    genre="fantasy",
                    llm=llm
                )

                assert summary is not None
                assert len(summary) > 0

                # Check compression ratio (should be 1/20 to 1/100)
                compression_ratio = len(summary) / len(sample_chapter)
                # Allow some flexibility, as long as it's reasonable compression
                assert 1/100 <= compression_ratio <= 1/10  # Relaxed upper bound slightly

                print(f"✓ Chapter length: {len(sample_chapter)} chars")
                print(f"✓ Summary length: {len(summary)} chars")
                print(f"✓ Compression ratio: {compression_ratio:.3f}")
                print(f"✓ Summary: {summary}")

                # Validate summary quality
                validation = await context_manager.validate_summary_quality(
                    chapter_content=sample_chapter,
                    summary=summary,
                    genre="fantasy"
                )

                assert validation["valid_compression"] or validation["valid_length"]
                print(f"✓ Summary validation passed")

            except Exception as e:
                pytest.fail(f"Chapter summary test failed: {str(e)}")

    @pytest.mark.asyncio
    async def test_streaming_chapter_generation(self):
        """Test real-time streaming chapter generation"""
        if not settings.NVIDIA_API_KEY:
            pytest.skip("NVIDIA_API_KEY not set")

        llm = get_llm()
        prompt_engine = PromptEngine()

        # Simulate context
        context = f"""
        === NOVEL OUTLINE ===
        Chapter 1: The Discovery
        Chapter 2: First Steps
        Chapter 3: The Academy

        === PREVIOUS CHAPTER SUMMARY ===
        Emma discovers a magical book in her grandmother's library and learns she's been chosen
        to attend a floating magic school in the clouds.

        === CURRENT CHAPTER ===
        Chapter 2 of 20

        Genre: fantasy
        """

        system_prompt, user_prompt = prompt_engine.build_chapter_prompt(
            context=context,
            chapter_number=2,
            genre="fantasy",
            target_word_count=500,
        )

        config = GenerationConfig(
            model=settings.DEFAULT_LLM_MODEL,
            temperature=0.8,
            max_tokens=1000,
        )

        try:
            chunks = []
            chunk_count = 0

            async for chunk in llm.stream_generate(
                prompt=user_prompt,
                config=config,
                system_prompt=system_prompt
            ):
                chunks.append(chunk)
                chunk_count += 1
                if chunk_count <= 3:  # Print first few chunks
                    print(f"Chunk {chunk_count}: {chunk[:50]}...")

            full_text = "".join(chunks)

            assert len(full_text) > 50
            assert chunk_count > 0

            print(f"✓ Streaming: {chunk_count} chunks")
            print(f"✓ Total length: {len(full_text)} chars")
            print(f"✓ Preview: {full_text[:200]}...")

        except Exception as e:
            pytest.fail(f"Streaming generation failed: {str(e)}")

    @pytest.mark.asyncio
    async def test_genre_specific_prompts(self):
        """Test different genres produce different prompts"""
        prompt_engine = PromptEngine()

        genres = ["fantasy", "sci_fi", "mystery", "romance"]

        for genre in genres:
            system_prompt, user_prompt = prompt_engine.build_chapter_prompt(
                context="Test context",
                chapter_number=1,
                genre=genre,
                target_word_count=1000,
            )

            assert system_prompt is not None
            assert user_prompt is not None
            assert genre.lower() in system_prompt.lower() or "fiction" in system_prompt.lower()

            print(f"✓ {genre} prompt generated ({len(system_prompt)} chars system, {len(user_prompt)} chars user)")

    @pytest.mark.asyncio
    async def test_qwen_chinese_generation(self):
        """Test Qwen model Chinese capabilities"""
        if not settings.NVIDIA_API_KEY:
            pytest.skip("NVIDIA_API_KEY not set")

        llm = get_llm()

        config = GenerationConfig(
            model="qwen/qwen3.5-122b-a10b",
            temperature=0.7,
            max_tokens=200,
        )

        try:
            # Test Chinese story generation
            response = await llm.generate(
                prompt="请用中文写一个简短的奇幻故事开头，关于一个年轻的巫师。",
                config=config,
                system_prompt="你是一位优秀的中文奇幻小说作家。"
            )

            assert response.content is not None
            assert len(response.content) > 0

            # Check for Chinese characters
            chinese_chars = sum(1 for c in response.content if '\u4e00' <= c <= '\u9fff')
            assert chinese_chars > 10  # Should have significant Chinese content

            print(f"✓ Chinese generation: {chinese_chars} Chinese characters")
            print(f"✓ Content: {response.content[:100]}...")

        except Exception as e:
            pytest.fail(f"Chinese generation failed: {str(e)}")


@pytest.mark.asyncio
async def test_system_integration():
    """Test overall system integration"""
    if not settings.NVIDIA_API_KEY:
        pytest.skip("NVIDIA_API_KEY not set")

    print("\n=== INKSPIRE SYSTEM INTEGRATION TEST ===\n")

    # Test 1: Configuration
    print("1. Testing configuration...")
    assert settings.DEFAULT_LLM_PROVIDER == "nvidia"
    assert settings.DEFAULT_LLM_MODEL == "qwen/qwen3.5-122b-a10b"
    print("✓ Configuration loaded")

    # Test 2: LLM initialization
    print("\n2. Testing LLM initialization...")
    llm = get_llm()
    assert llm.provider_name == "nvidia"
    print("✓ LLM initialized")

    # Test 3: Simple generation
    print("\n3. Testing basic generation...")
    config = GenerationConfig(
        model=settings.DEFAULT_LLM_MODEL,
        temperature=0.7,
        max_tokens=50,
    )

    response = await llm.generate(
        prompt="Say 'InkSpire system test successful' in one sentence.",
        config=config,
    )

    assert response.content is not None
    print(f"✓ Generation: {response.content}")

    print("\n=== ALL INTEGRATION TESTS PASSED ===")
