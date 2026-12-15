# Учёт личных расходов с конвертацией валют
Цель: разработать многомодульное приложение для учёта расходов в тенге.
Стек: Python 3.10+, Flask, SQLite, unittest, API курсов open.er-api.com.

## Запуск
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python -m api.app
Тесты: `python -m unittest`. Настройки: переменные DB_PATH и PORT. Журнал: app.log.

## Вход и Docker
Перед запуском задайте APP_PASSWORD (логин admin или APP_USER).
Windows cmd: `set APP_PASSWORD=ваш_пароль`; PowerShell: `$env:APP_PASSWORD="ваш_пароль"`; Linux/macOS: `export APP_PASSWORD=ваш_пароль`.
Docker: задайте переменную так же и выполните `docker compose up --build`.
Все запросы без пароля получают 401 (для curl добавьте `-u admin:ваш_пароль`).

## Ключ для курсов (по желанию)
Без ключа используется открытый адрес open.er-api.com. Если он не работает (например, ошибка сертификата), получите бесплатный ключ на https://www.exchangerate-api.com и задайте RATES_API_KEY так же, как APP_PASSWORD (`set RATES_API_KEY=ваш_ключ`). Ключ в код и в Git не вставляйте.

## Модули
api (HTTP) → services (логика, курсы) → data (SQLite)

## API
| Запрос | Вход | Успех | Ошибки |
|---|---|---|---|
| POST /api/expenses | title, category, amount, currency, date | 201, расход | 400, 503 |
| GET /api/expenses | нет | 200, список | 500 |
| DELETE /api/expenses/{id} | id | 204 | 404 |
| GET /api/report | нет | 200, суммы по категориям | 500 |

Пример (bash):

    curl -X POST localhost:5000/api/expenses -H "Content-Type: application/json" -d '{"title":"Книга","category":"учёба","amount":10,"currency":"USD"}'

Ответ: `{"id":1,"title":"Книга","category":"учёба","amount":10,"currency":"USD","amount_kzt":5000.0,"spent_on":"2026-12-14"}` (курс условный).

Веб-страница: http://127.0.0.1:5000. Курсы: [Rates By Exchange Rate API](https://www.exchangerate-api.com). Документация: папка docs.
