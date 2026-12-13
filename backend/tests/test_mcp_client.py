import asyncio
from datetime import timedelta

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():

    async with streamablehttp_client(
        "http://127.0.0.1:8000/mcp"
    ) as (read, write, _):

        async with ClientSession(
            read,
            write,
            read_timeout_seconds=timedelta(minutes=5)
        ) as session:

            await session.initialize()

            print("MCP connected successfully.", flush=True)

            tools = await session.list_tools()

            print("Available tools:")

            for tool in tools.tools:
                print(tool.name)

            print("\nIndexing repository...", flush=True)

            result = await session.call_tool(
                "index_repository",
                arguments={
                    "url": "https://github.com/sohans8/career-forge-ai"
                }
            )

            print(result.content)

            if result.isError:
                return

            print("\nSearching code...", flush=True)

            search = await session.call_tool(
                "search_code",
                arguments={
                    "query": "How does the recommendation engine work?",
                    "top_k": 2
                }
            )

            print(search.content)


if __name__ == "__main__":
    asyncio.run(main())