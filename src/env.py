import os

from src.utils import loadenv, validate_env_vars_or_exit

loadenv()
validate_env_vars_or_exit()

PROMETHEUS_URL = os.environ["PROMETHEUS_URL"]
GRAFANA_URL = os.environ["GRAFANA_URL"]
QDRANT_URL = os.environ["QDRANT_URL"]
OPENAI_URL = os.environ["OPENAI_URL"]
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
