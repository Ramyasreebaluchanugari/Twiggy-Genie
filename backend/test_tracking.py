
import asyncio
import os

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():
    token = os.getenv("TWIGGY_TOKEN")

    async with streamablehttp_client(
        "http://127.0.0.1:8003/mcp",
        headers={"Authorization": f"Bearer {token}"}
    ) as (read_stream, write_stream, _):

        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            result = await session.call_tool(
                "track_order",
                {"order_id": 2}
            )

            for item in result.content:
                if hasattr(item, "text"):
                    print(item.text)


asyncio.run(main())
