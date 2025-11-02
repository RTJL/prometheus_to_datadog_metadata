# prometheus_to_datadog_metadata

This project converts Prometheus metric metadata into Datadog’s metadata CSV format.  
It is intended to help you quickly create a new Datadog integration from existing Prometheus metric definitions.

## Overview

- **Input:** Raw Prometheus metric output (as scraped from `/metrics` endpoints, e.g. `data/inputs/grafana_12_all_metrics_raw.txt`)
- **Output:** CSV file for Datadog integration page
- **Use case:** Generate Datadog metadata for Prometheus metrics

## Project Structure

```
prometheus_to_datadog_metadata/
├── convertor/
│ └── to_dd.py # Transforms Prometheus data to Datadog format
├── data/
│ ├── inputs/ # Input: Prometheus metrics dumps
│ └── outputs/ # Output: Datadog metadata CSVs
├── main.py # Script entry point
├── models/ # Data models for Prometheus/Datadog metrics
├── reader/ # Parsing Prometheus metrics
└── writer/ # Writing metadata output
```

## Usage

1. Place your Prometheus/raw metrics (from `/metrics`) into `data/inputs/`
2. Run the main script:
   ```bash
   python main.py
   ```
3. The resulting Datadog metadata file will appear as `data/outputs/metadata.csv`.

## Requirements

- Python 3.7+
- No external package requirements (standard library only)

## Example

- **Input:** `data/inputs/grafana_12_all_metrics_raw.txt`
- **Output:** `data/outputs/metadata.csv`

