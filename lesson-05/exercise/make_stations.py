"""Write twelve weather stations to stations/, one file for each with a line for each day of 2025. The numbers are made up."""

import math
import random
from datetime import date, timedelta
from pathlib import Path

NAMES = "airport bridge campus dam forest harbor hill lake mill park river tower"

Path("stations").mkdir(exist_ok=True)
for name in NAMES.split():
    chance = random.Random(name)  # the same numbers in each run
    mean = chance.uniform(8, 13)
    with open(f"stations/{name}.txt", "w") as out:
        for k in range(365):
            warm = mean - 12 * math.cos(2 * math.pi * (k - 20) / 365) + chance.gauss(0, 3.5)
            print(name, date(2025, 1, 1) + timedelta(days=k), f"{warm:.1f}", file=out)
