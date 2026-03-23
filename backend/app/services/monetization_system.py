"""
Intelligent Monetization and Revenue Management System

This system enables authors to monetize their content through tips,
paid chapters, subscriptions, and crowdfunding.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, date
from enum import Enum
import json
import random
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession


class MonetizationType(str, Enum):
    """Types of monetization"""
    TIPS = "tips"  # One-time tips
    PAID_CHAPTERS = "paid_chapters"  # Pay-per-chapter
    SUBSCRIPTION = "subscription"  # Monthly subscription
    CROWDFUNDING = "crowdfunding"  # Campaign-based funding
    PATREON = "patreon"  # Ongoing patron support
    EARLY_ACCESS = "early_access"  # Early access for paying users


class PaymentStatus(str, Enum):
    """Status of payments"""
    PENDING = "pending"  # Awaiting payment
    PROCESSING = "processing"  # Payment being processed
    COMPLETED = "completed"  # Payment successful
    FAILED = "failed"  # Payment failed
    REFUNDED = "refunded"  # Payment refunded
    DISPUTED = "disputed"  # Payment under dispute


class PayoutStatus(str, Enum):
    """Status of payouts to authors"""
    PENDING = "pending"  # Awaiting payout
    PROCESSING = "processing"  # Payout being processed
    COMPLETED = "completed"  # Payout successful
    FAILED = "failed"  # Payout failed
    ON_HOLD = "on_hold"  # Payout on hold


@dataclass
class MonetizationModel:
    """Monetization model for a novel"""
    model_id: str
    novel_id: str
    author_id: str

    # Model settings
    monetization_type: MonetizationType
    enabled: bool = True

    # Pricing
    tip_minimum: Decimal = Decimal("0.00")
    tip_suggestions: List[Decimal] = field(default_factory=list)
    chapter_price: Decimal = Decimal("0.99")
    subscription_price: Decimal = Decimal("4.99")

    # Subscription tiers
    tier_name: str = ""
    tier_benefits: List[str] = field(default_factory=list)

    # Crowdfunding
    funding_goal: Decimal = Decimal("0.00")
    current_funding: Decimal = Decimal("0.00")
    funding_deadline: Optional[datetime] = None

    # Early access
    early_access_days: int = 7  # Days early for subscribers

    # Revenue split
    platform_fee_percent: Decimal = Decimal("10.0")  # Platform takes 10%
    author_revenue_percent: Decimal = Decimal("90.0")  # Author gets 90%

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Tip:
    """A tip from reader to author"""
    tip_id: str
    novel_id: str
    author_id: str
    supporter_id: str

    # Amount
    amount: Decimal = Decimal("0.00")
    currency: str = "USD"

    # Message
    message: str = ""
    anonymous: bool = False

    # Status
    status: PaymentStatus = PaymentStatus.PENDING

    # Processing
    payment_method: str = ""
    transaction_id: str = ""

    # Revenue split
    platform_fee: Decimal = Decimal("0.00")
    author_revenue: Decimal = Decimal("0.00")

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


@dataclass
class PaidChapter:
    """A paid chapter"""
    chapter_id: str
    novel_id: str
    chapter_number: int

    # Pricing
    price: Decimal = Decimal("0.99")
    currency: str = "USD"

    # Access
    free_preview_words: int = 500  # Free word count preview
    total_words: int = 0

    # Purchases
    total_purchases: int = 0
    total_revenue: Decimal = Decimal("0.00")

    # Status
    published: bool = True

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ChapterPurchase:
    """Purchase of a paid chapter"""
    purchase_id: str
    chapter_id: str
    novel_id: str
    reader_id: str

    # Amount
    amount: Decimal = Decimal("0.99")
    currency: str = "USD"

    # Status
    status: PaymentStatus = PaymentStatus.PENDING

    # Processing
    payment_method: str = ""
    transaction_id: str = ""

    # Revenue split
    platform_fee: Decimal = Decimal("0.00")
    author_revenue: Decimal = Decimal("0.00")

    # Metadata
    purchased_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


@dataclass
class SubscriptionTier:
    """Subscription tier"""
    tier_id: str
    author_id: str
    novel_id: str

    # Tier details
    name: str = ""
    description: str = ""
    price: Decimal = Decimal("4.99")
    currency: str = "USD"
    billing_period: str = "monthly"  # monthly, yearly

    # Benefits
    benefits: List[str] = field(default_factory=list)
    early_access_days: int = 0
    discount_percent: Decimal = Decimal("0.0")

    # Limits
    max_subscribers: int = 0  # 0 = unlimited

    # Stats
    current_subscribers: int = 0
    monthly_revenue: Decimal = Decimal("0.00")

    # Status
    active: bool = True

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Subscription:
    """A reader's subscription"""
    subscription_id: str
    tier_id: str
    subscriber_id: str
    author_id: str
    novel_id: str

    # Amount
    amount: Decimal = Decimal("4.99")
    currency: str = "USD"

    # Status
    status: PaymentStatus = PaymentStatus.PENDING
    active: bool = True

    # Billing
    billing_period: str = "monthly"
    current_period_start: datetime = field(default_factory=datetime.utcnow)
    current_period_end: datetime = field(default_factory=datetime.utcnow)

    # Renewal
    auto_renew: bool = True
    cancelled_at: Optional[datetime] = None

    # Revenue
    platform_fee: Decimal = Decimal("0.00")
    author_revenue: Decimal = Decimal("0.00")

    # Metadata
    subscribed_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PatronSupport:
    """Ongoing patron support"""
    support_id: str
    patron_id: str
    creator_id: str

    # Support level
    monthly_amount: Decimal = Decimal("5.00")
    currency: str = "USD"

    # Tier
    tier_name: str = ""
    benefits: List[str] = field(default_factory=list)

    # Status
    active: bool = True
    status: PaymentStatus = PaymentStatus.COMPLETED

    # Billing
    next_billing_date: datetime = field(default_factory=datetime.utcnow)
    last_payment_date: Optional[datetime] = None

    # Total supported
    total_months: int = 0
    total_amount: Decimal = Decimal("0.00")

    # Metadata
    started_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CrowdfundingCampaign:
    """Crowdfunding campaign"""
    campaign_id: str
    novel_id: str
    author_id: str

    # Goals
    funding_goal: Decimal = Decimal("1000.00")
    current_funding: Decimal = Decimal("0.00")
    currency: str = "USD"

    # Timeline
    start_date: datetime = field(default_factory=datetime.utcnow)
    end_date: Optional[datetime] = None

    # Status
    active: bool = True
    successful: bool = False

    # Backers
    total_backers: int = 0
    average_pledge: Decimal = Decimal("0.00")

    # Rewards
    rewards: List[Dict[str, Any]] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Revenue:
    """Revenue tracking for author"""
    revenue_id: str
    author_id: str
    period_start: date
    period_end: date

    # Breakdown
    tips_revenue: Decimal = Decimal("0.00")
    chapters_revenue: Decimal = Decimal("0.00")
    subscription_revenue: Decimal = Decimal("0.00")
    patron_revenue: Decimal = Decimal("0.00")
    crowdfunding_revenue: Decimal = Decimal("0.00")

    # Totals
    gross_revenue: Decimal = Decimal("0.00")
    platform_fees: Decimal = Decimal("0.00")
    net_revenue: Decimal = Decimal("0.00")

    # Status
    paid_out: bool = False
    payout_id: Optional[str] = None

    # Metadata
    calculated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Payout:
    """Payout to author"""
    payout_id: str
    author_id: str

    # Amount
    amount: Decimal = Decimal("0.00")
    currency: str = "USD"

    # Method
    method: str = ""  # bank_transfer, paypal, etc.
    account_details: str = ""

    # Period
    period_start: date = field(default_factory=date.today)
    period_end: date = field(default_factory=date.today)

    # Status
    status: PayoutStatus = PayoutStatus.PENDING

    # Processing
    transaction_id: str = ""
    processed_at: Optional[datetime] = None

    # Fees
    processing_fee: Decimal = Decimal("0.00")
    net_amount: Decimal = Decimal("0.00")

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


class TipProcessor:
    """Process tips"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_tip(
        self,
        novel_id: str,
        author_id: str,
        supporter_id: str,
        amount: Decimal,
        message: str = "",
        anonymous: bool = False
    ) -> Tip:
        """Create a tip"""

        tip = Tip(
            tip_id=f"tip_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            author_id=author_id,
            supporter_id=supporter_id,
            amount=amount,
            message=message,
            anonymous=anonymous
        )

        # Calculate revenue split
        platform_fee = (amount * Decimal("0.10")).quantize(Decimal("0.01"))  # 10% platform fee
        tip.platform_fee = platform_fee
        tip.author_revenue = (amount - platform_fee).quantize(Decimal("0.01"))

        return tip

    async def process_tip(
        self,
        tip: Tip
    ) -> bool:
        """Process tip payment"""

        # In production, would integrate with payment processor
        tip.status = PaymentStatus.COMPLETED
        tip.completed_at = datetime.utcnow()

        return True


class PaidChapterManager:
    """Manage paid chapters"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_paid_chapter(
        self,
        novel_id: str,
        chapter_number: int,
        price: Decimal,
        total_words: int
    ) -> PaidChapter:
        """Create a paid chapter"""

        chapter = PaidChapter(
            chapter_id=f"chapter_{random.randint(1000, 9999)}",
            novel_id=novel_id,
            chapter_number=chapter_number,
            price=price,
            total_words=total_words
        )

        return chapter

    async def purchase_chapter(
        self,
        chapter_id: str,
        novel_id: str,
        reader_id: str,
        price: Decimal
    ) -> ChapterPurchase:
        """Purchase a paid chapter"""

        purchase = ChapterPurchase(
            purchase_id=f"purchase_{random.randint(1000, 9999)}",
            chapter_id=chapter_id,
            novel_id=novel_id,
            reader_id=reader_id,
            amount=price
        )

        # Calculate revenue split
        platform_fee = (price * Decimal("0.10")).quantize(Decimal("0.01"))
        purchase.platform_fee = platform_fee
        purchase.author_revenue = (price - platform_fee).quantize(Decimal("0.01"))

        # In production, would process payment
        purchase.status = PaymentStatus.COMPLETED
        purchase.completed_at = datetime.utcnow()

        return purchase

    async def check_access(
        self,
        chapter_id: str,
        reader_id: str
    ) -> bool:
        """Check if reader has access to chapter"""

        # In production, would check database
        return True


class SubscriptionManager:
    """Manage subscriptions"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_tier(
        self,
        author_id: str,
        novel_id: str,
        name: str,
        price: Decimal,
        benefits: List[str]
    ) -> SubscriptionTier:
        """Create subscription tier"""

        tier = SubscriptionTier(
            tier_id=f"tier_{random.randint(1000, 9999)}",
            author_id=author_id,
            novel_id=novel_id,
            name=name,
            price=price,
            benefits=benefits
        )

        return tier

    async def subscribe(
        self,
        tier_id: str,
        subscriber_id: str,
        author_id: str,
        novel_id: str,
        amount: Decimal
    ) -> Subscription:
        """Subscribe to tier"""

        subscription = Subscription(
            subscription_id=f"sub_{random.randint(1000, 9999)}",
            tier_id=tier_id,
            subscriber_id=subscriber_id,
            author_id=author_id,
            novel_id=novel_id,
            amount=amount
        )

        # Calculate revenue split
        platform_fee = (amount * Decimal("0.10")).quantize(Decimal("0.01"))
        subscription.platform_fee = platform_fee
        subscription.author_revenue = (amount - platform_fee).quantize(Decimal("0.01"))

        # In production, would process payment
        subscription.status = PaymentStatus.COMPLETED

        # Calculate end date
        from datetime import timedelta
        subscription.current_period_end = datetime.utcnow() + timedelta(days=30)

        return subscription

    async def check_subscription_access(
        self,
        subscriber_id: str,
        author_id: str
    ) -> Optional[Subscription]:
        """Check if user has active subscription"""

        # In production, would check database
        return None


class PatronManager:
    """Manage patron relationships"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def become_patron(
        self,
        patron_id: str,
        creator_id: str,
        monthly_amount: Decimal,
        tier_name: str = ""
    ) -> PatronSupport:
        """Become a patron"""

        support = PatronSupport(
            support_id=f"support_{random.randint(1000, 9999)}",
            patron_id=patron_id,
            creator_id=creator_id,
            monthly_amount=monthly_amount,
            tier_name=tier_name
        )

        support.status = PaymentStatus.COMPLETED
        support.last_payment_date = datetime.utcnow()

        return support


class RevenueCalculator:
    """Calculate revenue for authors"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def calculate_revenue(
        self,
        author_id: str,
        period_start: date,
        period_end: date
    ) -> Revenue:
        """Calculate revenue for period"""

        revenue = Revenue(
            revenue_id=f"revenue_{random.randint(1000, 9999)}",
            author_id=author_id,
            period_start=period_start,
            period_end=period_end
        )

        # In production, would sum from database
        revenue.tips_revenue = Decimal("100.00")
        revenue.chapters_revenue = Decimal("50.00")
        revenue.subscription_revenue = Decimal("200.00")

        revenue.gross_revenue = (
            revenue.tips_revenue +
            revenue.chapters_revenue +
            revenue.subscription_revenue
        )

        revenue.platform_fees = revenue.gross_revenue * Decimal("0.10")
        revenue.net_revenue = revenue.gross_revenue - revenue.platform_fees

        return revenue


class PayoutManager:
    """Manage payouts to authors"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.revenue_calculator = RevenueCalculator(db)

    async def calculate_payout(
        self,
        author_id: str,
        period_start: date,
        period_end: date
    ) -> Payout:
        """Calculate payout for period"""

        revenue = await self.revenue_calculator.calculate_revenue(
            author_id, period_start, period_end
        )

        payout = Payout(
            payout_id=f"payout_{random.randint(1000, 9999)}",
            author_id=author_id,
            amount=revenue.net_revenue,
            period_start=period_start,
            period_end=period_end
        )

        # Calculate processing fee
        payout.processing_fee = payout.amount * Decimal("0.02")  # 2% processing fee
        payout.net_amount = payout.amount - payout.processing_fee

        return payout

    async def process_payout(
        self,
        payout: Payout
    ) -> bool:
        """Process payout"""

        # In production, would integrate with payment processor
        payout.status = PayoutStatus.COMPLETED
        payout.processed_at = datetime.utcnow()

        return True


class MonetizationSystem:
    """Main monetization system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.tip_processor = TipProcessor(db)
        self.paid_chapter_manager = PaidChapterManager(db)
        self.subscription_manager = SubscriptionManager(db)
        self.patron_manager = PatronManager(db)
        self.revenue_calculator = RevenueCalculator(db)
        self.payout_manager = PayoutManager(db)

    async def send_tip(
        self,
        novel_id: str,
        author_id: str,
        supporter_id: str,
        amount: Decimal,
        message: str = "",
        anonymous: bool = False
    ) -> Tip:
        """Send tip to author"""

        tip = await self.tip_processor.create_tip(
            novel_id=novel_id,
            author_id=author_id,
            supporter_id=supporter_id,
            amount=amount,
            message=message,
            anonymous=anonymous
        )

        await self.tip_processor.process_tip(tip)

        return tip

    async def enable_paid_chapters(
        self,
        novel_id: str,
        chapter_number: int,
        price: Decimal,
        total_words: int
    ) -> PaidChapter:
        """Enable paid chapter"""

        return await self.paid_chapter_manager.create_paid_chapter(
            novel_id=novel_id,
            chapter_number=chapter_number,
            price=price,
            total_words=total_words
        )

    async def purchase_chapter(
        self,
        chapter_id: str,
        novel_id: str,
        reader_id: str,
        price: Decimal
    ) -> ChapterPurchase:
        """Purchase paid chapter"""

        return await self.paid_chapter_manager.purchase_chapter(
            chapter_id=chapter_id,
            novel_id=novel_id,
            reader_id=reader_id,
            price=price
        )

    async def has_chapter_access(
        self,
        chapter_id: str,
        reader_id: str
    ) -> bool:
        """Check if reader has chapter access"""

        return await self.paid_chapter_manager.check_access(
            chapter_id=chapter_id,
            reader_id=reader_id
        )

    async def create_subscription_tier(
        self,
        author_id: str,
        novel_id: str,
        name: str,
        price: Decimal,
        benefits: List[str]
    ) -> SubscriptionTier:
        """Create subscription tier"""

        return await self.subscription_manager.create_tier(
            author_id=author_id,
            novel_id=novel_id,
            name=name,
            price=price,
            benefits=benefits
        )

    async def subscribe_to_tier(
        self,
        tier_id: str,
        subscriber_id: str,
        author_id: str,
        novel_id: str
    ) -> Subscription:
        """Subscribe to tier"""

        # In production, would get tier price
        price = Decimal("4.99")

        return await self.subscription_manager.subscribe(
            tier_id=tier_id,
            subscriber_id=subscriber_id,
            author_id=author_id,
            novel_id=novel_id,
            amount=price
        )

    async def become_patron(
        self,
        patron_id: str,
        creator_id: str,
        monthly_amount: Decimal,
        tier_name: str = ""
    ) -> PatronSupport:
        """Become a patron"""

        return await self.patron_manager.become_patron(
            patron_id=patron_id,
            creator_id=creator_id,
            monthly_amount=monthly_amount,
            tier_name=tier_name
        )

    async def get_revenue(
        self,
        author_id: str,
        period_start: date,
        period_end: date
    ) -> Revenue:
        """Get revenue for period"""

        return await self.revenue_calculator.calculate_revenue(
            author_id=author_id,
            period_start=period_start,
            period_end=period_end
        )

    async def request_payout(
        self,
        author_id: str,
        period_start: date,
        period_end: date
    ) -> Payout:
        """Request payout"""

        payout = await self.payout_manager.calculate_payout(
            author_id=author_id,
            period_start=period_start,
            period_end=period_end
        )

        await self.payout_manager.process_payout(payout)

        return payout
