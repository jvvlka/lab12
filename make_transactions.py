import pandas as pd
import random
from datetime import datetime, timedelta

random.seed(42)
kategorie = ["books", "music", "games", "food", "electronics"]
statusy = ["paid", "paid", "paid", "pending", "failed"]
start = datetime(2026, 5, 1, 8, 0, 0)

wiersze = []
for i in range(300):
    czas = start + timedelta(
        days=random.randint(0, 29),
        hours=random.randint(0, 12),
        minutes=random.randint(0, 59),
    )
    wiersze.append({
        "event_time": czas.strftime("%Y-%m-%d %H:%M:%S"),
        "user_id": f"u{random.randint(1, 40):03d}",
        "category": random.choice(kategorie),
        "amount": round(random.uniform(5, 500), 2),
        "status": random.choice(statusy),
    })

df = pd.DataFrame(wiersze).sort_values("event_time")
df.to_csv("data/transactions.csv", index=False)
print("Zapisano data/transactions.csv, wierszy:", len(df))
