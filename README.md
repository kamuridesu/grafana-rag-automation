# grafana-rag-automation

Experimental Grafana dashboard automation using RAG and MCP tools.

Requirements:

- docker & docker compose
- ollama
- any GPU with at least 4GiB of VRAM (8GiB recommended)

# How to run

1. run `docker compose up -d` on the docker folder
2. run the `init-ollama-server.sh` script
3. run the ingestion script to populate the vector db with `uv run ingest.py`
4. run the main Python file with `uv run main.py agent` and wait for the agent to setup the dashboard.

# Recommended models

The best models that I've tested so far are the 4B ones like qwen3.5:4b and gemma4:e4b. <=3B and 8B aren't always reliable on my tests.
