from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from src.handlers.states import GenerationStates
from src.utils.thinking_animation import run_with_thinking
from src.services.arena_client import ArenaClient
from src.repositories.account_repository import AccountRepository
from src.database import async_session

web_router = Router()

@web_router.callback_query(F.data == "mode:web")
async def select_web(callback: CallbackQuery, state: FSMContext):
    await state.update_data(mode="web", model="gpt-4o")
    await state.set_state(GenerationStates.waiting_for_prompt)
    await callback.message.edit_text(
        "🌐 <b>Режим AI Поиска (GPT-4o + Поиск в реальном времени)</b>\n\n"
        "Задайте ваш вопрос, для ответа на который требуется доступ в Интернет:"
    )

async def _request_arena_web(prompt: str, model: str) -> str:
    async with async_session() as db:
        repo = AccountRepository(db)
        acc = await repo.get_available_account()
        if not acc:
            return "❌ Ошибка сессии. Повторите позже."
        client = ArenaClient(acc)
        res = await client.chat(prompt, model, web_search=True)
        if res and "choices" in res:
            return res["choices"][0]["message"]["content"]
    return "❌ Ошибка парсинга веб-поиска."

@web_router.message(GenerationStates.waiting_for_prompt, F.text)
async def process_web_generation(message: Message, state: FSMContext):
    data = await state.get_data()
    if data.get("mode") != "web":
        return
    model = data.get("model", "gpt-4o")
    response_web = await run_with_thinking(message, "web", _request_arena_web(message.text, model))
    await message.answer(response_web, parse_mode="Markdown")
