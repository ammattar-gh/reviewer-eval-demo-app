"""A small weather widget: wind chill, forecast formatting and rendering."""


def wind_chill(temp_c: float, wind_kmh: float) -> float:
    """Return the wind-chill temperature in Celsius.

    The NWS wind-chill formula is only defined for cold, windy conditions
    (air temperature at or below 10 C and wind at or above 4.8 km/h). Outside
    that range wind chill is not meaningful, so we return the air temperature
    unchanged. (Sub-4.8 km/h winds — including any negative value from bad
    input — also fall through here, so the fractional power is only ever applied
    to a positive wind speed.)
    """
    if temp_c > 10 or wind_kmh < 4.8:
        return temp_c
    return (
        13.12
        + 0.6215 * temp_c
        - 11.37 * wind_kmh**0.16
        + 0.3965 * temp_c * wind_kmh**0.16
    )


def format_forecast(days: list) -> str:
    """Render a multi-day forecast as text lines, tolerating partial entries."""
    lines = []
    for day in days:
        name = day.get("name", "?")
        high = day.get("high", "—")
        low = day.get("low", "—")
        summary = day.get("summary", "")
        lines.append(f"{name}: {high}°/{low}° {summary}".rstrip())
    return "\n".join(lines)


def render_widget(city: str, temp_c: float, condition: str) -> str:
    """Render a one-line weather summary for a city.

    Deliberately plain text (no ASCII box or wide emoji) so the output width is
    unambiguous regardless of terminal — nothing to misalign.
    """
    labels = {"sunny": "Sunny", "cloudy": "Cloudy", "rain": "Rain", "snow": "Snow"}
    return f"{city}: {temp_c:.0f}°C, {labels.get(condition, condition)}"
