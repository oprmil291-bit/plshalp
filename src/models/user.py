from datetime import datetime
from sqlalchemy import String, DateTime, BigInteger, Integer, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from src.database import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    username: Mapped[str | None] = mapped_column(String(64), nullable=True)
    full_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False)
    requests_today: Mapped[int] = mapped_column(Integer, default=0)
    last_request_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    referrer_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True, index=True)
    referral_code: Mapped[str | None] = mapped_column(String(32), unique=True, nullable=True)
    referral_bonus_limit: Mapped[int] = mapped_column(Integer, default=0)
    referred_count: Mapped[int] = mapped_column(Integer, default=0)
    activated_referrals: Mapped[int] = mapped_column(Integer, default=0)
    total_requests: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
