
import asyncio
import json
import time
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

MCP_URL = "http://127.0.0.1:8003/mcp"

TEST_CITIES = [
    "Bengaluru", "Mumbai", "Delhi", "Hyderabad",
    "Chennai", "Pune"
]

async def main():
    import os

    token = os.getenv("TWIGGY_TOKEN")
    if not token:
        print("Set TWIGGY_TOKEN before running.")
        return

    headers = {"Authorization": f"Bearer {token}"}
    results = []

    async with streamablehttp_client(MCP_URL, headers=headers) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()

            start = time.perf_counter()
            tools = await session.list_tools()
            tool_names = [tool.name for tool in tools.tools]

            required = [
                "search_restaurants", "get_menu", "add_to_cart",
                "view_cart", "preview_order", "place_order",
                "track_order", "cancel_order"
            ]

            for name in required:
                results.append({
                    "test": f"Tool available: {name}",
                    "passed": name in tool_names
                })

            for city in TEST_CITIES:
                try:
                    response = await session.call_tool(
                        "search_restaurants",
                        {"city": city, "open_only": True}
                    )
                    results.append({
                        "test": f"Restaurant search: {city}",
                        "passed": not response.isError
                    })
                except Exception as error:
                    results.append({
                        "test": f"Restaurant search: {city}",
                        "passed": False,
                        "error": str(error)
                    })

            elapsed = time.perf_counter() - start

    passed = sum(item["passed"] for item in results)
    total = len(results)

    report = {
        "total_tests": total,
        "passed": passed,
        "failed": total - passed,
        "success_rate_percent": round(passed / total * 100, 2),
        "latency_seconds": round(elapsed, 3),
        "results": results
    }

    with open("evaluation_results.json", "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    print(json.dumps(report, indent=2))
    print("\nEvaluation report saved to evaluation_results.json")

if __name__ == "__main__":
    asyncio.run(main())
