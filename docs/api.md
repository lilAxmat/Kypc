# Примеры API (курс в примерах тестовый: 500)

## POST /api/expenses
Запрос: `{"title": "Такси", "category": "Транспорт", "amount": 4, "currency": "USD"}`

Ответ 201: `{"amount":4,"amount_kzt":2000.0,"category":"Транспорт","currency":"USD","id":3,"spent_on":"2026-12-14","title":"Такси"}`

## GET /api/expenses
Запрос: `без тела`

Ответ 200: `[{"amount":2000.0,"amount_kzt":2000.0,"category":"Еда","currency":"KZT","id":1,"spent_on":"2026-12-14","title":"Обед"},{"amount":10.0,"amount_kzt":5000.0,"category":"Учёба","currency":"USD","id":2,"spent_on":"2026-12-14","title":"Книга"},{"amount":4.0,"amount_kzt":2000.0,"category":"Транспорт","currency":"USD","id":3,"spent_on":"2026-12-14","title":"Такси"}]`

## GET /api/report
Запрос: `без тела`

Ответ 200: `[{"category":"Еда","total_kzt":2000.0},{"category":"Транспорт","total_kzt":2000.0},{"category":"Учёба","total_kzt":5000.0}]`

## DELETE /api/expenses/1
Запрос: `без тела`

Ответ 204: `пусто`

## DELETE /api/expenses/999
Запрос: `без тела`

Ответ 404: `{"error":"расход не найден"}`

## POST /api/expenses
Запрос: `{"title": ""}`

Ответ 400: `{"error":"поле title обязательно"}`
