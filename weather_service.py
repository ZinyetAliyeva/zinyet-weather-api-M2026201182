from datetime import datetime, timezone
import time
from typing import Any

import httpx

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
CACHE_TTL_SECONDS = 600

CITY_ALIASES = {
    "bakı": "Baku", "baki": "Baku",
    "gəncə": "Ganja", "gence": "Ganja",
    "sumqayıt": "Sumqayit", "sumqayit": "Sumqayit",
    "şəki": "Sheki", "seki": "Sheki",
    "lənkəran": "Lankaran", "lenkeran": "Lankaran",
    "naxçıvan": "Nakhchivan", "naxcivan": "Nakhchivan",
}

WEATHER_CODES = {
    0: "Açıq və günəşli", 1: "Əsasən açıq", 2: "Az buludlu", 3: "Buludlu",
    45: "Dumanlı", 48: "Qırovlu duman",
    51: "Zəif çiskin", 53: "Orta çiskin", 55: "Güclü çiskin",
    56: "Zəif donan çiskin", 57: "Güclü donan çiskin",
    61: "Zəif yağış", 63: "Orta yağış", 65: "Güclü yağış",
    66: "Zəif donan yağış", 67: "Güclü donan yağış",
    71: "Zəif qar", 73: "Orta qar", 75: "Güclü qar", 77: "Qar dənəcikləri",
    80: "Zəif yağış leysanı", 81: "Orta yağış leysanı", 82: "Güclü yağış leysanı",
    85: "Zəif qar leysanı", 86: "Güclü qar leysanı",
    95: "Tufan", 96: "Dolu ilə tufan", 99: "Güclü dolu ilə tufan",
}


class WeatherServiceError(Exception):
    """Xarici hava məlumatı xidmətində ümumi xəta."""


class CityNotFoundError(WeatherServiceError):
    """Şəhər tapılmadıqda yaranan xəta."""


def describe_weather(code: Any) -> str:
    if code is None:
        return "Məlumat yoxdur"
    try:
        return WEATHER_CODES.get(int(code), "Naməlum hava vəziyyəti")
    except (TypeError, ValueError):
        return "Naməlum hava vəziyyəti"


class WeatherService:
    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=httpx.Timeout(15.0),
            headers={"User-Agent": "ZinyetWeatherAPI/1.0"},
        )
        self.cache: dict[str, tuple[float, dict[str, Any]]] = {}

    async def aclose(self):
        await self.client.aclose()

    async def _get_json(self, url: str, params: dict[str, Any]) -> dict[str, Any]:
        try:
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except httpx.TimeoutException as exc:
            raise WeatherServiceError("Məlumat mənbəyindən cavab gecikdi.") from exc
        except httpx.HTTPStatusError as exc:
            raise WeatherServiceError("Xarici hava xidməti sorğunu qəbul etmədi.") from exc
        except httpx.RequestError as exc:
            raise WeatherServiceError("İnternet bağlantısını yoxlayın.") from exc
        except ValueError as exc:
            raise WeatherServiceError("Düzgün JSON cavabı alınmadı.") from exc

    def _get_cached(self, key: str):
        item = self.cache.get(key)
        if item and time.monotonic() - item[0] < CACHE_TTL_SECONDS:
            return item[1]
        return None

    def _save_cache(self, key: str, value: dict[str, Any]):
        self.cache[key] = (time.monotonic(), value)

    async def search_cities(self, query: str) -> list[dict[str, Any]]:
        cleaned = query.strip()
        api_query = CITY_ALIASES.get(cleaned.casefold(), cleaned)
        data = await self._get_json(GEOCODING_URL, {
            "name": api_query, "count": 5, "language": "en", "format": "json"
        })
        return [{
            "name": p.get("name"), "country": p.get("country"),
            "country_code": p.get("country_code"), "region": p.get("admin1"),
            "latitude": p.get("latitude"), "longitude": p.get("longitude"),
            "timezone": p.get("timezone"),
        } for p in data.get("results", [])]

    async def _resolve_city(self, city: str) -> dict[str, Any]:
        results = await self.search_cities(city)
        if not results:
            raise CityNotFoundError(f"'{city}' şəhəri tapılmadı.")
        cleaned = city.strip()
        wanted = CITY_ALIASES.get(cleaned.casefold(), cleaned).casefold()
        return next(
            (p for p in results if (p.get("name") or "").casefold() == wanted),
            results[0],
        )

    async def _get_forecast_data(self, location: dict[str, Any], days: int):
        return await self._get_json(FORECAST_URL, {
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "current": (
                "temperature_2m,relative_humidity_2m,apparent_temperature,"
                "is_day,precipitation,weather_code,wind_speed_10m"
            ),
            "daily": (
                "weather_code,temperature_2m_max,temperature_2m_min,"
                "precipitation_probability_max,sunrise,sunset"
            ),
            "timezone": "auto",
            "forecast_days": days,
        })

    @staticmethod
    def _city_details(location: dict[str, Any], data: dict[str, Any]):
        return {
            "name": location.get("name"), "region": location.get("region"),
            "country": location.get("country"),
            "country_code": location.get("country_code"),
            "latitude": location.get("latitude"),
            "longitude": location.get("longitude"),
            "timezone": data.get("timezone") or location.get("timezone"),
        }

    @staticmethod
    def _daily_value(daily: dict[str, Any], key: str, index: int = 0):
        values = daily.get(key) or []
        return values[index] if len(values) > index else None

    def _build_day(self, daily: dict[str, Any], index: int):
        code = self._daily_value(daily, "weather_code", index)
        return {
            "date": self._daily_value(daily, "time", index),
            "condition": describe_weather(code),
            "weather_code": code,
            "min_temperature_c": self._daily_value(daily, "temperature_2m_min", index),
            "max_temperature_c": self._daily_value(daily, "temperature_2m_max", index),
            "precipitation_probability_percent": self._daily_value(
                daily, "precipitation_probability_max", index
            ),
            "sunrise": self._daily_value(daily, "sunrise", index),
            "sunset": self._daily_value(daily, "sunset", index),
        }

    async def get_weather(self, city: str):
        key = f"current:{city.strip().casefold()}"
        cached = self._get_cached(key)
        if cached:
            return cached
        location = await self._resolve_city(city)
        data = await self._get_forecast_data(location, days=1)
        current, daily = data.get("current", {}), data.get("daily", {})
        code = current.get("weather_code")
        result = {
            "service": "Zinyet Weather API",
            "city": self._city_details(location, data),
            "current": {
                "updated_at": current.get("time"),
                "condition": describe_weather(code), "weather_code": code,
                "temperature_c": current.get("temperature_2m"),
                "feels_like_c": current.get("apparent_temperature"),
                "humidity_percent": current.get("relative_humidity_2m"),
                "wind_speed_kmh": current.get("wind_speed_10m"),
                "precipitation_mm": current.get("precipitation"),
                "is_day": current.get("is_day") == 1,
            },
            "today": self._build_day(daily, 0),
            "data_source": "Open-Meteo",
            "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        self._save_cache(key, result)
        return result

    async def get_forecast(self, city: str, days: int = 3):
        key = f"forecast:{city.strip().casefold()}:{days}"
        cached = self._get_cached(key)
        if cached:
            return cached
        location = await self._resolve_city(city)
        data = await self._get_forecast_data(location, days=days)
        daily = data.get("daily", {})
        forecast = [
            self._build_day(daily, i)
            for i in range(len(daily.get("time", [])))
        ]
        result = {
            "service": "Zinyet Weather API",
            "city": self._city_details(location, data),
            "forecast_days": len(forecast),
            "forecast": forecast,
            "data_source": "Open-Meteo",
            "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        self._save_cache(key, result)
        return result
