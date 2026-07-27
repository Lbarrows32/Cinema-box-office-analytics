# Entity–Relationship Diagram

```mermaid
erDiagram
    SCREEN ||--o{ SCREENING : hosts
    GENRE  ||--o{ SCREENING : classifies

    SCREEN {
        int id PK
        string name
        int seat_capacity
        string screen_type
    }

    GENRE {
        int id PK
        string name
    }

    SCREENING {
        int id PK
        string screening_code
        date show_date
        string show_time
        int genre_id FK
        int screen_id FK
        string film_title
        int seat_capacity
        int tickets_sold
        float gross_revenue
        float budgeted_revenue
        float avg_ticket_price
        string customer_type
        string format_premium
        string notes
    }
```

## Notes

- **Screen** and **Genre** were normalised out of the original spreadsheet's
  free-text columns (`Screen`, `Genre`) into their own lookup tables to
  avoid duplicated strings and to support future attributes (e.g. screen
  amenities, genre categories) without touching the `Screening` table.
- **Screening** stores its own `seat_capacity` (denormalised from `Screen`)
  because the source data records capacity per screening row. In practice
  capacity is constant per screen; this is preserved for historical
  accuracy in case a screen's capacity changes over time (seat
  reconfiguration, temporary closures, etc.).
- Reporting entities (**Executive Summary**, **Genre/Monthly rollup**,
  **Monthly Revenue Trend**) are **not** stored as tables — they are
  computed on demand from `Screening` rows, exactly like the original
  spreadsheet's formulas recalculated from `Screening_Log`. This avoids
  data drift between the log and its summaries.
- The **Scenario Model** is a stateless calculator (no persistence): it
  takes assumptions as input and returns projected figures, matching the
  original workbook's "what-if" sheet.
