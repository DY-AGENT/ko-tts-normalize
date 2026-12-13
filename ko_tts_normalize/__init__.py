"""ko-tts-normalize: read numbers in Korean text the way people say them."""

__version__ = "0.1.0"

from .normalize import NATIVE_COUNTERS, SINO_COUNTERS, UNITS, Normalizer, normalize  # noqa: E402
from .numbers import decimal, digits, month, native, sino  # noqa: E402

__all__ = [
    "NATIVE_COUNTERS", "SINO_COUNTERS", "UNITS", "Normalizer", "normalize",
    "decimal", "digits", "month", "native", "sino", "__version__",
]
