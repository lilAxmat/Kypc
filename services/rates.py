"""Клиент внешнего сервиса курсов валют с кешем."""
import json, logging, os, time
from urllib.error import HTTPError
from urllib.request import urlopen

class RateUnavailable(Exception): pass

class RateClient:
    def __init__(self, ttl=3600, key=None):
        self.ttl, self.cache = ttl, {}
        self.key = key if key is not None else os.getenv("RATES_API_KEY", "")
    def url(self, code):
        """С ключом: платный/бесплатный тариф v6, без ключа: открытый доступ."""
        if self.key:
            return f"https://v6.exchangerate-api.com/v6/{self.key}/latest/{code}"
        return f"https://open.er-api.com/v6/latest/{code}"
    def _fetch(self, code):
        try:
            with urlopen(self.url(code), timeout=5) as r:
                return json.load(r)
        except HTTPError as e:  # сервис возвращает описание ошибки в теле
            return json.load(e)
    def to_kzt(self, code):
        """Сколько тенге стоит одна единица валюты."""
        if code == "KZT":
            return 1.0
        hit = self.cache.get(code)
        if hit and time.time() - hit[1] < self.ttl:
            return hit[0]
        try:
            data = self._fetch(code)
            err = data.get("error-type")
            if err == "unsupported-code":
                raise LookupError(code)
            if err:
                raise OSError(f"сервис вернул ошибку: {err}")
            rate = float((data.get("conversion_rates") or data["rates"])["KZT"])
        except LookupError as e:
            if e.args == (code,):
                raise ValueError(f"неизвестная валюта: {code}") from e
            raise RateUnavailable("неверный ответ сервиса курсов") from e
        except (OSError, ValueError, TypeError) as e:
            logging.error("Сервис курсов недоступен: %s", e)
            raise RateUnavailable("сервис курсов валют недоступен") from e
        self.cache[code] = (rate, time.time())
        return rate
