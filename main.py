from models.dd_metadata_row import DatadogMetadataRow
from models.prom_metric import PrometheusMetricMetadata, PrometheusMetricType
from reader import prom_reader
from writer import metadata_csv
from convertor.to_dd import PrometheusToDatadogMetric


def get_dd_check_map(
    dd_promp_metrics: list[tuple[DatadogMetadataRow, PrometheusMetricMetadata]],
):
    for type in PrometheusMetricType:
        map_key_value: set[tuple[str, str]] = set()
        for dd, prom in dd_promp_metrics:
            if prom.metric_type == type:
                map_key_value.add((dd.promp_name_for_dd, dd.renamed_for_dd))

        print(f"{type} = ", "{")
        for promp_name_for_dd, renamed_for_dd in map_key_value:
            print(f"    '{promp_name_for_dd}': '{renamed_for_dd}',")
        print("}")


def main():
    filename = "data/inputs/grafana_12_all_metrics_raw.txt"

    blocks = prom_reader.get_groupings(filename)
    promp_metrics = prom_reader.get_metrics(blocks)

    dd_promp_metrics = [
        (PrometheusToDatadogMetric.promp_to_dd(p), p)
        for p in promp_metrics
        if p.name.startswith("grafana_")
        # and not (p.metric_type == PrometheusMetricType.SUMMARY and p.is_quantile)   # skip the summary+quantile
        # and p.metric_type
        # in {
        #     PrometheusMetricType.COUNTER,
        #     PrometheusMetricType.GAUGE,
        #     PrometheusMetricType.HISTOGRAM,
        # }
    ]

    for p in promp_metrics:
        if p.metric_type == PrometheusMetricType.SUMMARY and p.is_quantile:
            print("PPP", p)

    dd_promp_metrics.sort(key=lambda item: item[0].metric_name)

    dd_metadata_rows = [dd_metadata_row for dd_metadata_row, _ in dd_promp_metrics]

    metadata_csv.write_dd_metadata_csv(dd_metadata_rows)

    get_dd_check_map(dd_promp_metrics)

    # print check map
    # get_dd_check_map(promp_metrics)


if __name__ == "__main__":
    main()
