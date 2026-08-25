import random

def backoff_delay(retry_number: int, initial: float, maximum: float, jitter: bool, rng: random.Random | None = None) -> float:
    delay = min(initial * (2 ** (retry_number - 1)), maximum)
    if jitter:
        delay *= (rng or random).uniform(0.8, 1.2)
    return round(delay, 4)
