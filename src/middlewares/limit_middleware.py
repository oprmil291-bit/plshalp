from aiogram import BaseMiddleware
from aiogram.types import Message
from typing import Callable, Dict, Any, Awaitable
from src.repositories.user_repository import UserRepository
from src.database import async_session
from src.config import settings

class LimitMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        if not event.text:
            return await handler(event, data)
        if event.text.startswith('/'):
            return await handler(event, data)

        async with async_session() as db:
            repo = UserRepository(db)
            allowed, remaining = await repo.check_limit(
                event.from_user.id,
                settings.FREE_DAILY_LIMIT,
                settings.PREMIUM_DAILY_LIMIT
            )
            
            if not allowed:
                await event.answer(
                    "❌ <b>Ваш дневной лимит исчерпан!</b>\n\n"
                    f"Бесплатный тариф: {settings.FREE_DAILY_LIMIT} запр/день\n"
                    "💎 Premium-тариф: безлимитный доступ\n\n"
                    "Разблокируйте безлимит командой /premium или приглашайте друзей /referral",
                    parse_mode="HTML"
                )
                return None
            
            await repo.activate_referral_if_pending(event.from_user.id)
            await repo.increment_usage(event.from_user.id)
            
        return await handler(event, data)
