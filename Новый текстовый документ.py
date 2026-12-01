import json, urllib.request
from collections import defaultdict

URL = "https://api.npoint.io/96a1ee9452640fcfe1d0"
TRAPS = {"+74951234567", "info@bestcompany.ru"}

data = json.load(urllib.request.urlopen(URL))

merged = {}          # ключ -> склеенный клиент
dropped = 0
duplicates_merged = 0

for rec in data["records"]:
    contacts = set(rec["contacts"])
    if not contacts or contacts.issubset(TRAPS):
        dropped += 1
        continue
    # ловушки не должны склеивать разные записи
    key = tuple(sorted(contacts - TRAPS))
    if key in merged:
        duplicates_merged += 1
        old = merged[key]
        # конфликт решаем по самой свежей записи (updated_at/changed)
        base = old if old["_ts"] >= rec["updated_at"] else rec
        base["amount"] = old["amount"] + rec["amount"] + 1  # +1 за слияние
        merged[key] = {**base, "_ts": max(old["_ts"], rec["updated_at"])}
    else:
        merged[key] = {**rec, "_ts": rec["updated_at"]}

# обновление ТЗ: НЕ грузим мелочёвку (итоговая сумма < 200)
clients = [c for c in merged.values() if c["amount"] >= 200]

print("unique_clients =", len(clients))
print("duplicates_merged =", duplicates_merged)
print("records_dropped =", dropped)