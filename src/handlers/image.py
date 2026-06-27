from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from src.keyboards.menus import image_models_menu
from src.handlers.states import GenerationStates
from src.utils.thinking_animation import run_with_thinking
from src.services.arena_client import ArenaClient
from src.repositories.account_repository import AccountRepository
from src.database import async_session

image_router = Router()

@image_router.callback_query(F.data == "mode:image")
async def select_image(callback: CallbackQuery, state: FSMContext):
    await state.update_data(mode="image")
    await callback.message.edit_text("🖼 Выберите графическую модель:", reply_markup=image_models_menu())

@image_router.callback_query(F.data.startswith("setmodel:image:"))
async def set_image_model(callback: CallbackQuery, state: FSMContext):
    model = callback.data.split(":")[-1]
    await state.update_data(model=model)
    await state.set_state(GenerationStates.waiting_for_prompt)
    await callback.message.edit_text(
        f"✅ Выбрана визуальная модель: <b>{model}</b>\n\nОпишите желаемое изображение:"
    )

async def _request_arena_image(prompt: str, model: str) -> str | None:
    async with async_session() as db:
        repo = AccountRepository(db)
        acc = await repo.get_available_account()
        if not acc:
            return None
        client = ArenaClient(acc)
        res = await client.generate_image(prompt, model)
        if res and "data" in res:
            return res["data"][0]["url"]
    return None

@image_router.message(GenerationStates.waiting_for_prompt, F.text)
async def process_image_generation(message: Message, state: FSMContext):
    data = await state.get_data()
    if data.get("mode") != "image":
        return
    model = data.get("model", "flux-pro")
    img_url = await run_with_thinking(message, "image", _request_arena_image(message.text, model))
    if img_url:
        await message.answer_photo(img_url, caption=f"🎨 Готово! Модель: {model}")
    else:
        await message.answer("❌ Произошел сбой при отрисовке изображения.")
