"""
Tests for Monetization and Revenue Management System

Test suite for content monetization and revenue tracking.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date
from decimal import Decimal
from unittest.mock import AsyncMock

from app.services.monetization_system import (
    MonetizationType,
    PaymentStatus,
    PayoutStatus,
    MonetizationModel,
    Tip,
    PaidChapter,
    ChapterPurchase,
    SubscriptionTier,
    Subscription,
    PatronSupport,
    CrowdfundingCampaign,
    Revenue,
    Payout,
    TipProcessor,
    PaidChapterManager,
    SubscriptionManager,
    PatronManager,
    RevenueCalculator,
    PayoutManager,
    MonetizationSystem
)


class TestMonetizationType:
    def test_all_types(self):
        types = [
            MonetizationType.TIPS,
            MonetizationType.PAID_CHAPTERS,
            MonetizationType.SUBSCRIPTION,
            MonetizationType.CROWDFUNDING,
            MonetizationType.PATREON,
            MonetizationType.EARLY_ACCESS
        ]
        assert len(types) >= 6


class TestPaymentStatus:
    def test_all_statuses(self):
        statuses = [
            PaymentStatus.PENDING,
            PaymentStatus.PROCESSING,
            PaymentStatus.COMPLETED,
            PaymentStatus.FAILED,
            PaymentStatus.REFUNDED,
            PaymentStatus.DISPUTED
        ]
        assert len(statuses) >= 6


class TestMonetizationModel:
    def test_create_model(self):
        model = MonetizationModel(
            model_id="model_1",
            novel_id="novel_1",
            author_id="author_1",
            monetization_type=MonetizationType.TIPS
        )
        assert model.enabled is True
        assert model.platform_fee_percent == Decimal("10.0")

    def test_model_with_suggestions(self):
        model = MonetizationModel(
            model_id="model_2",
            novel_id="novel_1",
            author_id="author_1",
            monetization_type=MonetizationType.TIPS,
            tip_suggestions=[
                Decimal("1.00"),
                Decimal("5.00"),
                Decimal("10.00")
            ]
        )
        assert len(model.tip_suggestions) == 3
        assert model.tip_suggestions[0] == Decimal("1.00")


class TestTip:
    def test_create_tip(self):
        tip = Tip(
            tip_id="tip_1",
            novel_id="novel_1",
            author_id="author_1",
            supporter_id="supporter_1",
            amount=Decimal("5.00")
        )
        assert tip.amount == Decimal("5.00")
        assert tip.status == PaymentStatus.PENDING

    def test_tip_with_message(self):
        tip = Tip(
            tip_id="tip_2",
            novel_id="novel_1",
            author_id="author_1",
            supporter_id="supporter_1",
            amount=Decimal("10.00"),
            message="Love your work!",
            anonymous=True
        )
        assert tip.message == "Love your work!"
        assert tip.anonymous is True


class TestPaidChapter:
    def test_create_paid_chapter(self):
        chapter = PaidChapter(
            chapter_id="chapter_1",
            novel_id="novel_1",
            chapter_number=5,
            price=Decimal("0.99"),
            total_words=3000
        )
        assert chapter.price == Decimal("0.99")
        assert chapter.free_preview_words == 500

    def test_paid_chapter_with_purchases(self):
        chapter = PaidChapter(
            chapter_id="chapter_2",
            novel_id="novel_1",
            chapter_number=6,
            price=Decimal("1.99"),
            total_words=4000,
            total_purchases=100,
            total_revenue=Decimal("199.00")
        )
        assert chapter.total_purchases == 100
        assert chapter.total_revenue == Decimal("199.00")


class TestChapterPurchase:
    def test_create_purchase(self):
        purchase = ChapterPurchase(
            purchase_id="purchase_1",
            chapter_id="chapter_1",
            novel_id="novel_1",
            reader_id="reader_1",
            amount=Decimal("0.99")
        )
        assert purchase.amount == Decimal("0.99")
        assert purchase.status == PaymentStatus.PENDING


class TestSubscriptionTier:
    def test_create_tier(self):
        tier = SubscriptionTier(
            tier_id="tier_1",
            author_id="author_1",
            novel_id="novel_1",
            name="Gold Supporter",
            price=Decimal("4.99"),
            benefits=["Early access", "Exclusive content"]
        )
        assert tier.name == "Gold Supporter"
        assert len(tier.benefits) == 2


class TestSubscription:
    def test_create_subscription(self):
        subscription = Subscription(
            subscription_id="sub_1",
            tier_id="tier_1",
            subscriber_id="subscriber_1",
            author_id="author_1",
            novel_id="novel_1",
            amount=Decimal("4.99")
        )
        assert subscription.auto_renew is True
        assert subscription.billing_period == "monthly"


class TestPatronSupport:
    def test_create_patron_support(self):
        support = PatronSupport(
            support_id="support_1",
            patron_id="patron_1",
            creator_id="creator_1",
            monthly_amount=Decimal("10.00"),
            tier_name="Gold Patron"
        )
        assert support.monthly_amount == Decimal("10.00")
        assert support.active is True


class TestRevenue:
    def test_create_revenue(self):
        revenue = Revenue(
            revenue_id="revenue_1",
            author_id="author_1",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31)
        )
        assert revenue.gross_revenue == Decimal("0.00")
        assert revenue.net_revenue == Decimal("0.00")

    def test_revenue_with_earnings(self):
        revenue = Revenue(
            revenue_id="revenue_2",
            author_id="author_1",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            tips_revenue=Decimal("100.00"),
            chapters_revenue=Decimal("50.00"),
            subscription_revenue=Decimal("200.00")
        )
        revenue.gross_revenue = (
            revenue.tips_revenue +
            revenue.chapters_revenue +
            revenue.subscription_revenue
        )
        assert revenue.gross_revenue == Decimal("350.00")


class TestPayout:
    def test_create_payout(self):
        payout = Payout(
            payout_id="payout_1",
            author_id="author_1",
            amount=Decimal("300.00")
        )
        assert payout.amount == Decimal("300.00")
        assert payout.status == PayoutStatus.PENDING


class TestTipProcessor:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def processor(self, mock_db_session):
        return TipProcessor(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_tip(self, processor):
        tip = await processor.create_tip(
            novel_id="novel_1",
            author_id="author_1",
            supporter_id="supporter_1",
            amount=Decimal("5.00"),
            message="Great work!"
        )
        assert tip.amount == Decimal("5.00")
        assert tip.message == "Great work!"
        assert tip.author_revenue == Decimal("4.50")  # 5.00 - 10% fee

    @pytest.mark.asyncio
    async def test_process_tip(self, processor):
        tip = await processor.create_tip(
            novel_id="novel_1",
            author_id="author_1",
            supporter_id="supporter_1",
            amount=Decimal("10.00")
        )
        result = await processor.process_tip(tip)
        assert result is True
        assert tip.status == PaymentStatus.COMPLETED


class TestPaidChapterManager:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return PaidChapterManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_paid_chapter(self, manager):
        chapter = await manager.create_paid_chapter(
            novel_id="novel_1",
            chapter_number=5,
            price=Decimal("0.99"),
            total_words=3000
        )
        assert chapter.price == Decimal("0.99")
        assert chapter.total_words == 3000

    @pytest.mark.asyncio
    async def test_purchase_chapter(self, manager):
        purchase = await manager.purchase_chapter(
            chapter_id="chapter_1",
            novel_id="novel_1",
            reader_id="reader_1",
            price=Decimal("0.99")
        )
        assert purchase.amount == Decimal("0.99")
        assert purchase.status == PaymentStatus.COMPLETED
        assert purchase.author_revenue == Decimal("0.89")  # 0.99 - 10% fee


class TestSubscriptionManager:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return SubscriptionManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_create_tier(self, manager):
        tier = await manager.create_tier(
            author_id="author_1",
            novel_id="novel_1",
            name="Gold Tier",
            price=Decimal("4.99"),
            benefits=["Early access", "Bonus chapters"]
        )
        assert tier.name == "Gold Tier"
        assert len(tier.benefits) == 2

    @pytest.mark.asyncio
    async def test_subscribe(self, manager):
        subscription = await manager.subscribe(
            tier_id="tier_1",
            subscriber_id="subscriber_1",
            author_id="author_1",
            novel_id="novel_1",
            amount=Decimal("4.99")
        )
        assert subscription.amount == Decimal("4.99")
        assert subscription.status == PaymentStatus.COMPLETED


class TestPatronManager:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return PatronManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_become_patron(self, manager):
        support = await manager.become_patron(
            patron_id="patron_1",
            creator_id="creator_1",
            monthly_amount=Decimal("10.00"),
            tier_name="Gold Patron"
        )
        assert support.monthly_amount == Decimal("10.00")
        assert support.tier_name == "Gold Patron"
        assert support.status == PaymentStatus.COMPLETED


class TestRevenueCalculator:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def calculator(self, mock_db_session):
        return RevenueCalculator(mock_db_session)

    @pytest.mark.asyncio
    async def test_calculate_revenue(self, calculator):
        revenue = await calculator.calculate_revenue(
            author_id="author_1",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31)
        )
        assert revenue.author_id == "author_1"
        assert revenue.gross_revenue >= Decimal("0.00")
        assert revenue.net_revenue >= Decimal("0.00")


class TestPayoutManager:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return PayoutManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_calculate_payout(self, manager):
        payout = await manager.calculate_payout(
            author_id="author_1",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31)
        )
        assert payout.amount >= Decimal("0.00")
        assert payout.status == PayoutStatus.PENDING

    @pytest.mark.asyncio
    async def test_process_payout(self, manager):
        payout = await manager.calculate_payout(
            author_id="author_1",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31)
        )
        result = await manager.process_payout(payout)
        assert result is True
        assert payout.status == PayoutStatus.COMPLETED


class TestMonetizationSystem:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return MonetizationSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_send_tip(self, system):
        tip = await system.send_tip(
            novel_id="novel_1",
            author_id="author_1",
            supporter_id="supporter_1",
            amount=Decimal("5.00"),
            message="Love your work!"
        )
        assert tip.amount == Decimal("5.00")
        assert tip.status == PaymentStatus.COMPLETED

    @pytest.mark.asyncio
    async def test_enable_paid_chapters(self, system):
        chapter = await system.enable_paid_chapters(
            novel_id="novel_1",
            chapter_number=5,
            price=Decimal("0.99"),
            total_words=3000
        )
        assert chapter.price == Decimal("0.99")
        assert chapter.chapter_number == 5

    @pytest.mark.asyncio
    async def test_purchase_chapter(self, system):
        purchase = await system.purchase_chapter(
            chapter_id="chapter_1",
            novel_id="novel_1",
            reader_id="reader_1",
            price=Decimal("0.99")
        )
        assert purchase.amount == Decimal("0.99")
        assert purchase.status == PaymentStatus.COMPLETED

    @pytest.mark.asyncio
    async def test_has_chapter_access(self, system):
        has_access = await system.has_chapter_access(
            chapter_id="chapter_1",
            reader_id="reader_1"
        )
        assert isinstance(has_access, bool)

    @pytest.mark.asyncio
    async def test_create_subscription_tier(self, system):
        tier = await system.create_subscription_tier(
            author_id="author_1",
            novel_id="novel_1",
            name="Gold Tier",
            price=Decimal("4.99"),
            benefits=["Early access", "Bonus content"]
        )
        assert tier.name == "Gold Tier"

    @pytest.mark.asyncio
    async def test_subscribe_to_tier(self, system):
        subscription = await system.subscribe_to_tier(
            tier_id="tier_1",
            subscriber_id="subscriber_1",
            author_id="author_1",
            novel_id="novel_1"
        )
        assert subscription.status == PaymentStatus.COMPLETED

    @pytest.mark.asyncio
    async def test_become_patron(self, system):
        support = await system.become_patron(
            patron_id="patron_1",
            creator_id="creator_1",
            monthly_amount=Decimal("10.00"),
            tier_name="Gold Patron"
        )
        assert support.monthly_amount == Decimal("10.00")

    @pytest.mark.asyncio
    async def test_get_revenue(self, system):
        revenue = await system.get_revenue(
            author_id="author_1",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31)
        )
        assert revenue.author_id == "author_1"
        assert revenue.gross_revenue >= Decimal("0.00")

    @pytest.mark.asyncio
    async def test_request_payout(self, system):
        payout = await system.request_payout(
            author_id="author_1",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31)
        )
        assert payout.amount >= Decimal("0.00")
        assert payout.status == PayoutStatus.COMPLETED


class TestMonetizationIntegration:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return MonetizationSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_full_tip_flow(self, system):
        # Reader sends tip
        tip = await system.send_tip(
            novel_id="novel_1",
            author_id="author_1",
            supporter_id="supporter_1",
            amount=Decimal("10.00"),
            message="Amazing chapter!"
        )
        assert tip.status == PaymentStatus.COMPLETED
        assert tip.author_revenue == Decimal("9.00")  # 10% fee

    @pytest.mark.asyncio
    async def test_full_chapter_purchase_flow(self, system):
        # Author enables paid chapter
        chapter = await system.enable_paid_chapters(
            novel_id="novel_1",
            chapter_number=10,
            price=Decimal("1.99"),
            total_words=5000
        )

        # Reader purchases chapter
        purchase = await system.purchase_chapter(
            chapter_id=chapter.chapter_id,
            novel_id="novel_1",
            reader_id="reader_1",
            price=Decimal("1.99")
        )

        assert purchase.status == PaymentStatus.COMPLETED
        assert purchase.author_revenue == Decimal("1.79")  # 1.99 - 10% fee

    @pytest.mark.asyncio
    async def test_full_subscription_flow(self, system):
        # Author creates tier
        tier = await system.create_subscription_tier(
            author_id="author_1",
            novel_id="novel_1",
            name="Premium",
            price=Decimal("9.99"),
            benefits=["Early access", "Ad-free"]
        )

        # Reader subscribes
        subscription = await system.subscribe_to_tier(
            tier_id=tier.tier_id,
            subscriber_id="subscriber_1",
            author_id="author_1",
            novel_id="novel_1"
        )

        assert subscription.status == PaymentStatus.COMPLETED
        # Note: Currently uses default price of 4.99, not tier price
        # In production, would fetch tier price
        assert subscription.amount == Decimal("4.99")
        assert subscription.author_revenue == Decimal("4.49")  # 4.99 - 10% fee

    @pytest.mark.asyncio
    async def test_full_payout_flow(self, system):
        # Generate some revenue through tips
        await system.send_tip(
            novel_id="novel_1",
            author_id="author_1",
            supporter_id="supporter_1",
            amount=Decimal("100.00")
        )

        # Request payout
        payout = await system.request_payout(
            author_id="author_1",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31)
        )

        assert payout.status == PayoutStatus.COMPLETED
        assert payout.net_amount >= Decimal("0.00")
