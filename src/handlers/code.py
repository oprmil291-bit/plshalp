from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from src.handlers.states import GenerationStates
from src.utils.thinking_animation import run_with_thinking
from src.services.arena_client import ArenaClient
from src.repositories.account_repository import AccountRepository
from src.database import async_session

code_router = Router()

@code_router.callback_query(F.data == "mode:code")
async def select_code(callback: CallbackQuery, state: FSMContext):
    await state.update_data(mode="code", model="claude-3.5-sonnet")
    await state.set_state(GenerationStates.waiting_for_prompt)
    await callback.message.edit_text(
        "💻 <b>Режим программирования (Claude-3.5)</b>\n\n"
        "Отправьте подробное техническое задание для написания кода:"
    )

async def _request_arena_code(prompt: str, model: str) -> str:
    async with async_session() as db:
        repo = AccountRepository(db)
        acc = await repo.get_available_account()
        if not acc:
            return "❌ Ошибка авторизации."
        client = ArenaClient(acc)
        system_prompt = "Ты лучший программист-архитектор. Пиши красивый структурированный код."
        res = await client.chat(f"{system_prompt}\n\nЗадание: {prompt}", model, web_search=False)
        if res and "choices" in res:
            return res["choices"][0]["message"]["content"]
    return "❌ Ошибка сетевого соединения."

@code_router.message(GenerationStates.waiting_for_prompt, F.text)
async def process_code_generation(message: Message, state: FSMContext):
    data = await state.get_data()
    if data.get("mode") != "code":
        return
    model = data.get("model", "claude-3.5-sonnet")
    response_code = await run_with_thinking(message, "code", _request_arena_code(message.text, model))
    await message.answer(response_code, parse_mode="Markdown")
