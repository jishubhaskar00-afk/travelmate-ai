from datetime import datetime, timezone
import httpx


async def fetch_weather_forecast(lat: float, lng: float) -> dict:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lng,
        "current": "temperature_2m,precipitation_probability,weather_code,wind_speed_10m",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "timezone": "Asia/Kolkata",
        "forecast_days": 5,
    }
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, params=params)
            if resp.status_code == 200:
                data = resp.json()
                return {
                    "source": "Open-Meteo Live Forecast",
                    "forecast_period": "5-day",
                    "current": data.get("current", {}),
                    "daily": data.get("daily", {}),
                }
    except httpx.HTTPError:
        pass

    return {
        "source": "Open-Meteo (Unavailable — check network)",
        "forecast_period": "5-day",
        "current": {"temperature_2m": 22.0, "precipitation_probability": 10},
        "daily": {},
    }


FALLBACK_RATES_FROM_INR = {
    "INR": 1.0,
    "USD": 0.0119,
    "EUR": 0.0110,
    "GBP": 0.0094,
    "AED": 0.0437,
    "SGD": 0.0159,
    "JPY": 1.82,
}


async def convert_currency_from_inr(amount_inr: float, target_currency: str) -> dict:
    target = target_currency.upper()
    rate = FALLBACK_RATES_FROM_INR.get(target, 1.0)
    source = "Reference Exchange Rates"
    last_updated = datetime.now(timezone.utc).isoformat()

    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get("https://open.er-api.com/v6/latest/INR")
            if resp.status_code == 200:
                payload = resp.json()
                rates = payload.get("rates", {})
                if target in rates:
                    rate = float(rates[target])
                    source = "ExchangeRate-API (open.er-api.com)"
                    last_updated = payload.get("time_last_update_utc", last_updated)
    except httpx.HTTPError:
        pass

    return {
        "amount_inr": amount_inr,
        "target_currency": target,
        "rate": rate,
        "converted_amount": round(amount_inr * rate, 2),
        "source": source,
        "last_updated": last_updated,
    }
