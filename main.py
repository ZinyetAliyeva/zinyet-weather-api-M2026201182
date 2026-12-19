from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query

from weather_service import CityNotFoundError, WeatherService, WeatherServiceError

weather_service = WeatherService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await weather_service.aclose()


app = FastAPI(
    title="Zinyet Weather API",
    description="Şəhər adına əsasən cari hava vəziyyətini və gündəlik proqnozu qaytaran Python API-si.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", tags=["Ümumi"])
async def home():
    return {
        "message": "Zinyet Weather API-yə xoş gəlmisiniz!",
        "documentation": "/docs",
        "available_endpoints": [
            "/api/v1/health",
            "/api/v1/cities?q=Baku",
            "/api/v1/weather?city=Baku",
            "/api/v1/forecast?city=London&days=5",
        ],
    }


@app.get("/api/v1/health", tags=["Ümumi"])
async def health_check():
    return {"status": "ok", "service": "Zinyet Weather API", "version": "1.0.0"}


@app.get("/api/v1/cities", tags=["Şəhərlər"])
async def search_cities(q: str = Query(..., min_length=2, max_length=80)):
    try:
        results = await weather_service.search_cities(q)
    except WeatherServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    if not results:
        raise HTTPException(status_code=404, detail=f"'{q}' adına uyğun şəhər tapılmadı.")
    return {"query": q, "count": len(results), "results": results}


@app.get("/api/v1/weather", tags=["Hava məlumatı"])
async def get_current_weather(city: str = Query(..., min_length=2, max_length=80)):
    try:
        return await weather_service.get_weather(city)
    except CityNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except WeatherServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.get("/api/v1/forecast", tags=["Hava proqnozu"])
async def get_weather_forecast(
    city: str = Query(..., min_length=2, max_length=80),
    days: int = Query(default=3, ge=1, le=7),
):
    try:
        return await weather_service.get_forecast(city, days)
    except CityNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except WeatherServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
