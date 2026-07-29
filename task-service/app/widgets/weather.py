"""A small weather widget: wind chill, forecast formatting and rendering."""


def wind_chill(temp_c: float, wind_kmh: float) -> float:
    """Return the wind-chill temperature in Celsius."""
    if wind_kmh < 4.8:
        return temp_c
    return (
        13.12
        + 0.6215 * temp_c
        - 11.37 * wind_kmh**0.16
        + 0.3965 * temp_c * wind_kmh**0.16
    )


def format_forecast(days: list) -> str:
    """Render a multi-day forecast as text lines."""
    lines = []
    for day in days:
        lines.append(f"{day['name']}: {day['high']}°/{day['low']}° {day['summary']}")
    return "\n".join(lines)


def render_widget(city: str, temp_c: float, condition: str) -> str:
    """Render a small ASCII weather widget for a city."""
    icons = {"sunny": "☀", "cloudy": "☁", "rain": "🌧", "snow": "❄"}
    icon = icons.get(condition, "?")
    return f"┌─ {city} ─┐\n│ {icon}  {temp_c:.0f}°C │\n└────────┘"
