"""Terminaldan istifadə olunan sadə Python müştəri proqramı."""

import httpx

API_BASE_URL = "http://127.0.0.1:8000"


def main():
    print("=" * 48)
    print("          ZİNYƏT WEATHER API")
    print("=" * 48)
    city = input("Şəhərin adını daxil edin (məsələn, Bakı): ").strip()
    if not city:
        print("Şəhər adı boş ola bilməz.")
        return

    try:
        response = httpx.get(
            f"{API_BASE_URL}/api/v1/weather",
            params={"city": city},
            timeout=20,
        )
        if response.status_code == 404:
            print("Bu şəhər tapılmadı. Adı başqa formada yazın.")
            return
        response.raise_for_status()
        data = response.json()
        city_info, current, today = data["city"], data["current"], data["today"]

        print("\n" + "-" * 48)
        print(f"Şəhər: {city_info['name']}, {city_info.get('country') or ''}")
        print(f"Hava: {current['condition']}")
        print(f"Temperatur: {current['temperature_c']} °C")
        print(f"Hiss edilən temperatur: {current['feels_like_c']} °C")
        print(f"Rütubət: {current['humidity_percent']} %")
        print(f"Küləyin sürəti: {current['wind_speed_kmh']} km/saat")
        print(f"Yağıntı: {current['precipitation_mm']} mm")
        print(f"Bugünkü minimum: {today['min_temperature_c']} °C")
        print(f"Bugünkü maksimum: {today['max_temperature_c']} °C")
        print(f"Yağıntı ehtimalı: {today['precipitation_probability_percent']} %")
        print(f"Günəşin çıxması: {today['sunrise']}")
        print(f"Günəşin batması: {today['sunset']}")
        print("-" * 48)

        days_text = input(
            "\nNeçə günlük proqnoz istəyirsiniz? (1-7, boş buraxsanız 3): "
        ).strip()
        days = int(days_text) if days_text else 3
        if not 1 <= days <= 7:
            print("Gün sayı 1 ilə 7 arasında olmalıdır.")
            return

        forecast_response = httpx.get(
            f"{API_BASE_URL}/api/v1/forecast",
            params={"city": city, "days": days},
            timeout=20,
        )
        forecast_response.raise_for_status()
        print(f"\n{city_info['name']} üçün {days} günlük proqnoz:")
        for day in forecast_response.json()["forecast"]:
            print(
                f"{day['date']} | {day['condition']} | "
                f"{day['min_temperature_c']}°C – {day['max_temperature_c']}°C | "
                f"Yağıntı ehtimalı: {day['precipitation_probability_percent']}%"
            )
    except ValueError:
        print("Gün sayını rəqəmlə daxil edin.")
    except httpx.ConnectError:
        print("API serverini əvvəlcə 'uvicorn main:app --reload' əmri ilə başladın.")
    except httpx.HTTPError as exc:
        print(f"Sorğu zamanı xəta baş verdi: {exc}")


if __name__ == "__main__":
    main()
