"""
Seeds the database with sample screening data.

Usage:
    python -m app.seed_data
    python -m app.seed_data --csv /path/to/other_data.csv --reset
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import logging
from pathlib import Path

from app.database import Base, SessionLocal, engine, init_db
from app.logging_config import configure_logging
from app.models import CustomerType, FormatPremium, Genre, Screen, Screening

configure_logging()
logger = logging.getLogger(__name__)

DEFAULT_CSV_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "sample_screenings.csv"


def _parse_row(row: dict) -> dict:
    return {
        "screening_code": row["Screening ID"].strip(),
        "show_date": dt.date.fromisoformat(row["Show Date"].strip()),
        "show_time": row["Show Time"].strip(),
        "genre_name": row["Genre"].strip(),
        "screen_name": row["Screen"].strip(),
        "film_title": row["Film Title"].strip(),
        "seat_capacity": int(row["Seat Capacity"]),
        "tickets_sold": int(row["Tickets Sold"]),
        "gross_revenue": float(row["Gross Revenue ($)"]),
        "budgeted_revenue": float(row["Budgeted Revenue ($)"]),
        "avg_ticket_price": float(row["Avg Ticket Price ($)"]),
        "customer_type": CustomerType(row["Customer Type"].strip()),
        "format_premium": FormatPremium(row["Format Premium"].strip()),
        "notes": (row.get("Notes") or "").strip() or None,
    }


def seed(csv_path: Path = DEFAULT_CSV_PATH, reset: bool = False) -> int:
    if reset:
        logger.warning("Dropping and recreating all tables (--reset)")
        Base.metadata.drop_all(bind=engine)

    init_db()
    db = SessionLocal()
    inserted = 0
    try:
        genre_cache: dict[str, Genre] = {g.name: g for g in db.query(Genre).all()}
        screen_cache: dict[str, Screen] = {s.name: s for s in db.query(Screen).all()}

        with open(csv_path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for raw_row in reader:
                if not raw_row.get("Screening ID") or raw_row["Screening ID"] == "TOTAL/AVG":
                    continue

                data = _parse_row(raw_row)

                exists = (
                    db.query(Screening)
                    .filter_by(screening_code=data["screening_code"])
                    .first()
                )
                if exists:
                    continue

                genre = genre_cache.get(data["genre_name"])
                if genre is None:
                    genre = Genre(name=data["genre_name"])
                    db.add(genre)
                    db.flush()
                    genre_cache[genre.name] = genre

                screen = screen_cache.get(data["screen_name"])
                if screen is None:
                    screen = Screen(name=data["screen_name"], seat_capacity=data["seat_capacity"])
                    db.add(screen)
                    db.flush()
                    screen_cache[screen.name] = screen

                screening = Screening(
                    screening_code=data["screening_code"],
                    show_date=data["show_date"],
                    show_time=data["show_time"],
                    genre_id=genre.id,
                    screen_id=screen.id,
                    film_title=data["film_title"],
                    seat_capacity=data["seat_capacity"],
                    tickets_sold=data["tickets_sold"],
                    gross_revenue=data["gross_revenue"],
                    budgeted_revenue=data["budgeted_revenue"],
                    avg_ticket_price=data["avg_ticket_price"],
                    customer_type=data["customer_type"],
                    format_premium=data["format_premium"],
                    notes=data["notes"],
                )
                db.add(screening)
                inserted += 1

        db.commit()
        logger.info("Seeded %d screenings from %s", inserted, csv_path)
        return inserted
    finally:
        db.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed the cinema analytics database.")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV_PATH, help="Path to CSV file")
    parser.add_argument("--reset", action="store_true", help="Drop and recreate all tables first")
    args = parser.parse_args()

    count = seed(csv_path=args.csv, reset=args.reset)
    print(f"Inserted {count} screening records.")


if __name__ == "__main__":
    main()
