from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from src.keyboards.menus import main_menu

router = Router()

@router.message(Command("start"))
async def start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        f"🌟 Привет, {message.from_user.first_name}!\n\n"
        "Добро пожаловать в <b>Arena Proxy Bot</b>. Я предоставляю стабильный, "
        "бесперебойный доступ к передовым нейросетям без VPN и дополнительных оплат.\n\n"
        "Выберите режим работы для начала генерации:",
        reply_markup=main_menu(),
        parse_mode="HTML"
    )

@router.callback_query(F.data == "back:main")
async def back_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "Выберите режим генерации:",
        reply_markup=main_menu()
    )
