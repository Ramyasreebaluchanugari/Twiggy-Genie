
import os
import asyncio
import json

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


MCP_URL = "http://127.0.0.1:8003/mcp"


def display_result(result):
    for item in result.content:
        if hasattr(item, "text"):
            try:
                data = json.loads(item.text)
                print(json.dumps(data, indent=2, ensure_ascii=False))
            except json.JSONDecodeError:
                print(item.text)


async def main():
    token = os.getenv("TWIGGY_TOKEN")

    if not token:
        print("ERROR: TWIGGY_TOKEN environment variable is missing.")
        print('Set it using: $env:TWIGGY_TOKEN = "YOUR_TOKEN"')
        return

    headers = {
        "Authorization": f"Bearer {token}"
    }

    print("\n================================")
    print("       TWIGGY GENIE AGENT")
    print("================================")
    print("Connecting to Twiggy MCP server...")

    try:
        async with streamablehttp_client(
            MCP_URL,
            headers=headers
        ) as (read_stream, write_stream, get_session_id):

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                await session.initialize()

                print("Connected successfully!")
                print("\nAvailable commands:")
                print("search CITY")
                print("menu RESTAURANT_ID")
                print("add DISH_ID QUANTITY")
                print("cart")
                print("preview")
                print("confirm")
                print("track ORDER_ID")
                print("cancel ORDER_ID")
                print("exit")

                pending_confirmation = None

                while True:
                    command = input("\nYou: ").strip()

                    if not command:
                        continue

                    parts = command.split()
                    action = parts[0].lower()

                    if action == "exit":
                        print("Thank you for using Twiggy Genie!")
                        break

                    try:
                        if action == "search":
                            city = " ".join(parts[1:])

                            if not city:
                                city = input("Enter city: ").strip()

                            result = await session.call_tool(
                                "search_restaurants",
                                {
                                    "city": city,
                                    "open_only": True
                                }
                            )

                        elif action == "menu":
                            if len(parts) < 2:
                                print("Usage: menu RESTAURANT_ID")
                                continue

                            result = await session.call_tool(
                                "get_menu",
                                {"restaurant_id": parts[1]}
                            )

                        elif action == "add":
                            if len(parts) != 3:
                                print("Usage: add DISH_ID QUANTITY")
                                continue

                            result = await session.call_tool(
                                "add_to_cart",
                                {
                                    "dish_id": parts[1],
                                    "quantity": int(parts[2])
                                }
                            )

                        elif action == "cart":
                            result = await session.call_tool(
                                "view_cart",
                                {}
                            )

                        elif action == "preview":
                            address = input(
                                "Delivery address (Enter for saved address): "
                            ).strip()

                            result = await session.call_tool(
                                "preview_order",
                                {
                                    "delivery_address": address,
                                    "user_confirmed_over_2000": False
                                }
                            )

                            # If order exceeds ₹2000, ask the user first.
                            if result.content:
                                data = json.loads(result.content[0].text)

                                if data.get("requires_confirmation"):
                                    print(json.dumps(
                                        data,
                                        indent=2,
                                        ensure_ascii=False
                                    ))

                                    approval = input(
                                        "Order exceeds ₹2000. "
                                        "Do you explicitly approve? (yes/no): "
                                    ).strip().lower()

                                    if approval != "yes":
                                        print("Order preview cancelled.")
                                        continue

                                    result = await session.call_tool(
                                        "preview_order",
                                        {
                                            "delivery_address": address,
                                            "user_confirmed_over_2000": True
                                        }
                                    )

                            if result.content:
                                data = json.loads(result.content[0].text)

                                if data.get("confirmation_id"):
                                    pending_confirmation = (
                                        data["confirmation_id"]
                                    )

                        elif action == "confirm":
                            if not pending_confirmation:
                                print("Please preview your order first.")
                                continue

                            approval = input(
                                "Do you confirm placing this order? (yes/no): "
                            ).strip().lower()

                            if approval != "yes":
                                print("Order not placed.")
                                pending_confirmation = None
                                continue

                            result = await session.call_tool(
                                "place_order",
                                {
                                    "confirmation_id": pending_confirmation
                                }
                            )

                            pending_confirmation = None

                        elif action == "track":
                            if len(parts) != 2:
                                print("Usage: track ORDER_ID")
                                continue

                            result = await session.call_tool(
                                "track_order",
                                {"order_id": int(parts[1])}
                            )

                        elif action == "cancel":
                            if len(parts) != 2:
                                print("Usage: cancel ORDER_ID")
                                continue

                            approval = input(
                                "Are you sure you want to cancel? (yes/no): "
                            ).strip().lower()

                            if approval != "yes":
                                print("Cancellation stopped.")
                                continue

                            result = await session.call_tool(
                                "cancel_order",
                                {"order_id": int(parts[1])}
                            )

                        else:
                            print("Unknown command. Try again.")
                            continue

                        display_result(result)

                    except (ValueError, TypeError, json.JSONDecodeError) as exc:
                        print("Invalid input:", str(exc))

                    except Exception as exc:
                        print("Tool error:", str(exc))

    except Exception as exc:
        print("\nCould not connect to MCP server:", str(exc))


if __name__ == "__main__":
    asyncio.run(main())
