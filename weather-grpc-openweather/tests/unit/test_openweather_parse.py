from weather_service.openweather import parse_openweather

def test_parse_openweather_example_payload():
    payload = {
        "name": "London",
        "main": {"temp": 18.55, "humidity": 82},
        "weather": [{"description": "light rain"}],
        "wind": {"speed": 4.6},
    }
    data = parse_openweather(payload)
    assert data.city == "London"
    assert abs(data.temperature_c - 18.55) < 1e-9
    assert data.humidity_percent == 82
    assert data.description == "light rain"
    assert abs(data.wind_speed_mps - 4.6) < 1e-9
