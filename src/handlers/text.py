from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from src.keyboards.menus import text_models_menu
from src.handlers.states import GenerationStates
from src.utils.thinking_animation import run_with_thinking
from src.services.arena_client import ArenaClient
from src.repositories.account_repository import AccountRepository
from src.database import async_session

text_router = Router()

@text_router.callback_query(F.data == "mode:text")
async def select_text(callback: CallbackQuery, state: FSMContext):
    await state.update_data(mode="text")
    await callback.message.edit_text("💬 Выберите текстовую модель нейросети:", reply_markup=text_models_menu())

@text_router.callback_query(F.data.startswith("setmodel:text:"))
async def set_text_model(callback: CallbackQuery, state: FSMContext):
    model = callback.data.split(":")[-1]
    await state.update_data(model=model)
    await state.set_state(GenerationStates.waiting_for_prompt)
    await callback.message.edit_text(
        f"✅ Выбрана модель: <b>{model}</b>\n\nОтправьте текстовый запрос:"
    )

async def _request_arena_chat(prompt: str, model: str) -> str:
    async with async_session() as db:
        repo = AccountRepository(db)
        acc = await repo.get_available_account()
        if not acc:
            return "❌ Нет доступных сессий Arena. Повторите попытку позже."
        client = ArenaClient(acc)
        res = await client.chat(prompt, model, web_search=False)
        if res and "choices" in res:
            return res["choices"][0]["message"]["content"]
    return "❌ Ошибка сетевого соединения с Arena API."

@text_router.message(GenerationStates.waiting_for_prompt, F.text)
async def process_text_generation(message: Message, state: FSMContext):
    data = await state.get_data()
    if data.get("mode") != "text":
        return
    model = data.get("model", "claude-3.5-sonnet")
    response_text = await run_with_thinking(message, "text", _request_arena_chat(message.text, model))
    await message.answer(response_text, parse_mode="Markdown")
