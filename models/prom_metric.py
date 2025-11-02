from dataclasses import dataclass
from enum import StrEnum


class PrometheusMetricType(StrEnum):
    """
    Prometheus metric types
    """

    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"


@dataclass(frozen=True)
class PrometheusMetricMetadata:
    """
    Represents a single prometheus metric
    """
    name: str
    doc_string: str
    metric_type: PrometheusMetricType
    is_quantile: bool = False
