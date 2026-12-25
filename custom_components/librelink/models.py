"""Normalize LibreLinkUp responses before they reach Home Assistant entities."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from math import isfinite

from homeassistant.util import dt as dt_util

from .const import GLUCOSE_TREND_MESSAGE

_TIMESTAMP_FORMAT = "%m/%d/%Y %I:%M:%S %p"
_CLOCK_SKEW = timedelta(minutes=1)


@dataclass(frozen=True)
class Measurement:
    """One glucose reading and its independently optional fields."""

    timestamp: datetime | None
    glucose: float | None
    trend: int | None
    is_high: bool | None
    is_low: bool | None

    def age(self, now: datetime) -> timedelta | None:
        """Return the reading age, allowing a small amount of clock skew."""
        if self.timestamp is None:
            return None
        age = now - self.timestamp
        return max(age, timedelta(0)) if age >= -_CLOCK_SKEW else None


@dataclass(frozen=True)
class Patient:
    """Data for a patient that can be identified in the Home Assistant registry."""

    name: str
    measurement: Measurement | None
    sensor_activation: datetime | None
    sensor_serial: str | None

    @classmethod
    def from_connection(cls, connection: dict) -> "Patient":
        """Normalize an individual connection without failing other patients."""
        names = [
            value.strip()
            for field in ("firstName", "lastName")
            if isinstance(value := connection.get(field), str)
        ]
        sensor = connection.get("sensor")
        activation = serial = None
        if isinstance(sensor, dict):
            if (seconds := _number(sensor.get("a"))) is not None and seconds > 0:
                try:
                    activation = datetime.fromtimestamp(seconds, tz=UTC)
                except (ValueError, OverflowError, OSError):
                    pass
            if isinstance(number := sensor.get("sn"), str) and number:
                product = sensor.get("pt")
                serial = f"{product} {number}" if type(product) is int else number

        data = connection.get("glucoseMeasurement")
        measurement = None
        if isinstance(data, dict):
            trend = data.get("TrendArrow")
            measurement = Measurement(
                timestamp=_timestamp(data),
                glucose=_number(data.get("ValueInMgPerDl")),
                trend=trend
                if type(trend) is int and 1 <= trend <= len(GLUCOSE_TREND_MESSAGE)
                else None,
                is_high=_boolean(data.get("isHigh")),
                is_low=_boolean(data.get("isLow")),
            )
        return cls(" ".join(filter(None, names)), measurement, activation, serial)


def _number(value: object) -> float | None:
    """Return a finite number from the API."""
    if type(value) not in (int, float):
        return None
    try:
        return float(value) if isfinite(value) else None
    except OverflowError:
        return None


def _boolean(value: object) -> bool | None:
    """Interpret only actual JSON booleans as flags."""
    return value if isinstance(value, bool) else None


def _timestamp(data: dict) -> datetime | None:
    """Prefer the sensor's UTC time, with the HA time zone for legacy local time."""
    for field in ("FactoryTimestamp", "Timestamp"):
        if not isinstance(value := data.get(field), str):
            continue
        try:
            timestamp = datetime.strptime(value, _TIMESTAMP_FORMAT)
        except ValueError:
            try:
                timestamp = dt_util.parse_datetime(value)
            except ValueError:
                continue
            if timestamp is None:
                continue
        if field == "FactoryTimestamp" and timestamp.tzinfo is None:
            return timestamp.replace(tzinfo=UTC)
        try:
            return dt_util.as_utc(timestamp)
        except OverflowError:
            continue
    return None
