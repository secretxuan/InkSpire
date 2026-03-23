"""
Monetization and Revenue Management System

This system provides comprehensive monetization features including
payment models, royalty management, revenue analytics, and payment processing.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class PaymentModel(str, Enum):
    """Monetization models"""
    FREEMIUM = "freemium"  # Free first N chapters, pay for rest
    PAY_PER_CHAPTER = "pay_per_chapter"  # Pay per chapter unlock
    SUBSCRIPTION = "subscription"  # Monthly subscription for access
    VOLUME_PURCHASE = "volume_purchase"  # Buy volumes/arcs
    CROWDFUNDING = "crowdfunding"  # Reader donations/funding
    AD_SUPPORTED = "ad_supported"  # Free with ads
    COMPLETE_PURCHASE = "complete_purchase"  # Buy entire novel


class PaymentStatus(str, Enum):
    """Payment transaction status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"
    CANCELLED = "cancelled"


class PaymentGateway(str, Enum):
    """Payment gateway providers"""
    STRIPE = "stripe"
    ALIPAY = "alipay"
    WECHAT_PAY = "wechat_pay"
    PAYPAL = "paypal"
    APPLE_IAP = "apple_iap"
    GOOGLE_PLAY = "google_play"


class SubscriptionTier(str, Enum):
    """Subscription tiers"""
    FREE = "free"
    BASIC = "basic"
    PREMIUM = "premium"
    VIP = "vip"


@dataclass
class PricingStrategy:
    """Pricing strategy for novel"""
    novel_id: int
    payment_model: PaymentModel
    base_price: Decimal  # Base price in CNY/USD
    currency: str = "CNY"

    # Freemium settings
    free_chapters: int = 0
    paid_chapters_price: Optional[Decimal] = None

    # Subscription settings
    monthly_price: Optional[Decimal] = None
    quarterly_price: Optional[Decimal] = None
    yearly_price: Optional[Decimal] = None

    # Volume purchase settings
    volume_prices: Dict[str, Decimal] = field(default_factory=dict)

    # Crowdfunding settings
    funding_goal: Optional[Decimal] = None
    current_funding: Optional[Decimal] = None

    # Discounts
    discount_percentage: int = 0
    discount_valid_until: Optional[datetime] = None

    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class RoyaltyRule:
    """Royalty distribution rule"""
    id: int
    novel_id: int
    user_id: int
    role: str  # author, co_author, editor, illustrator
    percentage: Decimal  # Royalty percentage
    base_amount: Optional[Decimal] = None
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PaymentTransaction:
    """Payment transaction record"""
    id: int
    novel_id: int
    user_id: int
    gateway: PaymentGateway
    amount: Decimal
    currency: str
    status: PaymentStatus
    transaction_id: str
    chapter_number: Optional[int] = None
    subscription_tier: Optional[SubscriptionTier] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


@dataclass
class ReaderDonation:
    """Reader donation/tip"""
    id: int
    novel_id: int
    donor_id: int
    amount: Decimal
    currency: str
    message: str = ""
    is_anonymous: bool = False
    status: PaymentStatus = PaymentStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class RevenueMetrics:
    """Revenue analytics metrics"""
    novel_id: int
    period_start: date
    period_end: date

    total_revenue: Decimal
    total_transactions: int
    unique_payers: int
    average_revenue_per_user: Decimal

    chapter_revenue: Dict[int, Decimal] = field(default_factory=dict)
    model_revenue: Dict[str, Decimal] = field(default_factory=dict)
    gateway_revenue: Dict[str, Decimal] = field(default_factory=dict)

    daily_revenue: Dict[date, Decimal] = field(default_factory=dict)

    # Growth metrics
    revenue_growth: Optional[Decimal] = None
    transaction_growth: Optional[Decimal] = None


@dataclass
class RoyaltyPayout:
    """Royalty payout record"""
    id: int
    novel_id: int
    user_id: int
    amount: Decimal
    currency: str
    period_start: date
    period_end: date
    status: str = "pending"  # pending, processing, completed
    transaction_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    paid_at: Optional[datetime] = None


class PricingStrategyEngine:
    """
    Manage pricing strategies

    Features:
    - Dynamic pricing based on market
    - A/B testing support
    - Discount management
    - Price optimization
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_pricing_strategy(
        self,
        novel_id: int,
        payment_model: PaymentModel,
        base_price: Decimal,
        **kwargs
    ) -> PricingStrategy:
        """
        Create pricing strategy

        Args:
            novel_id: Novel ID
            payment_model: Payment model
            base_price: Base price
            **kwargs: Additional model-specific settings

        Returns:
            Created strategy
        """
        return PricingStrategy(
            novel_id=novel_id,
            payment_model=payment_model,
            base_price=base_price,
            **kwargs
        )

    async def calculate_chapter_price(
        self,
        novel_id: int,
        chapter_number: int,
        strategy: PricingStrategy
    ) -> Decimal:
        """
        Calculate price for chapter

        Args:
            novel_id: Novel ID
            chapter_number: Chapter number
            strategy: Pricing strategy

        Returns:
            Price for chapter
        """
        # Freemium: First N chapters free
        if strategy.payment_model == PaymentModel.FREEMIUM:
            if chapter_number <= strategy.free_chapters:
                return Decimal("0.00")
            return strategy.paid_chapters_price or strategy.base_price

        # Pay per chapter
        if strategy.payment_model == PaymentModel.PAY_PER_CHAPTER:
            return strategy.base_price

        # Subscription: Included
        if strategy.payment_model == PaymentModel.SUBSCRIPTION:
            return Decimal("0.00")

        # Other models
        return strategy.base_price

    async def apply_discount(
        self,
        strategy: PricingStrategy,
        discount_percentage: int,
        valid_until: datetime
    ) -> PricingStrategy:
        """
        Apply discount to strategy

        Args:
            strategy: Pricing strategy
            discount_percentage: Discount percentage
            valid_until: Discount expiry

        Returns:
            Updated strategy
        """
        strategy.discount_percentage = discount_percentage
        strategy.discount_valid_until = valid_until
        strategy.updated_at = datetime.utcnow()
        return strategy

    async def get_final_price(
        self,
        base_price: Decimal,
        strategy: PricingStrategy
    ) -> Decimal:
        """
        Get final price with discounts

        Args:
            base_price: Base price
            strategy: Pricing strategy

        Returns:
            Final price
        """
        if strategy.discount_percentage > 0:
            if strategy.discount_valid_until and strategy.discount_valid_until > datetime.utcnow():
                discount_amount = base_price * Decimal(strategy.discount_percentage) / 100
                return base_price - discount_amount

        return base_price

    async def suggest_optimal_price(
        self,
        novel_id: int,
        genre: str,
        word_count: int,
        market_data: Dict[str, Any]
    ) -> Decimal:
        """
        Suggest optimal price based on market data

        Args:
            novel_id: Novel ID
            genre: Novel genre
            word_count: Total word count
            market_data: Market pricing data

        Returns:
            Suggested price
        """
        # Analyze market data for similar novels
        genre_prices = market_data.get("genre_prices", {})
        average_price = genre_prices.get(genre, Decimal("0.02"))  # Default 0.02 per word

        # Calculate based on word count
        suggested_price = Decimal(word_count) * average_price

        # Round to 2 decimal places
        return suggested_price.quantize(Decimal("0.01"))


class RoyaltyManager:
    """
    Manage royalty distribution

    Features:
    - Multi-party royalty splitting
    - Automatic calculation
    - Payout management
    - Tax withholding
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_royalty_rule(
        self,
        novel_id: int,
        user_id: int,
        role: str,
        percentage: Decimal
    ) -> RoyaltyRule:
        """
        Create royalty rule

        Args:
            novel_id: Novel ID
            user_id: User ID
            role: Role in novel creation
            percentage: Royalty percentage

        Returns:
            Created rule
        """
        return RoyaltyRule(
            id=0,
            novel_id=novel_id,
            user_id=user_id,
            role=role,
            percentage=percentage
        )

    async def calculate_royalties(
        self,
        novel_id: int,
        revenue: Decimal
    ) -> List[Tuple[int, Decimal]]:
        """
        Calculate royalty distribution

        Args:
            novel_id: Novel ID
            revenue: Total revenue

        Returns:
            List of (user_id, royalty_amount)
        """
        # In production, fetch royalty rules from database
        # For now, assume 100% to author
        return [(0, revenue)]

    async def create_payout(
        self,
        novel_id: int,
        user_id: int,
        amount: Decimal,
        period_start: date,
        period_end: date
    ) -> RoyaltyPayout:
        """
        Create royalty payout

        Args:
            novel_id: Novel ID
            user_id: User ID
            amount: Payout amount
            period_start: Period start
            period_end: Period end

        Returns:
            Created payout
        """
        return RoyaltyPayout(
            id=0,
            novel_id=novel_id,
            user_id=user_id,
            amount=amount,
            currency="CNY",
            period_start=period_start,
            period_end=period_end
        )

    async def get_pending_payouts(
        self,
        user_id: int
    ) -> List[RoyaltyPayout]:
        """
        Get pending payouts for user

        Args:
            user_id: User ID

        Returns:
            List of pending payouts
        """
        # In production, query database
        return []

    async def process_payout(
        self,
        payout_id: int
    ) -> bool:
        """
        Process payout

        Args:
            payout_id: Payout ID

        Returns:
            True if processed
        """
        # In production, integrate with payment gateway
        return True


class PaymentProcessor:
    """
    Process payments through multiple gateways

    Features:
    - Multi-gateway support
    - Transaction management
    - Refund processing
    - Webhook handling
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_payment(
        self,
        novel_id: int,
        user_id: int,
        amount: Decimal,
        gateway: PaymentGateway,
        chapter_number: Optional[int] = None,
        subscription_tier: Optional[SubscriptionTier] = None
    ) -> PaymentTransaction:
        """
        Create payment transaction

        Args:
            novel_id: Novel ID
            user_id: User ID
            amount: Payment amount
            gateway: Payment gateway
            chapter_number: Chapter number (if applicable)
            subscription_tier: Subscription tier (if applicable)

        Returns:
            Created transaction
        """
        import uuid

        return PaymentTransaction(
            id=0,
            novel_id=novel_id,
            user_id=user_id,
            gateway=gateway,
            amount=amount,
            currency="CNY",
            status=PaymentStatus.PENDING,
            transaction_id=str(uuid.uuid4()),
            chapter_number=chapter_number,
            subscription_tier=subscription_tier
        )

    async def process_payment(
        self,
        transaction: PaymentTransaction
    ) -> PaymentStatus:
        """
        Process payment with gateway

        Args:
            transaction: Payment transaction

        Returns:
            Payment status
        """
        # In production, integrate with actual gateway
        # For now, simulate success
        transaction.status = PaymentStatus.COMPLETED
        transaction.completed_at = datetime.utcnow()
        return transaction.status

    async def refund_payment(
        self,
        transaction_id: int,
        reason: str
    ) -> bool:
        """
        Refund payment

        Args:
            transaction_id: Transaction ID
            reason: Refund reason

        Returns:
            True if refunded
        """
        # In production, process refund with gateway
        return True

    async def handle_webhook(
        self,
        gateway: PaymentGateway,
        payload: Dict[str, Any]
    ) -> bool:
        """
        Handle payment gateway webhook

        Args:
            gateway: Payment gateway
            payload: Webhook payload

        Returns:
            True if handled
        """
        # In production, verify and process webhook
        return True


class DonationSystem:
    """
    Manage reader donations/tips

    Features:
    - One-time donations
    - Recurring donations
    - Anonymous donations
    - Goal tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_donation(
        self,
        novel_id: int,
        donor_id: int,
        amount: Decimal,
        message: str = "",
        is_anonymous: bool = False
    ) -> ReaderDonation:
        """
        Create donation

        Args:
            novel_id: Novel ID
            donor_id: Donor user ID
            amount: Donation amount
            message: Donation message
            is_anonymous: Anonymous donation

        Returns:
            Created donation
        """
        return ReaderDonation(
            id=0,
            novel_id=novel_id,
            donor_id=donor_id,
            amount=amount,
            currency="CNY",
            message=message,
            is_anonymous=is_anonymous
        )

    async def process_donation(
        self,
        donation: ReaderDonation,
        gateway: PaymentGateway
    ) -> bool:
        """
        Process donation payment

        Args:
            donation: Donation
            gateway: Payment gateway

        Returns:
            True if processed
        """
        # In production, process payment
        donation.status = PaymentStatus.COMPLETED
        return True

    async def get_novel_donations(
        self,
        novel_id: int,
        limit: int = 50
    ) -> List[ReaderDonation]:
        """
        Get donations for novel

        Args:
            novel_id: Novel ID
            limit: Max results

        Returns:
            List of donations
        """
        # In production, query database
        return []

    async def get_total_donations(
        self,
        novel_id: int
    ) -> Decimal:
        """
        Get total donations for novel

        Args:
            novel_id: Novel ID

        Returns:
            Total donation amount
        """
        # In production, sum donations
        return Decimal("0.00")


class RevenueAnalytics:
    """
    Analyze revenue and provide insights

    Features:
    - Revenue metrics
    - Trend analysis
    - Forecasts
    - Comparative analysis
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def calculate_metrics(
        self,
        novel_id: int,
        period_start: date,
        period_end: date
    ) -> RevenueMetrics:
        """
        Calculate revenue metrics

        Args:
            novel_id: Novel ID
            period_start: Period start
            period_end: Period end

        Returns:
            Revenue metrics
        """
        # In production, query database and calculate
        return RevenueMetrics(
            novel_id=novel_id,
            period_start=period_start,
            period_end=period_end,
            total_revenue=Decimal("0.00"),
            total_transactions=0,
            unique_payers=0,
            average_revenue_per_user=Decimal("0.00")
        )

    async def get_top_earning_novels(
        self,
        limit: int = 10,
        period_days: int = 30
    ) -> List[Tuple[int, Decimal]]:
        """
        Get top earning novels

        Args:
            limit: Max results
            period_days: Period in days

        Returns:
            List of (novel_id, revenue)
        """
        # In production, query and aggregate
        return []

    async def get_revenue_trends(
        self,
        novel_id: int,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get revenue trends

        Args:
            novel_id: Novel ID
            days: Number of days

        Returns:
            Trend data
        """
        # In production, analyze historical data
        return {
            "trend": "stable",
            "growth_rate": 0.0,
            "forecast": {}
        }

    async def compare_periods(
        self,
        novel_id: int,
        period1_start: date,
        period1_end: date,
        period2_start: date,
        period2_end: date
    ) -> Dict[str, Any]:
        """
        Compare revenue between two periods

        Args:
            novel_id: Novel ID
            period1_start: First period start
            period1_end: First period end
            period2_start: Second period start
            period2_end: Second period end

        Returns:
            Comparison data
        """
        # In production, calculate and compare
        return {
            "period1_revenue": Decimal("0.00"),
            "period2_revenue": Decimal("0.00"),
            "change": Decimal("0.00"),
            "change_percentage": 0.0
        }


class MonetizationSystem:
    """
    Main monetization system orchestrator

    Features:
    - Unified monetization interface
    - Payment processing
    - Royalty management
    - Revenue analytics
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.pricing = PricingStrategyEngine(db)
        self.royalties = RoyaltyManager(db)
        self.payments = PaymentProcessor(db)
        self.donations = DonationSystem(db)
        self.analytics = RevenueAnalytics(db)

    async def setup_monetization(
        self,
        novel_id: int,
        payment_model: PaymentModel,
        base_price: Decimal,
        author_id: int
    ) -> PricingStrategy:
        """
        Setup monetization for novel

        Args:
            novel_id: Novel ID
            payment_model: Payment model
            base_price: Base price
            author_id: Author user ID

        Returns:
            Created pricing strategy
        """
        # Create pricing strategy
        strategy = await self.pricing.create_pricing_strategy(
            novel_id=novel_id,
            payment_model=payment_model,
            base_price=base_price
        )

        # Create default royalty rule (100% to author)
        await self.royalties.create_royalty_rule(
            novel_id=novel_id,
            user_id=author_id,
            role="author",
            percentage=Decimal("100.00")
        )

        return strategy

    async def purchase_chapter(
        self,
        novel_id: int,
        user_id: int,
        chapter_number: int,
        gateway: PaymentGateway
    ) -> PaymentTransaction:
        """
        Purchase chapter

        Args:
            novel_id: Novel ID
            user_id: User ID
            chapter_number: Chapter number
            gateway: Payment gateway

        Returns:
            Payment transaction
        """
        # Get pricing strategy
        # In production, fetch from database

        # Calculate price
        strategy = PricingStrategy(
            novel_id=novel_id,
            payment_model=PaymentModel.PAY_PER_CHAPTER,
            base_price=Decimal("0.99")
        )

        price = await self.pricing.calculate_chapter_price(
            novel_id, chapter_number, strategy
        )

        # Create payment
        transaction = await self.payments.create_payment(
            novel_id=novel_id,
            user_id=user_id,
            amount=price,
            gateway=gateway,
            chapter_number=chapter_number
        )

        # Process payment
        await self.payments.process_payment(transaction)

        return transaction

    async def subscribe(
        self,
        novel_id: int,
        user_id: int,
        tier: SubscriptionTier,
        gateway: PaymentGateway
    ) -> PaymentTransaction:
        """
        Subscribe to novel

        Args:
            novel_id: Novel ID
            user_id: User ID
            tier: Subscription tier
            gateway: Payment gateway

        Returns:
            Payment transaction
        """
        # Determine price based on tier
        tier_prices = {
            SubscriptionTier.BASIC: Decimal("9.99"),
            SubscriptionTier.PREMIUM: Decimal("19.99"),
            SubscriptionTier.VIP: Decimal("49.99")
        }

        price = tier_prices.get(tier, Decimal("9.99"))

        # Create payment
        transaction = await self.payments.create_payment(
            novel_id=novel_id,
            user_id=user_id,
            amount=price,
            gateway=gateway,
            subscription_tier=tier
        )

        # Process payment
        await self.payments.process_payment(transaction)

        return transaction

    async def send_donation(
        self,
        novel_id: int,
        donor_id: int,
        amount: Decimal,
        message: str = "",
        is_anonymous: bool = False,
        gateway: PaymentGateway = PaymentGateway.STRIPE
    ) -> ReaderDonation:
        """
        Send donation to author

        Args:
            novel_id: Novel ID
            donor_id: Donor user ID
            amount: Donation amount
            message: Message
            is_anonymous: Anonymous donation
            gateway: Payment gateway

        Returns:
            Donation record
        """
        donation = await self.donations.create_donation(
            novel_id=novel_id,
            donor_id=donor_id,
            amount=amount,
            message=message,
            is_anonymous=is_anonymous
        )

        await self.donations.process_donation(donation, gateway)

        return donation

    async def get_author_revenue_dashboard(
        self,
        author_id: int,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get author revenue dashboard

        Args:
            author_id: Author user ID
            days: Number of days

        Returns:
            Dashboard data
        """
        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        # Get author's novels
        # In production, query database

        return {
            "total_revenue": Decimal("0.00"),
            "total_royalties": Decimal("0.00"),
            "pending_payouts": Decimal("0.00"),
            "total_transactions": 0,
            "unique_readers": 0,
            "top_novels": [],
            "daily_revenue": {},
            "revenue_by_model": {},
            "revenue_by_gateway": {}
        }

    async def process_monthly_royalties(
        self,
        novel_id: int,
        year: int,
        month: int
    ) -> List[RoyaltyPayout]:
        """
        Process monthly royalty payouts

        Args:
            novel_id: Novel ID
            year: Year
            month: Month

        Returns:
            List of created payouts
        """
        # Calculate month dates
        import calendar
        last_day = calendar.monthrange(year, month)[1]
        period_start = date(year, month, 1)
        period_end = date(year, month, last_day)

        # Get metrics
        metrics = await self.analytics.calculate_metrics(
            novel_id, period_start, period_end
        )

        # Calculate royalties
        royalty_distribution = await self.royalties.calculate_royalties(
            novel_id, metrics.total_revenue
        )

        # Create payouts
        payouts = []
        for user_id, amount in royalty_distribution:
            if amount > 0:
                payout = await self.royalties.create_payout(
                    novel_id=novel_id,
                    user_id=user_id,
                    amount=amount,
                    period_start=period_start,
                    period_end=period_end
                )
                payouts.append(payout)

        return payouts

    async def get_revenue_report(
        self,
        novel_id: int,
        period_start: date,
        period_end: date
    ) -> Dict[str, Any]:
        """
        Get comprehensive revenue report

        Args:
            novel_id: Novel ID
            period_start: Report start
            period_end: Report end

        Returns:
            Revenue report
        """
        metrics = await self.analytics.calculate_metrics(
            novel_id, period_start, period_end
        )

        trends = await self.analytics.get_revenue_trends(
            novel_id,
            days=(period_end - period_start).days
        )

        return {
            "metrics": metrics,
            "trends": trends,
            "top_chapters": metrics.chapter_revenue,
            "model_performance": metrics.model_revenue,
            "gateway_performance": metrics.gateway_revenue
        }
