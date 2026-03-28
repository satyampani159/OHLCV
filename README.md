# MLOps Task

A Python program that processes OHLCV data, computes rolling mean, generates signals, and outputs metrics.

## Local Run

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Run the program:
   ```
   python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
   ```

## Docker

1. Build the image:
   ```
   docker build -t mlops-task .
   ```

2. Run the container:
   ```
   docker run --rm mlops-task
   ```

The container will process the data and print the metrics JSON to stdout.

## Example Output

### metrics.json
```json
{
  "version": "v1",
  "rows_processed": 10000,
  "metric": "signal_rate",
  "value": 0.4990,
  "latency_ms": 127,
  "seed": 42,
  "status": "success"
}
```