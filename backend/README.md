# Twiggy Genie – AI Food Ordering Assistant using MCP

## Overview
Twiggy Genie is an AI food-ordering project that allows users and AI assistants to discover restaurants, view menus, manage carts, preview orders, place orders and track deliveries using the Model Context Protocol (MCP).

## Features
- Restaurant search across six Indian cities.
- Menu retrieval with prices and dietary information.
- User signup and login with authentication tokens.
- Vegetarian, Jain, eggetarian and non-vegetarian preferences.
- Allergen and budget validation in MCP cart operations.
- Add and view cart items.
- Order preview with confirmation ID.
- Explicit confirmation before order placement.
- Order tracking and cancellation.
- Order status simulator.
- Web frontend and command-line Genie MCP client.

## Technology Stack
- Python
- FastAPI
- SQLite
- SQLAlchemy
- Model Context Protocol (MCP)
- HTML, CSS and JavaScript

## Dataset
- 120 restaurants
- 3,000 dishes
- 6 cities: Bengaluru, Mumbai, Delhi, Hyderabad, Chennai and Pune.

## MCP Tools
1. search_restaurants
2. get_menu
3. add_to_cart
4. view_cart
5. preview_order
6. place_order
7. track_order
8. cancel_order

## Run the Project

Start the backend:

```bash
python -m uvicorn backend.main:app --reload --port 8002
```

Start the MCP server:

```bash
python -m backend.mcp_server
```

Start the order simulator:

```bash
python -m backend.order_simulator
```

Start the frontend:

```bash
python -m http.server 5501
```

Open: http://localhost:5501/frontend/index.html

Run the Genie Agent:

```bash
python -m backend.genie_agent
```

## Evaluation
Preliminary evaluation:
- Total checks: 14
- Passed: 14
- Failed: 0
- Success rate: 100%
- Measured latency: 0.109 seconds

This preliminary evaluation checks MCP tool registration and restaurant searches across six cities. A full 25-intent end-to-end evaluation remains to be completed.

## Project Status
Core backend, frontend, MCP tools, cart operations, order preview, order confirmation and tracking have been tested.

## Future Improvements
- Natural-language LLM-powered ordering agent.
- Remote authenticated Streamable HTTP deployment.
- Full 25-intent evaluation suite.
- Improved allergen-data completeness.
