import argparse
import yaml
import pandas as pd
import numpy as np
import json
import logging
import time
import sys
import os

def load_config(config_path):
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        required_fields = ['seed', 'window', 'version']
        for field in required_fields:
            if field not in config:
                raise ValueError(f"Missing required field: {field}")
        return config
    except Exception as e:
        raise ValueError(f"Error loading config: {e}")

def load_data(input_path):
    try:
        df = pd.read_csv(input_path)
        if df.empty:
            raise ValueError("Input file is empty")
        if 'close' not in df.columns:
            raise ValueError("Missing required column: close")
        return df
    except FileNotFoundError:
        raise ValueError(f"Input file not found: {input_path}")
    except pd.errors.EmptyDataError:
        raise ValueError("Input file is empty")
    except Exception as e:
        raise ValueError(f"Error loading data: {e}")

def compute_rolling_mean(df, window):
    df['rolling_mean'] = df['close'].rolling(window=window).mean()
    return df

def generate_signal(df):
    df['signal'] = np.where(df['rolling_mean'].isna(), np.nan, np.where(df['close'] > df['rolling_mean'], 1, 0))
    return df

def compute_metrics(df, config, start_time):
    rows_processed = len(df)
    valid_signals = df['signal'].dropna()
    signal_rate = valid_signals.mean() if not valid_signals.empty else 0.0
    latency_ms = (time.time() - start_time) * 1000
    metrics = {
        "version": config['version'],
        "rows_processed": rows_processed,
        "metric": "signal_rate",
        "value": round(signal_rate, 4),
        "latency_ms": int(latency_ms),
        "seed": config['seed'],
        "status": "success"
    }
    return metrics

def main():
    parser = argparse.ArgumentParser(description='Process OHLCV data and generate signals.')
    parser.add_argument('--input', required=True, help='Path to input CSV file')
    parser.add_argument('--config', required=True, help='Path to config YAML file')
    parser.add_argument('--output', required=True, help='Path to output metrics JSON file')
    parser.add_argument('--log-file', required=True, help='Path to log file')
    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        filename=args.log_file,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    console.setFormatter(formatter)
    logging.getLogger('').addHandler(console)

    logging.info("Job started")

    start_time = time.time()

    try:
        # Load and validate config
        config = load_config(args.config)
        np.random.seed(config['seed'])
        logging.info(f"Config loaded: seed={config['seed']}, window={config['window']}, version={config['version']}")

        # Load and validate data
        df = load_data(args.input)
        logging.info(f"Data loaded: {len(df)} rows")

        # Compute rolling mean
        df = compute_rolling_mean(df, config['window'])
        logging.info("Rolling mean computed")

        # Generate signal
        df = generate_signal(df)
        logging.info("Signals generated")

        # Compute metrics
        metrics = compute_metrics(df, config, start_time)
        logging.info(f"Metrics computed: {metrics}")

        # Write metrics
        with open(args.output, 'w') as f:
            json.dump(metrics, f, indent=2)

        logging.info("Job completed successfully")

        # Print to stdout for Docker
        print(json.dumps(metrics, indent=2))

    except Exception as e:
        error_message = str(e)
        logging.error(f"Error: {error_message}")
        metrics = {
            "version": "v1",  # Default if config failed
            "status": "error",
            "error_message": error_message
        }
        try:
            with open(args.output, 'w') as f:
                json.dump(metrics, f, indent=2)
        except:
            pass
        print(json.dumps(metrics, indent=2), file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()