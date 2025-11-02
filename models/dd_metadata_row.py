from dataclasses import dataclass
from enum import StrEnum
from typing import Optional


class DatadogMetricUnit(StrEnum):
    """
    Datadog metric units
    docs.datadoghq.com/metrics/units/
    """

    # TIME	nanosecond (ns) / microsecond (μs) / millisecond (ms) / second (s) / minute (min) / hour (hr) / day / week (wk)
    TIME_MILLISECOND = "millisecond"
    TIME_SECOND = "second"

    # BYTES	bit / byte (b) / kibibyte(KiB) / mebibyte (MiB) / gibibyte (GB) / tebibyte (TiB) / pebibyte (PiB) / exbibyte (EiB)
    BYTES_BYTE = "byte"


class DatadogMetricType(StrEnum):
    """
    Datadog metric types
    """

    COUNT = "count"
    GAUGE = "gauge"


@dataclass(frozen=True)
class DatadogMetadataRow:
    """
    Represents a single line in the Datadog integration metadata CSV file
    """

    metric_name: str
    metric_type: str
    description: str
    promp_name_for_dd: str
    renamed_for_dd: str
    interval: Optional[str] = None
    unit_name: Optional[DatadogMetricUnit] = None
    per_unit_name: Optional[str] = None
    orientation: Optional[str] = None
    integration: Optional[str] = None
    short_name: Optional[str] = None
    curated_metric: Optional[str] = None
    sample_tags: Optional[str] = None
