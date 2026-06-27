from aiogram.fsm.state import State, StatesGroup

class GenerationStates(StatesGroup):
    waiting_for_prompt = State()
