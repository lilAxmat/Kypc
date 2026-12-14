"""Клиент внешнего сервиса курсов валют с кешем."""
import json, logging, time
from urllib.request import urlopen

class RateUnavailable(Exception): pass

class RateClient:
    def __init__(self, ttl=3600):
        self.ttl, self.cache = ttl, {}
    def _fetch(self, code):
        with urlopen(f"https://open.er-api.com/v6/latest/{code}", timeout=5) as r:
            return json.load(r)
    def to_kzt(self, code):
        """Сколько тенге стоит одна единица валюты."""
        if code == "KZT":
            return 1.0
        hit = self.cache.get(code)
        if hit and time.time() - hit[1] < self.ttl:
            return hit[0]
        try:
            data = self._fetch(code)
            if data.get("error-type") == "unsupported-code":
                raise LookupError(code)
            rate = float(data["rates"]["KZT"])
        except LookupError as e:
            if e.args == (code,):
                raise ValueError(f"неизвестная валюта: {code}") from e
            raise RateUnavailable("неверный ответ сервиса курсов") from e
        except (OSError, ValueError, TypeError) as e:
            logging.error("Сервис курсов недоступен: %s", e)
            raise RateUnavailable("сервис курсов валют недоступен") from e
        self.cache[code] = (rate, time.time())
        return rate
