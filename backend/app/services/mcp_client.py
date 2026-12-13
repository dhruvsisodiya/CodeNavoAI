import json
from datetime import timedelta

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


class MCPClient:

    def __init__(self):
        self.url = "http://127.0.0.1:8000/mcp"

    async def call_tool(self, tool_name: str, arguments: dict):

        async with streamablehttp_client(
            self.url
        ) as (read, write, _):

            async with ClientSession(
                read,
                write,
                read_timeout_seconds=timedelta(minutes=5)
            ) as session:

                await session.initialize()

                result = await session.call_tool(
                    tool_name,
                    arguments=arguments
                )

                if result.isError:
                    raise RuntimeError("MCP tool execution failed")

                for content in result.content:
                    if content.type == "text":
                        return json.loads(content.text)

                raise RuntimeError("No MCP response received")

    async def list_tools(self):

        async with streamablehttp_client(
            self.url
        ) as (read, write, _):

            async with ClientSession(read, write) as session:

                await session.initialize()

                result = await session.list_tools()

                return [
                    {
                        "name": tool.name,
                        "description": tool.description,
                        "schema": tool.inputSchema
                    }
                    for tool in result.tools
                ]