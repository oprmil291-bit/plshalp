from yookassa import Configuration, Payment as YooPayment
from sqlalchemy import select
from datetime import datetime
from src.config import settings
from src.database import async_session
from src.models.payment import Payment
from src.repositories.user_repository import UserRepository
import uuid

Configuration.account_id = settings.YOOKASSA_SHOP_ID
Configuration.secret_key = settings.YOOKASSA_SECRET_KEY

class PaymentService:
    @staticmethod
    async def create_payment(user_id: int, amount: float, description: str) -> tuple[str, str]:
        idempotency_key = str(uuid.uuid4())
        payment = YooPayment.create({
            "amount": {"value": f"{amount:.2f}", "currency": "RUB"},
            "confirmation": {"type": "redirect", "return_url": settings.YOOKASSA_RETURN_URL},
            "capture": True,
            "description": description,
            "metadata": {"user_id": str(user_id)}
        }, idempotency_key)

        async with async_session() as db:
            db_pay = Payment(user_id=user_id, payment_id=payment.id, amount=amount, status="pending")
            db.add(db_pay)
            await db.commit()

        return payment.confirmation.confirmation_url, payment.id

    @staticmethod
    async def check_payment(payment_id: str) -> bool:
        async with async_session() as db:
            res = await db.execute(select(Payment).where(Payment.payment_id == payment_id))
            db_pay = res.scalar_one_or_none()
            if not db_pay or db_pay.status == "succeeded":
                return db_pay.status == "succeeded" if db_pay else False

            payment = YooPayment.find_one(payment_id)
            if payment.status == "succeeded":
                db_pay.status = "succeeded"
                db_pay.paid_at = datetime.utcnow()
                user_repo = UserRepository(db)
                await user_repo.set_premium(db_pay.user_id, True)
                await db.commit()
                return True
        return False
