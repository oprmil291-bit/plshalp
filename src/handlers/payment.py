from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from src.config import settings
from src.services.payment_service import PaymentService
from src.keyboards.menus import pay_menu
from aiogram.utils.keyboard import InlineKeyboardBuilder

payment_router = Router()

def pay_menu_creation(user_id: int):
    kb = InlineKeyboardBuilder()
    kb.button(text="🔥 Купить Premium", callback_data="buy_premium")
    kb.adjust(1)
    return kb.as_markup()

@payment_router.message(Command("premium"))
async def premium_info(message: Message):
    await message.answer(
        "💎 <b>Premium тарифный план</b>\n\n"
        f"• {settings.PREMIUM_DAILY_LIMIT} генераций в день\n"
        "• Мгновенный ответ без задержек\n"
        "• Безлимитный AI Веб-Поиск\n\n"
        f"💳 Стоимость подписки: <b>{settings.SUBSCRIPTION_PRICE} ₽ / месяц</b>",
        reply_markup=pay_menu_creation(message.from_user.id)
    )

@payment_router.callback_query(F.data == "buy_premium")
async def premium_buy(callback: CallbackQuery):
    url, payment_id = await PaymentService.create_payment(
        callback.from_user.id,
        amount=settings.SUBSCRIPTION_PRICE,
        description="Premium подписка"
    )
    await callback.message.edit_text(
        "💳 Для оплаты нажмите на кнопку ниже:\n\n"
        "<i>После совершения платежа нажмите кнопку проверки</i>",
        reply_markup=pay_menu(url, payment_id),
        parse_mode="HTML"
    )

@payment_router.callback_query(F.data.startswith("check_pay:"))
async def check_pay_callback(callback: CallbackQuery):
    pay_id = callback.data.split(":")[-1]
    is_paid = await PaymentService.check_payment(pay_id)
    if is_paid:
        await callback.message.edit_text(
            "🎉 Поздравляем! Ваша оплата успешно зачислена.\n"
            "💎 Premium-тариф активирован на 30 дней!"
        )
    else:
        await callback.answer("⏳ Платеж не найден или находится в обработке.", show_alert=True)
