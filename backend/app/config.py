"""
Application configuration.

Settings are loaded from environment variables where available, falling
back to sensible defaults for local development. Centralising configuration
here keeps the rest of the codebase free of magic strings and numbers.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    app_name: str = "Cinema Box Office Analytics API"
    api_prefix: str = "/api/v1"
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./cinema.db")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # --- Business rules extracted from the original spreadsheet ---
    # Concession revenue is estimated as a fixed percentage of box-office
    # (ticket) revenue. Source: Executive_Summary sheet, cell F11
    # ("F&B POS – 28% of ticket rev").
    concession_revenue_ratio: float = float(
        os.getenv("CONCESSION_REVENUE_RATIO", "0.28")
    )

    # Default scenario-model assumptions (Scenario_Model sheet, column C).
    # These are used as defaults for the /scenario endpoint when the caller
    # does not override them.
    default_annual_screenings: int = int(os.getenv("DEFAULT_ANNUAL_SCREENINGS", "4380"))
    default_avg_seat_capacity: int = int(os.getenv("DEFAULT_AVG_SEAT_CAPACITY", "192"))
    default_current_occupancy: float = float(os.getenv("DEFAULT_CURRENT_OCCUPANCY", "0.594"))
    default_target_occupancy: float = float(os.getenv("DEFAULT_TARGET_OCCUPANCY", "0.68"))
    default_avg_ticket_price: float = float(os.getenv("DEFAULT_AVG_TICKET_PRICE", "14.20"))
    default_annual_fixed_costs: float = float(os.getenv("DEFAULT_ANNUAL_FIXED_COSTS", "1840000"))
    default_film_hire_ratio: float = float(os.getenv("DEFAULT_FILM_HIRE_RATIO", "0.48"))

    membership_customer_type: str = "Member"


settings = Settings()
