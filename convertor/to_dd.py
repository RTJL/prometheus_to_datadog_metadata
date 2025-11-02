from models.dd_metadata_row import (
    DatadogMetadataRow,
    DatadogMetricType,
    DatadogMetricUnit,
)
from models.prom_metric import PrometheusMetricMetadata, PrometheusMetricType


class PrometheusToDatadogMetric:
    """
    Convert Prometheus to Datadog metric metadata
    """

    def __init__(self) -> None:
        pass

    @staticmethod
    def get_dd_name_and_type(
        promp_metric: PrometheusMetricMetadata,
        remove_promp_name_prefix: str = None,
        add_dd_name_prefix: str = None,
    ) -> tuple[str, DatadogMetricType, str, str]:
        """
        Convert the promp metric name to DD name.
        Removes any prefix from promp name if provided
        Adds in prefix to dd name if provided

        Return tuple(
            final_dd_name: Complete DD metric name
            DatadogMetricType: dd metric type
            promp_name_for_dd: Promp metric name for metric map key
            renamed_name: Renamed metric name for metric may value
        )
        """
        promp_name_for_dd = promp_metric.name

        # remove the promp name prefix
        renamed = promp_metric.name
        if remove_promp_name_prefix and renamed.startswith(remove_promp_name_prefix):
            renamed = renamed[len(remove_promp_name_prefix) :]

        # final dd name is the same as renamed
        final_dd_name = renamed

        dd_type: DatadogMetricType = None

        # rename promp name to dd name
        match promp_metric.metric_type:
            case PrometheusMetricType.COUNTER:
                dd_type = DatadogMetricType.COUNT

                if renamed.endswith("_total"):
                    # Starting in Datadog Agent v7.32.0, in adherence to the OpenMetrics specification standard,
                    #   counter names ending in _total must be specified without the _total suffix.
                    # For example, to collect promhttp_metric_handler_requests_total,
                    #   specify the metric name promhttp_metric_handler_requests.
                    # This submits to Datadog the metric name appended with .count, promhttp_metric_handler_requests.count.
                    # https://docs.datadoghq.com/integrations/openmetrics/#configuration
                    promp_name_for_dd = promp_name_for_dd[:-6]
                    renamed = renamed[:-6]
                final_dd_name = renamed + ".count"
            case PrometheusMetricType.GAUGE:
                dd_type = DatadogMetricType.GAUGE
            case PrometheusMetricType.HISTOGRAM:
                # The _count, _sum, and _bucket values of the histogram are each mapped to Datadog’s count type
                #   and include a .count, .sum, and .bucket suffix, respectively.
                # https://docs.datadoghq.com/integrations/guide/prometheus-metrics/?tab=latestversion#how-prometheusopenmetrics-metrics-map-to-datadog-metrics

                dd_type = DatadogMetricType.COUNT

                if renamed.endswith("_count"):
                    promp_name_for_dd = promp_name_for_dd[:-6]
                    renamed = renamed[:-6]
                    final_dd_name = renamed + ".count"
                elif renamed.endswith("_sum"):
                    promp_name_for_dd = promp_name_for_dd[:-4]
                    renamed = renamed[:-4]
                    final_dd_name = renamed + ".sum"
                elif renamed.endswith("_bucket"):
                    promp_name_for_dd = promp_name_for_dd[:-7]
                    renamed = renamed[:-7]
                    final_dd_name = renamed + ".bucket"
            case PrometheusMetricType.SUMMARY:
                # The _count and _sum values are mapped to Datadog’s count type
                #   and include a .count and .sum suffix in their name, respectively.
                # Quantile samples are mapped to a metric of type gauge with the .quantile suffix.
                # https://docs.datadoghq.com/integrations/guide/prometheus-metrics/?tab=latestversion#how-prometheusopenmetrics-metrics-map-to-datadog-metrics

                dd_type = DatadogMetricType.COUNT

                if renamed.endswith("_count"):
                    promp_name_for_dd = promp_name_for_dd[:-6]
                    renamed = renamed[:-6]
                    final_dd_name = renamed + ".count"
                elif renamed.endswith("_sum"):
                    promp_name_for_dd = promp_name_for_dd[:-4]
                    renamed = renamed[:-4]
                    final_dd_name = renamed + ".sum"
                elif promp_metric.is_quantile:
                    final_dd_name = renamed + ".quantile"
                    dd_type = DatadogMetricType.GAUGE

        if add_dd_name_prefix:
            final_dd_name = add_dd_name_prefix + final_dd_name

        return (
            final_dd_name.rstrip(),
            dd_type,
            promp_name_for_dd.rstrip(),
            renamed.rstrip(),
        )

    @staticmethod
    def get_dd_unit(promp_metric: PrometheusMetricMetadata) -> DatadogMetricUnit:
        if "_seconds" in promp_metric.name:
            return DatadogMetricUnit.TIME_SECOND
        elif "_milliseconds" in promp_metric.name or "_ms_" in promp_metric.name:
            return DatadogMetricUnit.TIME_MILLISECOND
        elif "_bytes" in promp_metric.name:
            return DatadogMetricUnit.BYTES_BYTE
        else:
            return None

    @staticmethod
    def promp_to_dd(
        promp_metric: PrometheusMetricMetadata,
    ) -> DatadogMetadataRow:
        """
        Convert a promp metric into a datadog metadata row
        """
        promp_name_prefix = "grafana_"
        dd_name, dd_type, promp_name_for_dd, renamed = (
            PrometheusToDatadogMetric.get_dd_name_and_type(
                promp_metric, promp_name_prefix, "grafana."
            )
        )
        dd_metric_unit = PrometheusToDatadogMetric.get_dd_unit(promp_metric)

        return DatadogMetadataRow(
            dd_name,
            dd_type,
            promp_metric.doc_string,
            promp_name_for_dd,
            renamed,
            integration="grafana",
            unit_name=dd_metric_unit
        )

    @staticmethod
    def promp_to_check_map(
        promp_metric: PrometheusMetricMetadata, remove_promp_name_prefix: str = None
    ) -> tuple[str, str]:
        prompt_name_for_dd = promp_metric.name

        # counter names ending in _total must be specified without the _total suffix
        # https://docs.datadoghq.com/integrations/openmetrics/#configuration
        should_rename_promp_metric = (
            promp_metric.metric_type == PrometheusMetricType.COUNTER
            and prompt_name_for_dd.endswith("_total")
        )
        if should_rename_promp_metric:
            prompt_name_for_dd = prompt_name_for_dd[:-6]

        renamed_name = prompt_name_for_dd
        if remove_promp_name_prefix and renamed_name.startswith(
            remove_promp_name_prefix
        ):
            renamed_name = renamed_name[len(remove_promp_name_prefix) :]

        return (prompt_name_for_dd, renamed_name)
