
import time
import logging

from backend.database import SessionLocal
from backend.models import Order


# =====================================
# ORDER LIFECYCLE SIMULATOR
# =====================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

TRANSITIONS = {
    "placed": "accepted",
    "accepted": "preparing",
    "preparing": "out_for_delivery",
    "out_for_delivery": "delivered",
}

INTERVAL_SECONDS = 20


def update_order_statuses():
    """Advance each eligible order by one lifecycle stage."""

    db = SessionLocal()

    try:
        for current_status, next_status in TRANSITIONS.items():

            orders = db.query(Order).filter(
                Order.status.ilike(current_status)
            ).all()

            for order in orders:
                order.status = next_status

                logging.info(
                    "Order #%s: %s -> %s",
                    order.id,
                    current_status.upper(),
                    next_status.upper(),
                )

        db.commit()

    except Exception:
        db.rollback()
        logging.exception("Error updating order statuses")

    finally:
        db.close()


def run_simulator():
    logging.info("Twiggy Genie order simulator started.")
    logging.info("Checking orders every %s seconds.", INTERVAL_SECONDS)

    while True:
        update_order_statuses()
        time.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    try:
        run_simulator()
    except KeyboardInterrupt:
        logging.info("Order simulator stopped.")
