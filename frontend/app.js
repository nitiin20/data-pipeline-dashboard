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

async function init() {
  const status = document.getElementById("status");
  try {
    await Promise.all([loadSummary(), loadSales()]);
    status.textContent = "Data loaded from PostgreSQL via the Flask API";
  } catch (err) {
    console.error(err);
    status.textContent = "Could not load data: " + err.message;
  }
}

init();
