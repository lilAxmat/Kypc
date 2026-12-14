# Интерфейсы модулей
| Модуль и метод | Вход | Выход | Ошибки |
|---|---|---|---|
| api: HTTP /api/... | JSON | JSON, 201/200/204 | 400, 404, 503 |
| services: ExpenseService.create(p) | dict | dict расхода | ValueError, RateUnavailable |
| services: RateClient.to_kzt(code) | код валюты | float | ValueError, RateUnavailable |
| data: add(item) / all() | dict / нет | dict / list | sqlite3.Error |
| data: delete(i) / totals() | int / нет | bool / list | sqlite3.Error |
