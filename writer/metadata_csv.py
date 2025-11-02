import csv
from models.dd_metadata_row import DatadogMetadataRow


DD_METADATA_HEADER_ROW = [
    "metric_name",
    "metric_type",
    "interval",
    "unit_name",
    "per_unit_name",
    "description",
    "orientation",
    "integration",
    "short_name",
    "curated_metric",
    "sample_tags",
]


def write_dd_metadata_csv(
    dd_metadata_rows: list[DatadogMetadataRow], filename="metadata"
) -> None:
    """
    Write to DD metadata CSV file
    """
    with open(f"data/outputs/{filename}.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(DD_METADATA_HEADER_ROW)

        for metadata in dd_metadata_rows:
            unit_name = metadata.unit_name.value if metadata.unit_name else None
            row = [
                metadata.metric_name,
                metadata.metric_type,
                metadata.interval,
                unit_name,
                metadata.per_unit_name,
                metadata.description,
                metadata.orientation,
                metadata.integration,
                metadata.short_name,
                metadata.curated_metric,
                metadata.sample_tags,
            ]
            writer.writerow(row)
