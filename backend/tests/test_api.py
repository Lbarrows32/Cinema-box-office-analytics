def test_health_check(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_create_and_list_screening_via_api(client):
    payload = {
        "screening_code": "SCR-API-0001",
        "show_date": "2024-06-01",
        "show_time": "20:00",
        "genre": "Horror / Thriller",
        "screen_name": "Screen 6 – 4DX",
        "film_title": "Night Watch",
        "seat_capacity": 120,
        "tickets_sold": 90,
        "gross_revenue": 1500.0,
        "budgeted_revenue": 1400.0,
        "avg_ticket_price": 16.6,
        "customer_type": "General Public",
        "format_premium": "4DX",
    }
    resp = client.post("/api/v1/screenings", json=payload)
    assert resp.status_code == 201
    body = resp.json()
    assert body["screening_code"] == "SCR-API-0001"
    assert round(body["occupancy_pct"], 4) == 0.75

    list_resp = client.get("/api/v1/screenings")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1


def test_executive_summary_endpoint_empty(client):
    resp = client.get("/api/v1/analytics/executive-summary")
    assert resp.status_code == 200
    assert resp.json()["total_screenings_logged"] == 0


def test_scenario_defaults_and_run(client):
    defaults_resp = client.get("/api/v1/scenario/defaults")
    assert defaults_resp.status_code == 200
    defaults = defaults_resp.json()

    run_resp = client.post("/api/v1/scenario/run", json=defaults)
    assert run_resp.status_code == 200
    result = run_resp.json()
    assert result["annual_tickets_current"] == 499531
    assert result["gross_profit_target"] > result["gross_profit_current"]


def test_screening_not_found_returns_404(client):
    resp = client.get("/api/v1/screenings/9999")
    assert resp.status_code == 404
