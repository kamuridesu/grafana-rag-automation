import asyncio
import sys

from src.agent import run_agent
from src.mcp_server import mcp


def main():

    def usage():
        print(f"Usage: uv run {args[0]} [agent|mcp-server]")
        exit(1)

    args = sys.argv
    if len(args) < 2:
        usage()
    cmd = args[1]
    if cmd == "agent":
        test_prompt = "Find the metrics related to node memory usage via node exporter on prometheus, then create a Grafana dashboard visualizing it."
        asyncio.run(run_agent(test_prompt))
        return
    elif cmd == "mcp-server":
        mcp.run(transport="stdio")
        return

    usage()


if __name__ == "__main__":
    main()
