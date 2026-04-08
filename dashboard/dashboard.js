"use strict";

let RAW_DATA = [];
let FILTERED = [];
const charts = {};

// ── Chart.js global defaults (Professional UI) ────────────────
Chart.defaults.color          = "#A1A1AA";
Chart.defaults.font.family    = "'Plus Jakarta Sans', sans-serif";
Chart.defaults.font.size      = 12;
Chart.defaults.borderColor    = "rgba(255,255,255,0.06)";
Chart.defaults.plugins.legend.labels.color = "#A1A1AA";
Chart.defaults.plugins.tooltip.backgroundColor = "#1A1A1A";
Chart.defaults.plugins.tooltip.titleColor      = "#EDEDED";
Chart.defaults.plugins.tooltip.bodyColor       = "#A1A1AA";
Chart.defaults.plugins.tooltip.borderColor     = "rgba(255,255,255,0.1)";
Chart.defaults.plugins.tooltip.borderWidth     = 1;
Chart.defaults.plugins.tooltip.padding         = 12;
Chart.defaults.plugins.tooltip.cornerRadius    = 6;

const PALETTE = {
  primary: "#EDEDED",
  blue:    "#3B82F6",
  cyan:    "#06B6D4",
  green:   "#10B981",
  red:     "#EF4444",
  orange:  "#F59E0B",
  purple:  "#8B5CF6",
  muted:   "#3F3F46"
};

function rgba(hex, a) {
  const r = parseInt(hex.slice(1,3), 16);
  const g = parseInt(hex.slice(3,5), 16);
  const b = parseInt(hex.slice(5,7), 16);
  return `rgba(${r},${g},${b},${a})`;
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("current-date").textContent = new Date().toLocaleDateString("en-US", {month:"short", day:"numeric", year:"numeric"});
  loadData();
});

function loadData() {
  const csvPath = "../data/cleaned_telco_churn.csv";
  Papa.parse(csvPath, {
    download: true,
    header: true,
    dynamicTyping: true,
    skipEmptyLines: true,
    complete: (res) => {
      RAW_DATA = res.data;
      document.getElementById("data-status").textContent = `${RAW_DATA.length.toLocaleString()} records sync'd`;
      onDataReady();
    },
    error: () => {
      RAW_DATA = generateInlineData();
      document.getElementById("data-status").textContent = `${RAW_DATA.length.toLocaleString()} records (demo)`;
      onDataReady();
    }
  });
}

function onDataReady() {
  document.getElementById("loading-overlay").style.display = "none";
  applyFilters();
}

function applyFilters() {
  const region   = document.getElementById("filter-region").value;
  const age      = document.getElementById("filter-age").value;
  const contract = document.getElementById("filter-contract").value;

  FILTERED = RAW_DATA.filter(r =>
    (region   === "all" || r.Region === region) &&
    (age      === "all" || r.AgeGroup === age) &&
    (contract === "all" || r.Contract === contract)
  );

  updateKPIs();
  updateAllCharts();
}

function resetFilters() {
  ["filter-region","filter-age","filter-contract"].forEach(id => document.getElementById(id).value = "all");
  applyFilters();
}

function toggleSidebar() {
  document.getElementById("sidebar").style.display = document.getElementById("sidebar").style.display === 'none' ? 'flex' : 'none';
}

function fmt(n)  { return n.toLocaleString("en-US"); }
function fmtK(n) { return n >= 1000 ? `$${(n/1000).toFixed(1)}K` : `$${n.toFixed(0)}`; }
function pct(v)  { return v.toFixed(1) + "%"; }

function updateKPIs() {
  const d = FILTERED;
  if (!d.length) return;

  const total = d.length;
  const churned = d.filter(r => r.ChurnBinary === 1 || r.Churn === "Yes").length;
  const churnPct = (churned / total) * 100;
  
  const monthlyLost = d.filter(r => r.ChurnBinary === 1 || r.Churn === "Yes").reduce((s,r) => s + (+r.MonthlyCharges||0), 0);
  
  const highRiskRows = d.filter(r => r.RiskCategory === "High Risk" && (r.ChurnBinary === 0 || r.Churn === "No"));
  const clvAtRisk = highRiskRows.reduce((s,r) => s + ((+r.MonthlyCharges||0) * 24), 0); // Approx assuming 24mo LTV for high risk

  document.getElementById("kv-total").textContent     = fmt(total);
  document.getElementById("kv-churn").textContent     = pct(churnPct);
  document.getElementById("kv-revenue").textContent   = fmtK(monthlyLost);
  document.getElementById("ks-revenue").textContent   = `≈ ${fmtK(monthlyLost * 12)} annualised churn impact`;
  document.getElementById("kv-clv-risk").textContent  = fmtK(clvAtRisk);
  document.getElementById("ks-clv-risk").textContent  = `From ${highRiskRows.length} active flagged accounts`;
}

function destroyChart(key) { if (charts[key]) { charts[key].destroy(); } }

function groupByChurn(data, key) {
  const map = {};
  data.forEach(r => {
    const k = r[key] || "Unknown";
    if (!map[k]) map[k] = { total: 0, churned: 0 };
    map[k].total++;
    if (r.ChurnBinary===1 || r.Churn==="Yes") map[k].churned++;
  });
  return map;
}

function drawTrendChart() {
  destroyChart("trend");
  const BANDS = ["0-6m","7-12m","13-18m","19-24m","25-30m","31-36m","37-48m","49-60m","61-72m","72m+"];
  function tenureBand(t) {
    if (t<=6) return "0-6m"; if (t<=12) return "7-12m"; if (t<=18) return "13-18m";
    if (t<=24) return "19-24m"; if (t<=30) return "25-30m"; if (t<=36) return "31-36m";
    if (t<=48) return "37-48m"; if (t<=60) return "49-60m"; if (t<=72) return "61-72m";
    return "72m+";
  }

  const bands = {}; BANDS.forEach(b => bands[b] = { revenue:0 });
  FILTERED.forEach(r => {
    const b = tenureBand(+r.Tenure||0);
    if (!bands[b]) return;
    if (r.ChurnBinary===1 || r.Churn==="Yes") bands[b].revenue += (+r.MonthlyCharges||0);
  });

  const revLost = BANDS.map(b => bands[b].revenue);

  const ctx = document.getElementById("chart-trend").getContext("2d");
  charts.trend = new Chart(ctx, {
    type: "line",
    data: {
      labels: BANDS,
      datasets: [{
        label: "MRR Loss ($)",
        data: revLost,
        borderColor: PALETTE.primary,
        backgroundColor: rgba(PALETTE.primary, 0.1),
        fill: true,
        tension: 0.4,
        pointBackgroundColor: PALETTE.primary,
        pointBorderColor: "#111",
        pointRadius: 4,
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { display: false } },
        y: { grid: { color:"rgba(255,255,255,0.04)" } }
      }
    }
  });
}

function drawContractChart() {
  destroyChart("contract");
  const grp = groupByChurn(FILTERED, "Contract");
  const labels = ["Month-to-month","One year","Two year"];
  const counts = labels.map(l => grp[l]?.churned || 0);
  const rates  = labels.map(l => grp[l] ? +((grp[l].churned/grp[l].total)*100).toFixed(1) : 0);

  const ctx = document.getElementById("chart-contract").getContext("2d");
  charts.contract = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: "Churn Volume",
          data: counts,
          backgroundColor: rgba(PALETTE.muted, 0.4),
          borderColor: PALETTE.muted,
          borderWidth: 1,
          borderRadius: 4,
          yAxisID: "y",
        },
        {
          label: "Churn Rate %",
          data: rates,
          type: "line",
          borderColor: PALETTE.blue,
          pointBackgroundColor: PALETTE.blue,
          pointRadius: 5,
          tension: 0.3,
          yAxisID: "y2",
        }
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" } },
      scales: {
        x: { grid: { display: false } },
        y:  { grid: { color:"rgba(255,255,255,0.04)" } },
        y2: { position:"right", grid:{display:false}, min:0, max:100 }
      }
    }
  });
}

function drawRiskChart() {
  destroyChart("risk");
  // Calculate distribution of ChurnRisk score
  const bins = Array(10).fill(0);
  FILTERED.forEach(r => {
    const rs = Math.min(99, Math.max(0, +r.ChurnRisk||0));
    bins[Math.floor(rs/10)]++;
  });

  const ctx = document.getElementById("chart-risk").getContext("2d");
  charts.risk = new Chart(ctx, {
    type: "bar",
    data: {
      labels: ["0-9","10s","20s","30s","40s","50s","60s","70s","80s","90-100"],
      datasets: [{
        label: "Customers",
        data: bins,
        backgroundColor: bins.map((_,i) => i >= 7 ? rgba(PALETTE.red, 0.6) : i >= 4 ? rgba(PALETTE.orange, 0.6) : rgba(PALETTE.green, 0.4)),
        borderRadius: 4,
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: { x: { grid:{display:false} }, y: { grid:{color:"rgba(255,255,255,0.04)"} } }
    }
  });
}

function drawDriversChart() {
  destroyChart("drivers");
  // Pre-calculated features from our Sci-Kit Learn Logistic Regression model (Phase 5)
  const features = ["Risk Score Model","Contract: MTM","Tenure Length","Total LTV","Tech Support","Online Sec","Payment: E-Check","Age: Senior"];
  const weights = [0.86, 0.42, 0.15, -0.08, 0.08, 0.04, 0.06, 0.02];

  const ctx = document.getElementById("chart-drivers").getContext("2d");
  charts.drivers = new Chart(ctx, {
    type: "bar",
    data: {
      labels: features,
      datasets: [{
        label: "Logistic Regression Coefficient",
        data: weights,
        backgroundColor: weights.map(w => w > 0 ? rgba(PALETTE.red, 0.6) : rgba(PALETTE.blue, 0.6)),
        borderRadius: 4,
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display:false } },
      scales: {
        x: { grid:{color:"rgba(255,255,255,0.04)"} },
        y: { grid:{display:false} }
      }
    }
  });
}

function drawInternetChart() {
  destroyChart("internet");
  const grp = groupByChurn(FILTERED, "InternetService");
  const labels = Object.keys(grp);
  const rates = labels.map(l => +((grp[l].churned/grp[l].total)*100).toFixed(1));
  
  const ctx = document.getElementById("chart-internet").getContext("2d");
  charts.internet = new Chart(ctx, {
    type: "doughnut",
    data: {
      labels,
      datasets: [{
        data: rates,
        backgroundColor: [rgba(PALETTE.blue,0.7), rgba(PALETTE.muted,0.4), rgba(PALETTE.primary,0.7)],
        borderColor: "#111", borderWidth: 2, hoverOffset: 4
      }]
    },
    options: { cutout: "70%", responsive: true, maintainAspectRatio: false }
  });
}

function drawPaymentChart() {
  destroyChart("payment");
  const grp = groupByChurn(FILTERED, "PaymentMethod");
  const SHORT = { "Electronic check":"E-Check", "Mailed check":"Mail", "Bank transfer (automatic)":"Auto Bank", "Credit card (automatic)":"Auto Credit" };
  const labels = Object.keys(grp);
  const rates = labels.map(l => +((grp[l].churned/grp[l].total)*100).toFixed(1));

  const ctx = document.getElementById("chart-payment").getContext("2d");
  charts.payment = new Chart(ctx, {
    type: "bar",
    data: {
      labels: labels.map(l => SHORT[l]||l),
      datasets: [{ label: "Churn Rate %", data: rates, backgroundColor: rgba(PALETTE.muted, 0.5), borderRadius: 4 }]
    },
    options: { responsive: true, maintainAspectRatio: false, plugins: {legend:{display:false}}, scales:{x:{grid:{display:false}},y:{grid:{display:false}}} }
  });
}

function drawAgeChart() {
  destroyChart("age");
  const grp = groupByChurn(FILTERED, "AgeGroup");
  const labels = Object.keys(grp);
  const rates = labels.map(l => +((grp[l].churned/grp[l].total)*100).toFixed(1));

  const ctx = document.getElementById("chart-age").getContext("2d");
  charts.age = new Chart(ctx, {
    type: "bar",
    data: {
      labels, datasets: [{ label: "Churn Rate %", data: rates, backgroundColor: rgba(PALETTE.muted, 0.5), borderRadius: 4 }]
    },
    options: { responsive: true, maintainAspectRatio: false, plugins: {legend:{display:false}}, scales:{x:{grid:{display:false}},y:{grid:{display:false}}} }
  });
}

function drawTopChurnedTable() {
  const atRisk = FILTERED
    .filter(r => (r.ChurnBinary===0 || r.Churn==="No") && +r.ChurnRisk > 70)
    .sort((a,b) => (+b.TotalCharges||0) - (+a.TotalCharges||0))
    .slice(0, 10);

  const tbody = document.getElementById("top-churned-body");
  
  if (atRisk.length === 0) {
    tbody.innerHTML = `<tr><td colspan="8" style="text-align:center;padding:30px">No high-risk active customers found in this segment.</td></tr>`;
    return;
  }

  tbody.innerHTML = atRisk.map((r) => {
    const risk = +r.ChurnRisk||0;
    const mrr = +r.MonthlyCharges||0;
    
    // Assign a dynamic smart action based on the row's state
    let action = "Outreach";
    if (r.Contract === "Month-to-month") action = "Offer Annual Discount";
    else if (r.PaymentMethod === "Electronic check") action = "Auto-Pay Incentive";
    else if (r.InternetService === "Fiber optic") action = "Service Quality Check";

    return `<tr>
      <td><span class="id-badge">${r.CustomerID||"—"}</span></td>
      <td>${r.Tenure||"—"}m</td>
      <td>${r.Contract||"—"}</td>
      <td class="metric-val">$${mrr.toFixed(2)}</td>
      <td class="metric-val" style="color:${PALETTE.green}">$${(mrr*24).toFixed(0)}</td>
      <td><span style="color:${PALETTE.red};font-weight:600">${risk}/100</span></td>
      <td style="font-size:11px">${action}</td>
      <td><button class="btn-action" onclick="simulateAction(this, '${r.CustomerID||'Unknown'}', '${action}')">Simulate Offer</button></td>
    </tr>`;
  }).join("");
}

function updateAllCharts() {
  drawDriversChart();
  drawTrendChart();
  drawContractChart();
  drawRiskChart();
  drawInternetChart();
  drawPaymentChart();
  drawAgeChart();
  drawTopChurnedTable();
  runSimulator();
}

function runSimulator() {
  const cost = +document.getElementById("sim-cost").value;
  const rate = +document.getElementById("sim-rate").value / 100;
  
  document.getElementById("sim-cost-val").textContent = cost;
  document.getElementById("sim-rate-val").textContent = (rate*100).toFixed(0);

  const highRiskRows = FILTERED.filter(r => r.RiskCategory === "High Risk" && (r.ChurnBinary === 0 || r.Churn === "No"));
  const targetCount = highRiskRows.length;
  
  document.getElementById("sim-target-count").textContent = targetCount;
  
  const totalLtvRisk = highRiskRows.reduce((s,r) => s + ((+r.MonthlyCharges||0) * 24), 0);
  
  const campaignCost = targetCount * cost;
  const savedLtv = totalLtvRisk * rate;
  const netProfit = savedLtv - campaignCost;
  const roi = campaignCost > 0 ? (netProfit / campaignCost) * 100 : 0;

  document.getElementById("res-cost").textContent = fmtK(campaignCost);
  document.getElementById("res-ltv").textContent = fmtK(savedLtv);
  document.getElementById("res-profit").textContent = (netProfit>=0?"+":"") + fmtK(netProfit);
  document.getElementById("res-roi").textContent = roi.toFixed(0) + "%";
}

function generateInlineData() {
  return Array.from({length:800},(_,i)=>{
    const ct = i%3===0?"One year":i%2===0?"Two year":"Month-to-month";
    const tenure = Math.floor(Math.random()*72);
    const mc = 20 + Math.random()*80;
    const risk = Math.floor(Math.random()*100);
    return {
      CustomerID: `CUST-${i}`, Contract: ct, AgeGroup: "Middle (30-49)", Region: "West",
      PaymentMethod: "Electronic check", InternetService: "Fiber optic",
      Tenure: tenure, MonthlyCharges: mc, TotalCharges: mc*tenure,
      ChurnBinary: Math.random()>0.7?1:0, ChurnRisk: risk, RiskCategory: risk>70?"High Risk":"Medium Risk", Churn: "No"
    };
  });
}

function exportData() {
  const btn = document.getElementById("export-btn");
  if (!btn) return;
  btn.disabled = true;
  btn.innerHTML = "Exporting...";
  
  if (!FILTERED || FILTERED.length === 0) {
    showToast("No data to export.", "info");
    btn.disabled = false;
    btn.innerHTML = `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg> Export Report`;
    return;
  }

  const csv = Papa.unparse(FILTERED);
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.setAttribute("href", url);
  link.setAttribute("download", `churniq_export_${new Date().toISOString().split('T')[0]}.csv`);
  link.style.visibility = 'hidden';
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  
  showToast("Dataset successfully exported to CSV.", "success");
  
  setTimeout(() => {
    btn.disabled = false;
    btn.innerHTML = `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg> Export Report`;
  }, 1000);
}

function showToast(message, type = "success") {
  const container = document.getElementById("toast-container");
  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.innerHTML = type === "success" 
    ? `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg> ${message}`
    : `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg> ${message}`;
  
  container.appendChild(toast);
  
  setTimeout(() => {
    toast.style.animation = 'fadeOut 0.3s forwards';
    setTimeout(() => { if (container.contains(toast)) container.removeChild(toast); }, 300);
  }, 3000);
}

function simulateAction(btn, customerId, action) {
  btn.innerHTML = `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="margin-right: 4px; vertical-align: middle;"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg> Sent`;
  btn.classList.add("success-state");
  showToast(`Intervention: "${action}" initiated for ${customerId}`, "success");
}
