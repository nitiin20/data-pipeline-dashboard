// Format numbers as money, e.g. 9362.74 -> "€9,362.74"
const money = new Intl.NumberFormat("en-IE", { style: "currency", currency: "EUR" });

// Call an API endpoint and return the JSON, or throw an error
async function getJSON(url) {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`${url} returned ${response.status}`);
  }
  return response.json();
}

async function loadSummary() {
  const s = await getJSON("/api/summary");
  document.getElementById("kpi-revenue").textContent = money.format(s.total_revenue);
  document.getElementById("kpi-orders").textContent = s.total_orders;
  document.getElementById("kpi-units").textContent = s.total_units;
  document.getElementById("kpi-aov").textContent = money.format(s.avg_order_value);
}

async function loadSales() {
  const rows = await getJSON("/api/sales");
  const tbody = document.getElementById("sales-body");
  tbody.innerHTML = "";

  for (const r of rows) {
    const tr = document.createElement("tr");
    const cells = [r.order_id, r.order_date, r.product, r.category,
                   r.region, r.quantity, money.format(r.total_amount)];
    cells.forEach((value, i) => {
      const td = document.createElement("td");
      td.textContent = value;          // textContent is safe: it never runs HTML
      if (i >= 5) td.className = "num";
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
  }
}

// Draw a horizontal bar chart inside the element with the given id
function renderBars(containerId, rows, labelKey) {
  const container = document.getElementById(containerId);
  container.innerHTML = "";
  const max = Math.max(...rows.map((r) => r.revenue));

  for (const r of rows) {
    const row = document.createElement("div");
    row.className = "bar-row";
    row.title = `${r[labelKey]}: ${money.format(r.revenue)}`; // tooltip on hover

    const label = document.createElement("span");
    label.className = "bar-label";
    label.textContent = r[labelKey];

    const track = document.createElement("div");
    track.className = "bar-track";

    const bar = document.createElement("div");
    bar.className = "bar";
    bar.style.width = (r.revenue / max) * 75 + "%"; // biggest bar = 75%, leaves room for the number

    const value = document.createElement("span");
    value.className = "bar-value";
    value.textContent = money.format(r.revenue);

    track.append(bar, value);
    row.append(label, track);
    container.appendChild(row);
  }
}

async function loadCharts() {
  const [regions, categories, months] = await Promise.all([
    getJSON("/api/revenue/by-region"),
    getJSON("/api/revenue/by-category"),
    getJSON("/api/revenue/monthly"),
  ]);
  renderBars("chart-region", regions, "region");
  renderBars("chart-category", categories, "category");
  renderBars("chart-monthly", months, "month");
}

async function init() {
  const status = document.getElementById("status");
  try {
    await Promise.all([loadSummary(), loadSales(), loadCharts()]);
    status.textContent = "Data loaded from PostgreSQL via the Flask API";
  } catch (err) {
    console.error(err);
    status.textContent = "Could not load data: " + err.message;
  }
}

init();
