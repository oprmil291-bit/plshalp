import random
from fake_useragent import UserAgent

ua = UserAgent()

def get_random_user_agent() -> str:
    return ua.random

def get_random_delay(min_d: float, max_d: float) -> float:
    return random.uniform(min_d, max_d)
