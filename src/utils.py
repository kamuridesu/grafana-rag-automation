import os
from pathlib import Path


def loadenv():
    dotenv_file = Path(".env")
    if not dotenv_file.exists():
        # No dotfile found, use system env vars
        return

    for line in dotenv_file.read_text().splitlines():
        if line.startswith("#"):
            continue
        data = line.split("=")
        if len(data) < 2:
            print("Invalid data on .env file")
            exit(1)
        key = data[0]
        value = data[1]
        if len(data) > 2:
            value = "=".join(data[1:])
        os.environ[key] = value


def validate_env_vars_or_exit():
    env_vars = [
        "PROMETHEUS_URL",
        "GRAFANA_URL",
        "QDRANT_URL",
        "OPENAI_URL",
        "OPENAI_API_KEY",
    ]

    for env in env_vars:
        if os.environ.get(env, None) is None:
            print(f"Missing env '{env}', check your environment variables.")
            exit(1)

    print("[SETUP] Environment variables set")
