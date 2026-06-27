from aiogram.utils.keyboard import InlineKeyboardBuilder

def main_menu():
    kb = InlineKeyboardBuilder()
    kb.button(text="💬 Текстовые нейросети", callback_data="mode:text")
    kb.button(text="🖼 Генерация картинок", callback_data="mode:image")
    kb.button(text="💻 Написание кода", callback_data="mode:code")
    kb.button(text="🌐 AI Поиск в Web", callback_data="mode:web")
    kb.button(text="💎 Подписка PREMIUM", callback_data="buy_premium")
    kb.button(text="👥 Реферальная программа", callback_data="go_ref")
    kb.adjust(2, 2, 1, 1)
    return kb.as_markup()

def text_models_menu():
    kb = InlineKeyboardBuilder()
    models = [
        ("Claude 3.5 Sonnet", "setmodel:text:claude-3.5-sonnet"),
        ("GPT-4o (OpenAI)", "setmodel:text:gpt-4o"),
        ("Gemini 1.5 Pro", "setmodel:text:gemini-1.5-pro"),
        ("Llama 3.1 405B", "setmodel:text:llama-3.1-405b"),
    ]
    for name, callback in models:
        kb.button(text=name, callback_data=callback)
    kb.button(text="← Главное меню", callback_data="back:main")
    kb.adjust(2, 2, 1)
    return kb.as_markup()

def image_models_menu():
    kb = InlineKeyboardBuilder()
    models = [
        ("Flux.1 Pro", "setmodel:image:flux-pro"),
        ("SD 3.5 Large", "setmodel:image:sd3.5-large"),
        ("DALL·E 3", "setmodel:image:dalle-3"),
        ("Midjourney v6", "setmodel:image:midjourney-v6"),
    ]
    for name, callback in models:
        kb.button(text=name, callback_data=callback)
    kb.button(text="← Главное меню", callback_data="back:main")
    kb.adjust(2, 2, 1)
    return kb.as_markup()

def referral_menu():
    kb = InlineKeyboardBuilder()
    kb.button(text="🔗 Пригласить друга", switch_inline_query="Рекомендую крутого бота!")
    kb.button(text="← Назад", callback_data="back:main")
    kb.adjust(1)
    return kb.as_markup()

def pay_menu(url: str, payment_id: str):
    kb = InlineKeyboardBuilder()
    kb.button(text="💳 Оплатить", url=url)
    kb.button(text="🔄 Проверить платеж", callback_data=f"check_pay:{payment_id}")
    kb.button(text="← Назад", callback_data="back:main")
    kb.adjust(1)
    return kb.as_markup()
