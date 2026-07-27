const API_BASE = "/api/v1";

// ---- Tab switching ----
document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
  });
});

function fmtMoney(n) {
  return "$" + Number(n).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function fmtPct(n) {
  return (Number(n) * 100).toFixed(1) + "%";
}

function kpiCard(label, value, cssClass = "") {
  return `<div class="kpi-card"><div class="label">${label}</div><div class="value ${cssClass}">${value}</div></div>`;
}

// ---- Executive Summary ----
async function loadSummary() {
  const res = await fetch(`${API_BASE}/analytics/executive-summary`);
  const s = await res.json();
  const grid = document.getElementById("kpi-grid");
  const varianceClass = s.revenue_variance >= 0 ? "positive" : "negative";

  grid.innerHTML = [
    kpiCard("Total Screenings Logged", s.total_screenings_logged),
    kpiCard("Total Tickets Sold", s.total_tickets_sold.toLocaleString()),
    kpiCard("Total Box Office Revenue", fmtMoney(s.total_box_office_revenue)),
    kpiCard("Revenue vs Budget Variance", fmtMoney(s.revenue_variance), varianceClass),
    kpiCard("Avg Screen Occupancy", fmtPct(s.avg_screen_occupancy_pct)),
    kpiCard("Avg Revenue / Screening", fmtMoney(s.avg_revenue_per_screening)),
    kpiCard("Concession Revenue (est.)", fmtMoney(s.estimated_concession_revenue)),
    kpiCard("Best Performing Genre", s.best_performing_genre ?? "—"),
    kpiCard("Memberships / Loyalty Cards", s.membership_screenings_count),
  ].join("");
}

// ---- Genre Monthly ----
async function loadGenreMonthly() {
  const res = await fetch(`${API_BASE}/analytics/genre-monthly`);
  const rows = await res.json();
  const tbody = document.querySelector("#genre-table tbody");
  tbody.innerHTML = rows
    .map(
      (r) => `<tr>
        <td>${r.month}</td><td>${r.genre}</td><td>${r.screenings}</td>
        <td>${r.tickets_sold}</td><td>${fmtMoney(r.gross_revenue)}</td>
        <td>${fmtMoney(r.budgeted_revenue)}</td><td>${fmtPct(r.avg_occupancy_pct)}</td>
        <td>${fmtMoney(r.avg_ticket_price)}</td><td>${fmtMoney(r.estimated_concession_revenue)}</td>
      </tr>`
    )
    .join("");
}

// ---- Screening Log ----
async function loadScreenings() {
  const res = await fetch(`${API_BASE}/screenings?limit=500`);
  const rows = await res.json();
  const tbody = document.querySelector("#screenings-table tbody");
  tbody.innerHTML = rows
    .map(
      (r) => `<tr>
        <td>${r.screening_code}</td><td>${r.show_date}</td><td>${r.genre}</td>
        <td>${r.film_title}</td><td>${r.screen_name}</td><td>${r.show_time}</td>
        <td>${r.seat_capacity}</td><td>${r.tickets_sold}</td>
        <td>${fmtMoney(r.gross_revenue)}</td><td>${fmtPct(r.occupancy_pct)}</td>
        <td>${r.customer_type}</td><td>${r.format_premium}</td>
      </tr>`
    )
    .join("");
}

// ---- Scenario Model ----
async function loadScenarioDefaults() {
  const res = await fetch(`${API_BASE}/scenario/defaults`);
  const defaults = await res.json();
  const form = document.getElementById("scenario-form");
  Object.entries(defaults).forEach(([key, value]) => {
    const input = form.elements[key];
    if (input) input.value = value;
  });
}

async function runScenario(payload) {
  const res = await fetch(`${API_BASE}/scenario/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const r = await res.json();
  const grid = document.getElementById("scenario-results");
  grid.innerHTML = [
    kpiCard("Annual Tickets (Current)", r.annual_tickets_current.toLocaleString()),
    kpiCard("Annual Tickets (Target)", r.annual_tickets_target.toLocaleString()),
    kpiCard("Box Office Revenue (Current)", fmtMoney(r.box_office_revenue_current)),
    kpiCard("Box Office Revenue (Target)", fmtMoney(r.box_office_revenue_target)),
    kpiCard("Revenue Uplift", fmtMoney(r.revenue_uplift), "positive"),
    kpiCard("Gross Profit (Current)", fmtMoney(r.gross_profit_current)),
    kpiCard("Gross Profit (Target)", fmtMoney(r.gross_profit_target)),
    kpiCard("Gross Profit Uplift", fmtMoney(r.gross_profit_uplift), r.gross_profit_uplift >= 0 ? "positive" : "negative"),
  ].join("");
}

document.getElementById("scenario-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const form = e.target;
  const payload = {
    annual_screenings: Number(form.annual_screenings.value),
    avg_seat_capacity: Number(form.avg_seat_capacity.value),
    current_occupancy_pct: Number(form.current_occupancy_pct.value),
    target_occupancy_pct: Number(form.target_occupancy_pct.value),
    avg_ticket_price: Number(form.avg_ticket_price.value),
    concession_revenue_ratio: Number(form.concession_revenue_ratio.value),
    annual_fixed_costs: Number(form.annual_fixed_costs.value),
    film_hire_ratio: Number(form.film_hire_ratio.value),
  };
  runScenario(payload);
});

// ---- Init ----
loadSummary();
loadGenreMonthly();
loadScreenings();
loadScenarioDefaults();
