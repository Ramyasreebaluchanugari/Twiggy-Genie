
import asyncio
import os

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():
    token = os.getenv("TWIGGY_TOKEN")

    if not token:
        print("Set TWIGGY_TOKEN first.")
        return

    url = "http://127.0.0.1:8003/mcp"

    async with streamablehttp_client(
        url,
        headers={"Authorization": f"Bearer {token}"}
    ) as (read_stream, write_stream, _):

        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            print("\n1. ADDING DISH TO CART")
            result = await session.call_tool(
                "add_to_cart",
                {"dish_id": "D0003", "quantity": 1}
            )
            for item in result.content:
                if hasattr(item, "text"):
                    print(item.text)

            print("\n2. VIEWING CART")
            result = await session.call_tool("view_cart", {})
            for item in result.content:
                if hasattr(item, "text"):
                    print(item.text)

            print("\n3. PREVIEWING ORDER")
            result = await session.call_tool(
                "preview_order",
                {
                    "delivery_address": "Test Address, Bengaluru"
                }
            )
            for item in result.content:
                if hasattr(item, "text"):
                    print(item.text)


asyncio.run(main())
