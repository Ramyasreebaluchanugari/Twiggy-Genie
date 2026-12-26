
import asyncio
import os
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():
    token = os.getenv("TWIGGY_TOKEN")
    if not token:
        print("Set TWIGGY_TOKEN first.")
        return

    async with streamablehttp_client(
        "http://127.0.0.1:8003/mcp",
        headers={"Authorization": f"Bearer {token}"}
    ) as (read_stream, write_stream, _):

        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            print("\n1. TESTING RESTAURANT SEARCH")
            result = await session.call_tool(
                "search_restaurants",
                {"city": "Bengaluru"}
            )
            for item in result.content:
                if hasattr(item, "text"):
                    print(item.text[:3000])

            print("\n2. TESTING MENU")
            result = await session.call_tool(
                "get_menu",
                {"restaurant_id": "R001"}
            )
            for item in result.content:
                if hasattr(item, "text"):
                    print(item.text[:3000])


asyncio.run(main())
