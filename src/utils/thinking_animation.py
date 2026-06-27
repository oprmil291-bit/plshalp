import asyncio
from aiogram.types import Message
from typing import Awaitable, Any

async def run_with_thinking(message: Message, mode: str, async_task: Awaitable[Any]) -> Any:
    texts = {
        "text": "🤔 Анализирую ваш запрос...",
        "image": "🎨 Создаю шедевр на холсте...",
        "code": "💻 Пишу чистый рабочий код...",
        "web": "🌐 Прочесываю просторы интернета..."
    }
    emojis = {
        "text": ["🧠", "⚡", "🌌", "✨"],
        "image": ["🎨", "🖼️", "🌈", "🔮"],
        "code": ["💻", "🔧", "⚙️", "📝"],
        "web": ["🌐", "🔎", "📡", "🧭"]
    }

    text = texts.get(mode, "🤔 Думаю...")
    emoji_list = emojis.get(mode, ["🌀"])
    
    thinking_msg = await message.answer(f"{emoji_list[0]} {text}")
    task = asyncio.create_task(async_task)

    idx = 0
    while not task.done():
        try:
            await thinking_msg.edit_text(f"{emoji_list[idx % len(emoji_list)]} {text}")
            idx += 1
            await asyncio.sleep(0.8)
        except Exception:
            await asyncio.sleep(0.8)

    try:
        await thinking_msg.delete()
    except Exception:
        pass

    return await task
