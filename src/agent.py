import json
from typing import cast

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import TextContent
from openai import AsyncOpenAI
from openai.types.chat import ChatCompletionMessageParam

from src.env import OPENAI_API_KEY, OPENAI_URL

llm_client = AsyncOpenAI(base_url=OPENAI_URL, api_key=OPENAI_API_KEY)

MODEL_NAME = "qwen3.5:4b"


async def run_agent(user_prompt: str, verbose: bool = False):
    server_params = StdioServerParameters(
        command="uv", args=["run", "main.py", "mcp-server"]
    )

    print("Starting MCP Server and establishing connection...")

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as mcp_session:
            await mcp_session.initialize()
            mcp_tools_response = await mcp_session.list_tools()

            openai_tools = []
            for tool in mcp_tools_response.tools:
                openai_tools.append(
                    {
                        "type": "function",
                        "function": {
                            "name": tool.name,
                            "description": tool.description,
                            "parameters": tool.inputSchema,
                        },
                    }
                )

            print(f"🛠️  Loaded {len(openai_tools)} tools from MCP Server.")

            messages: list[ChatCompletionMessageParam] = [
                {
                    "role": "system",
                    "content": (
                        "You are a strict automated AIOps agent. You must execute real tools to fulfill tasks.\n\n"
                        "CRITICAL RULES:\n"
                        "1. DO NOT pretend to run commands or simulate output in markdown blocks.\n"
                        "2. If you need to search metrics, you MUST call the `discover_prometheus_metrics` tool. If you fail to find metrics, try again with a new query using common prometheus metrics names like node_cpu_total_seconds\n"
                        "3. If you need to build/deploy a dashboard, you MUST call the `deploy_grafana_dashboard` tool.\n"
                        "4. NEVER say 'I'll use the tool' or write code blocks in your thoughts. Call the tool directly.\n"
                        "5. The code passed to `deploy_grafana_dashboard` must be complete, functional Python code using `grafanalib` with a top-level `dashboard` variable.\n"
                        "6. Only write a text response to the user AFTER you have successfully called the deployment tool and received a URL.\n"
                        "7. If the script is not successfully executed, keep trying until it does. Its your job to make sure that everything is working. NEVER make the user run the script.\n"
                        "CRITICAL PYTHON SYNTAX RULES:\n"
                        "- You MUST import from `grafanalib.core`, NEVER from `grafanalib` directly.\n"
                        "- Use `TimeSeries` instead of `TimeSeriesPanel`.\n"
                        "- Example:\n"
                        "```python\n"
                        "from grafanalib.core import Dashboard, TimeSeries, Target\n"
                        "dashboard = Dashboard(\n"
                        "    title='My Dash',\n"
                        "    panels=[TimeSeries(title='Metric', targets=[Target(expr='metric_name', refId='A')])]\n"
                        ")\n"
                        "```\n"
                        "If you need more examples, you MUST call the `search_architecture_docs` tool to search for context in the vector db."
                        "Only output the final text response AFTER the deployment tool returns a success URL."
                    ),
                },
                {"role": "user", "content": user_prompt},
            ]

            print(f"\n🤖 Agent Task: {user_prompt}\n")

            while True:
                response = await llm_client.chat.completions.create(
                    model=MODEL_NAME,
                    messages=messages,
                    tools=openai_tools,
                    tool_choice="required" if len(messages) <= 2 else "auto",
                    temperature=0.1,
                )

                if verbose:
                    print(response)

                assistant_msg = response.choices[0].message
                msg_dict = assistant_msg.model_dump(exclude_none=True)

                messages.append(cast(ChatCompletionMessageParam, msg_dict))

                if not assistant_msg.tool_calls:
                    print(f"\n✅ Final Response:\n{assistant_msg.content}")
                    break

                for tool_call in assistant_msg.tool_calls:

                    if tool_call.type != "function" or not hasattr(
                        tool_call, "function"
                    ):
                        continue

                    tool_name = tool_call.function.name
                    tool_args = json.loads(tool_call.function.arguments)

                    print(f"\n⚙️  LLM is executing tool: {tool_name}")
                    print(f"   Arguments: {json.dumps(tool_args, indent=2)}")

                    try:
                        mcp_result = await mcp_session.call_tool(
                            tool_name, arguments=tool_args
                        )

                        result_text = "No text content returned."
                        if mcp_result.content:
                            first_block = mcp_result.content[0]
                            if isinstance(first_block, TextContent):
                                result_text = first_block.text
                            elif hasattr(first_block, "text"):

                                result_text = str(getattr(first_block, "text"))

                        print(f"   Result: {result_text}...")

                    except Exception as e:
                        result_text = f"Tool execution failed: {str(e)}"
                        print(f"   ❌ {result_text}")

                    messages.append(
                        cast(
                            ChatCompletionMessageParam,
                            {
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "name": tool_name,
                                "content": result_text,
                            },
                        )
                    )
