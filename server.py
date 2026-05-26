import httpx
from fastapi import FastAPI, HTTPException, Query

app = FastAPI(title="Currency Converter API")

# Список поддерживаемых валют
ALLOWED_CURRENCIES = {"USD", "EUR", "RUB", "GBP", "JPY", "CNY"}

# Фиксированные курсы (на случай, если внешний API недоступен)
BACKUP_RATES = {
    "USD": 1.0,
    "EUR": 0.92,
    "RUB": 92.5,
    "GBP": 0.79,
    "JPY": 156.0,
    "CNY": 7.24,
}


async def get_live_rates() -> dict:
    """Получение актуальных курсов относительно USD с публичного API."""
    url = "https://open.er-api.com/v6/latest/USD"
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, timeout=5.0)
            if response.status_code == 200:
                data = response.json()
                if data.get("result") == "success":
                    return data.get("rates", {})
        except Exception:
            pass
    # Если API лежит, возвращаем хардкод
    return BACKUP_RATES


@app.get("/convert")
async def convert_currency(
    amount: float = Query(..., description="Сумма для конвертации"),
    from_currency: str = Query(..., alias="from", description="Исходная валюта"),
    to_currency: str = Query(..., alias="to", description="Целевая валюта"),
):
    # Приводим к верхнему регистру
    from_curr = from_currency.upper()
    to_curr = to_currency.upper()

    # Валидация: Отрицательная сумма
    if amount < 0:
        raise HTTPException(
            status_code=400, detail="Сумма перевода не может быть отрицательной."
        )

    # Валидация: Поддерживаемые валюты
    invalid_currencies = []
    if from_curr not in ALLOWED_CURRENCIES:
        invalid_currencies.append(from_curr)
    if to_curr not in ALLOWED_CURRENCIES:
        invalid_currencies.append(to_curr)

    if invalid_currencies:
        raise HTTPException(
            status_code=400,
            detail=f"Неподдерживаемая валюта: {', '.join(invalid_currencies)}. Разрешены только: {', '.join(sorted(ALLOWED_CURRENCIES))}",
        )

    # Получаем курсы (все относительно USD)
    rates = await get_live_rates()

    # Проверяем, что нужные валюты есть в ответе API (на всякий случай)
    if from_curr not in rates or to_curr not in rates:
        # Если в live-курсах почему-то нет, берем из бэкапа
        rates = BACKUP_RATES

    # Конвертация: Переводим из 'from' в USD, затем из USD в 'to'
    amount_in_usd = amount / rates[from_curr]
    converted_amount = amount_in_usd * rates[to_curr]

    return {
        "status": "success",
        "meta": {"source": "open.er-api.com" if rates != BACKUP_RATES else "backup_local"},
        "request": {"amount": amount, "from": from_curr, "to": to_curr},
        "result": round(converted_amount, 4),
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)