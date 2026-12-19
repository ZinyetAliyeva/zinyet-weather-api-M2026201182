# Zinyet Weather API

**Tələbə:** Zinyət Əliyeva  
**Qrup:** M656a4  
**Mövzu:** Create Your Own API  
**Texnologiyalar:** Python, FastAPI, HTTPX

## Layihə haqqında
Bu layihə istifadəçinin daxil etdiyi şəhərə görə cari hava vəziyyətini və 1–7 günlük proqnozu qaytaran şəxsi Python API-sidir. İstifadəçi Bakı, London, İstanbul və ya başqa şəhər daxil edə bilər.

Biz öz API endpoint-lərimizi FastAPI ilə yaradırıq. Open-Meteo yalnız xarici hava məlumatı mənbəyidir: proqram şəhər koordinatlarını tapır, hava məlumatını alır, onu emal edir və öz JSON cavabı kimi təqdim edir.

## API endpoint-ləri
- `GET /` — API haqqında məlumat.
- `GET /api/v1/health` — serverin işləkliyini yoxlayır.
- `GET /api/v1/cities?q=Baku` — şəhər axtarışı.
- `GET /api/v1/weather?city=Baku` — cari hava və bugünkü göstəricilər.
- `GET /api/v1/forecast?city=London&days=5` — 1–7 günlük proqnoz.

## Necə işləyir?
1. İstifadəçi şəhər adını daxil edir.
2. FastAPI sorğunu qəbul edir.
3. Geocoding xidməti şəhərin koordinatlarını tapır.
4. Koordinatlar hava proqnozu xidmətinə göndərilir.
5. Python cavabı emal edir və hava kodlarını Azərbaycan dilində təsvirə çevirir.
6. Nəticə bizim API endpoint-imizdən JSON formatında qaytarılır.

## Quraşdırılma (Windows PowerShell)
Python 3.10 və ya daha yeni versiya tələb olunur.

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

Server başladıqdan sonra API sənədlərini açın: `http://127.0.0.1:8000/docs`

FastAPI bu interaktiv sənədləşmə səhifəsini avtomatik yaradır; layihədə ayrıca HTML yazılmayıb. Burada **Try it out** düyməsi ilə endpoint-ləri yoxlamaq olar.

## Terminal müştərisi
Server işləyərkən ikinci terminal açın:

```powershell
python client.py
```

Proqram şəhər adını soruşacaq və cari hava məlumatını, sonra isə seçilən gün sayı üzrə proqnozu göstərəcək.

## Nümunə sorğular
- `http://127.0.0.1:8000/api/v1/weather?city=Baku`
- `http://127.0.0.1:8000/api/v1/weather?city=London`
- `http://127.0.0.1:8000/api/v1/forecast?city=Istanbul&days=5`

## İstifadə olunan texnologiyalar
Python, FastAPI, HTTPX, Uvicorn, Open-Meteo Geocoding API və Open-Meteo Forecast API.

## Məlumat mənbəyi
- Geocoding: https://open-meteo.com/en/docs/geocoding-api
- Forecast: https://open-meteo.com/en/docs

API açarı tələb olunmur, lakin real hava məlumatı üçün internet bağlantısı lazımdır. Xarici xidmət əlçatan olmadıqda API xəta mesajı qaytarır. Eyni sorğular üçün nəticə 10 dəqiqə yaddaşda saxlanılır.

## Müəllim qarşısında qısa izah
“Bu layihədə Python və FastAPI vasitəsilə öz hava API-mi yaratmışam. İstifadəçi şəhər adını daxil edir. Sistem şəhərin koordinatlarını tapır, hava məlumatını əldə edir və onu JSON formatında öz API ünvanımızdan qaytarır. Məsələn, Bakı yazdıqda temperatur, rütubət, külək sürəti və hava vəziyyətini görə bilirik. Eyni API başqa şəhərlərlə də işləyir.”

## Nəticə
Layihə API-nin əsas iş prinsipini — sorğunun qəbulu, məlumatın əldə edilməsi, emalı və strukturlaşdırılmış cavabın qaytarılmasını nümayiş etdirir.