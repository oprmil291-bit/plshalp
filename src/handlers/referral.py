from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.utils.deep_linking import create_start_link, decode_payload
from src.database import async_session
from src.repositories.user_repository import UserRepository
from src.keyboards.menus import referral_menu

referral_router = Router()

@referral_router.message(Command("referral"))
@referral_router.callback_query(F.data == "go_ref")
async def ref_handler(event: Message | CallbackQuery):
    message = event if isinstance(event, Message) else event.message
    async with async_session() as db:
        repo = UserRepository(db)
        user = await repo.get_or_create(event.from_user.id)
        if not user.referral_code:
            user.referral_code = await repo.generate_referral_code(event.from_user.id)
        
        ref_link = await create_start_link(message.bot, user.referral_code, encode=True)
        
        text = (
            "👥 <b>Реферальная система</b>\n\n"
            "Получайте дополнительные бонусные лимиты!\n"
            "За каждого приглашенного друга, начавшего пользоваться ботом, вы получаете "
            "<b>+10 постоянных ежедневных запросов</b> (вплоть до +100 к лимиту ежедневно).\n\n"
            f"🔗 Ваша реферальная ссылка:\n<code>{ref_link}</code>\n\n"
            f"📊 Ваша статистика:\n"
            f"• Приглашено друзей: <b>{user.referred_count}</b>\n"
            f"• Активировано бонусов: <b>+{user.referral_bonus_limit} лимитов/день</b>"
        )
        if isinstance(event, Message):
            await message.answer(text, reply_markup=referral_menu())
        else:
            await event.message.edit_text(text, reply_markup=referral_menu())

async def process_referral_joining(message: Message, arg: str):
    try:
        payload = decode_payload(arg)
        if payload.startswith("ref_"):
            referrer_id = int(payload.replace("ref_", ""))
            async with async_session() as db:
                repo = UserRepository(db)
                await repo.set_referrer(message.from_user.id, referrer_id)
    except Exception:
        pass
