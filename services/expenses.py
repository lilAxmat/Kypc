"""Бизнес-логика: проверка данных и пересчёт в тенге."""
import logging, re
from datetime import date

class ExpenseService:
    def __init__(self, repo, rates):
        self.repo, self.rates = repo, rates
    def create(self, p):
        """Проверяет расход, конвертирует и сохраняет. ValueError при ошибке ввода."""
        if not isinstance(p, dict):
            raise ValueError("ожидается JSON-объект")
        for key in ("title", "category"):
            if not isinstance(p.get(key), str) or not p[key].strip():
                raise ValueError(f"поле {key} обязательно")
        amount = p.get("amount")
        if type(amount) not in (int, float) or not 0 < amount <= 1e12:
            raise ValueError("amount должен быть положительным числом (до 1e12)")
        currency = str(p.get("currency", "KZT")).upper()
        if not re.fullmatch("[A-Z]{3}", currency):
            raise ValueError("currency: три латинские буквы")
        day = str(p.get("date") or date.today().isoformat())
        if date.fromisoformat(day).isoformat() != day:
            raise ValueError("date: формат ГГГГ-ММ-ДД")
        item = self.repo.add({"title": p["title"].strip(), "category": p["category"].strip(),
            "amount": amount, "currency": currency,
            "amount_kzt": round(amount * self.rates.to_kzt(currency), 2), "spent_on": day})
        logging.info("Добавлен расход id=%s", item["id"])
        return item
