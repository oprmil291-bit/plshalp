from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from src.config import settings
from src.database import async_session
from sqlalchemy import func, select
from src.models.user import User
from src.models.account import Account
from src.models.proxy import Proxy

admin_router = Router()

def is_admin(user_id: int) -> bool:
    return user_id in settings.TELEGRAM_ADMIN_IDS

@admin_router.message(Command("stats"))
async def stats_cmd(message: Message):
    if not is_admin(message.from_user.id):
        return
    async with async_session() as db:
        total_users = await db.scalar(select(func.count()).select_from(User))
        premium_users = await db.scalar(select(func.count()).select_from(User).where(User.is_premium == True))
        total_accounts = await db.scalar(select(func.count()).select_from(Account))
        working_proxies = await db.scalar(select(func.count()).select_from(Proxy).where(Proxy.is_working == True))

        await message.answer(
            "📊 <b>Административная статистика:</b>\n\n"
            f"• Всего пользователей в БД: {total_users}\n"
            f"• С Premium-статусом: {premium_users}\n"
            f"• Аккаунты в пуле Arena: {total_accounts}\n"
            f"• Рабочих прокси: {working_proxies}"
        )
