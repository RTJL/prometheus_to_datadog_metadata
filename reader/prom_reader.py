from models.prom_metric import PrometheusMetricMetadata, PrometheusMetricType


def get_groupings(filename: str) -> list[list[str]]:
    """
    Group the lines together. Each group starts with the line "# HELP ..."
    """
    blocks = []
    current_block = []

    with open(filename, "r") as f:
        for line in f:
            if line.startswith("# HELP "):
                if len(current_block) > 0:
                    blocks.append(current_block)
                    current_block = []
            current_block.append(line.rstrip())
        if len(current_block) > 0:
            blocks.append(current_block)

    return blocks


def get_metrics(blocks: list[list[str]]) -> set[PrometheusMetricMetadata]:
    """
    Return the parsed list of promp metrics
    """
    promp_metrics: set[PrometheusMetricMetadata] = set()

    for block in blocks:
        # print(block)
        help_line = block[0]
        type_line = block[1]

        if not (help_line.startswith("# HELP ") and type_line.startswith("# TYPE ")):
            raise ValueError("Invalid block", block)

        # extract description
        help_parts = help_line[7:].split(" ", 1)
        metric_description = ""
        if len(help_parts) == 2:
            metric_description = help_parts[1]

        # extract type
        _, metric_type = type_line[7:].split(" ", 1)
        metric_type = metric_type.rstrip()
        metric_type = PrometheusMetricType(metric_type)

        # extract metric names
        for line in block[2:]:
            metric_name_and_label, _ = line.split(" ", 1)
            index_of_label = metric_name_and_label.find("{")

            metric_name = None
            is_quantile = False

            if index_of_label != -1:
                metric_name = metric_name_and_label[:index_of_label]
                is_quantile = (
                    "quantile" in metric_name_and_label[index_of_label + 1 :]
                )
            else:
                metric_name = metric_name_and_label

            promp_metric = PrometheusMetricMetadata(
                metric_name, metric_description, metric_type, is_quantile
            )
            promp_metrics.add(promp_metric)

    return promp_metrics
