"""
Dashboard de Finanças Pessoais — Portfolio Project
Interface web local, sem dependências externas!
Corre em qualquer Python 3.6+
"""

import json
import os
import webbrowser
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse
from datetime import datetime

PORT      = 8769
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "financas.json")

CATEGORIAS_DESPESA = ["Alimentação", "Transporte", "Saúde", "Lazer", "Casa", "Educação", "Roupa", "Outro"]
CATEGORIAS_RECEITA = ["Salário", "Freelance", "Investimentos", "Presente", "Outro"]


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


HTML = r"""<!DOCTYPE html>
<html lang="pt">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>💰 Finanças Pessoais</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
  :root{
    --bg:#1e1e2e;--surface:#2a2a3e;--card:#2f2f45;
    --accent:#4ade80;--accent2:#86efac;--red:#f87171;--blue:#60a5fa;
    --yellow:#facc15;--purple:#a78bfa;
    --text:#e2e8f0;--sub:#94a3b8;--border:#3f3f5a;--hover:#35354f;
  }
  *{box-sizing:border-box;margin:0;padding:0}
  body{background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;min-height:100vh}
  .app{max-width:1100px;margin:0 auto;padding:28px 20px}

  header{display:flex;justify-content:space-between;align-items:center;margin-bottom:28px;flex-wrap:wrap;gap:12px}
  header h1{font-size:24px;color:var(--accent2)}
  .month-selector{display:flex;align-items:center;gap:10px}
  .month-selector select{background:var(--surface);border:1px solid var(--border);border-radius:8px;
    color:var(--text);padding:8px 12px;font-size:13px;cursor:pointer;outline:none}

  /* Summary cards */
  .summary{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin-bottom:24px}
  .sum-card{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:20px;position:relative;overflow:hidden}
  .sum-card::before{content:'';position:absolute;top:0;left:0;width:4px;height:100%}
  .sum-card.receita::before{background:var(--accent)}
  .sum-card.despesa::before{background:var(--red)}
  .sum-card.saldo::before{background:var(--blue)}
  .sum-card.poupanca::before{background:var(--yellow)}
  .sum-label{font-size:12px;color:var(--sub);text-transform:uppercase;letter-spacing:1px;margin-bottom:8px}
  .sum-value{font-size:28px;font-weight:800}
  .sum-card.receita .sum-value{color:var(--accent)}
  .sum-card.despesa .sum-value{color:var(--red)}
  .sum-card.saldo  .sum-value{color:var(--blue)}
  .sum-card.poupanca .sum-value{color:var(--yellow)}
  .sum-icon{position:absolute;right:16px;top:16px;font-size:28px;opacity:.3}

  /* Charts */
  .charts{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:24px}
  @media(max-width:640px){.charts{grid-template-columns:1fr}}
  .chart-card{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:20px}
  .chart-title{font-size:14px;font-weight:700;color:var(--sub);margin-bottom:16px;text-transform:uppercase;letter-spacing:1px}
  .chart-wrap{position:relative;height:220px}

  /* Add transaction */
  .add-section{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:20px;margin-bottom:24px}
  .add-title{font-size:14px;font-weight:700;color:var(--sub);text-transform:uppercase;letter-spacing:1px;margin-bottom:16px}
  .add-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;align-items:end}
  .field label{display:block;font-size:11px;color:var(--sub);margin-bottom:6px;text-transform:uppercase;letter-spacing:.5px}
  .field input,.field select{width:100%;background:var(--card);border:1px solid var(--border);border-radius:8px;
    color:var(--text);padding:10px 12px;font-size:13px;outline:none;transition:border-color .2s}
  .field input:focus,.field select:focus{border-color:var(--accent)}
  .btn-add{background:var(--accent);color:#1e1e2e;border:none;border-radius:8px;
    padding:10px 20px;font-size:13px;font-weight:700;cursor:pointer;width:100%;transition:opacity .2s}
  .btn-add:hover{opacity:.85}

  /* Transactions list */
  .list-section{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:20px}
  .list-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;flex-wrap:wrap;gap:10px}
  .list-title{font-size:14px;font-weight:700;color:var(--sub);text-transform:uppercase;letter-spacing:1px}
  .filter-row{display:flex;gap:8px;flex-wrap:wrap}
  .filter-row select{background:var(--card);border:1px solid var(--border);border-radius:8px;
    color:var(--text);padding:6px 10px;font-size:12px;cursor:pointer;outline:none}

  .tx-item{display:flex;align-items:center;gap:12px;padding:12px;border-radius:10px;
    transition:background .2s;border-bottom:1px solid var(--border)}
  .tx-item:last-child{border-bottom:none}
  .tx-item:hover{background:var(--hover)}
  .tx-icon{width:38px;height:38px;border-radius:10px;display:flex;align-items:center;
    justify-content:center;font-size:18px;flex-shrink:0}
  .tx-icon.receita{background:#14532d}
  .tx-icon.despesa{background:#450a0a}
  .tx-info{flex:1}
  .tx-desc{font-size:14px;font-weight:600}
  .tx-meta{font-size:11px;color:var(--sub);margin-top:2px}
  .tx-amount{font-size:16px;font-weight:700;margin-right:12px}
  .tx-amount.receita{color:var(--accent)}
  .tx-amount.despesa{color:var(--red)}
  .tx-delete{background:none;border:none;color:var(--sub);cursor:pointer;font-size:16px;padding:4px;
    border-radius:6px;transition:color .2s}
  .tx-delete:hover{color:var(--red)}

  .empty{text-align:center;color:var(--sub);padding:40px;font-size:14px}
</style>
</head>
<body>
<div class="app">

  <header>
    <h1>💰 Finanças Pessoais</h1>
    <div class="month-selector">
      <span style="color:var(--sub);font-size:13px">Mês:</span>
      <select id="monthFilter" onchange="loadAll()"></select>
    </div>
  </header>

  <!-- Summary -->
  <div class="summary">
    <div class="sum-card receita">
      <div class="sum-label">Total Receitas</div>
      <div class="sum-value" id="totalReceita">0 €</div>
      <div class="sum-icon">💰</div>
    </div>
    <div class="sum-card despesa">
      <div class="sum-label">Total Despesas</div>
      <div class="sum-value" id="totalDespesa">0 €</div>
      <div class="sum-icon">💸</div>
    </div>
    <div class="sum-card saldo">
      <div class="sum-label">Saldo</div>
      <div class="sum-value" id="totalSaldo">0 €</div>
      <div class="sum-icon">🏦</div>
    </div>
    <div class="sum-card poupanca">
      <div class="sum-label">Taxa de Poupança</div>
      <div class="sum-value" id="taxaPoupanca">0%</div>
      <div class="sum-icon">🐷</div>
    </div>
  </div>

  <!-- Charts -->
  <div class="charts">
    <div class="chart-card">
      <div class="chart-title">📊 Despesas por Categoria</div>
      <div class="chart-wrap"><canvas id="pieChart"></canvas></div>
    </div>
    <div class="chart-card">
      <div class="chart-title">📈 Receitas vs Despesas</div>
      <div class="chart-wrap"><canvas id="barChart"></canvas></div>
    </div>
  </div>

  <!-- Add transaction -->
  <div class="add-section">
    <div class="add-title">➕ Nova Transação</div>
    <div class="add-grid">
      <div class="field">
        <label>Tipo</label>
        <select id="tipo" onchange="updateCats()">
          <option value="despesa">💸 Despesa</option>
          <option value="receita">💰 Receita</option>
        </select>
      </div>
      <div class="field">
        <label>Descrição</label>
        <input id="desc" placeholder="Ex: Supermercado"/>
      </div>
      <div class="field">
        <label>Valor (€)</label>
        <input id="valor" type="number" min="0" step="0.01" placeholder="0.00"/>
      </div>
      <div class="field">
        <label>Categoria</label>
        <select id="categoria"></select>
      </div>
      <div class="field">
        <label>Data</label>
        <input id="data" type="date"/>
      </div>
      <div class="field">
        <label>&nbsp;</label>
        <button class="btn-add" onclick="addTransaction()">+ Adicionar</button>
      </div>
    </div>
  </div>

  <!-- Transactions list -->
  <div class="list-section">
    <div class="list-header">
      <div class="list-title">📋 Transações</div>
      <div class="filter-row">
        <select id="filterTipo" onchange="renderList()">
          <option value="">Todos</option>
          <option value="receita">Receitas</option>
          <option value="despesa">Despesas</option>
        </select>
        <select id="filterCat" onchange="renderList()">
          <option value="">Todas as categorias</option>
        </select>
      </div>
    </div>
    <div id="txList"></div>
  </div>

</div>

<script>
let transactions = [];
let pieChart, barChart;

const CAT_DESPESA = ["Alimentação","Transporte","Saúde","Lazer","Casa","Educação","Roupa","Outro"];
const CAT_RECEITA = ["Salário","Freelance","Investimentos","Presente","Outro"];
const CAT_ICONS   = {
  "Alimentação":"🍔","Transporte":"🚗","Saúde":"💊","Lazer":"🎮","Casa":"🏠",
  "Educação":"📚","Roupa":"👕","Outro":"📦","Salário":"💼","Freelance":"💻",
  "Investimentos":"📈","Presente":"🎁"
};
const COLORS = ["#f87171","#fb923c","#facc15","#4ade80","#60a5fa","#a78bfa","#f472b6","#94a3b8"];

// ── Init ──
window.onload = () => {
  // Set today's date
  document.getElementById('data').value = new Date().toISOString().split('T')[0];
  populateMonths();
  updateCats();
  loadAll();
};

function populateMonths() {
  const sel = document.getElementById('monthFilter');
  const now = new Date();
  for (let i = 0; i < 12; i++) {
    const d = new Date(now.getFullYear(), now.getMonth() - i, 1);
    const val = `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}`;
    const label = d.toLocaleDateString('pt-PT', {month:'long', year:'numeric'});
    const opt = document.createElement('option');
    opt.value = val; opt.textContent = label;
    if (i === 0) opt.selected = true;
    sel.appendChild(opt);
  }
}

function updateCats() {
  const tipo = document.getElementById('tipo').value;
  const cats = tipo === 'despesa' ? CAT_DESPESA : CAT_RECEITA;
  const sel  = document.getElementById('categoria');
  sel.innerHTML = cats.map(c => `<option>${c}</option>`).join('');
}

// ── Data ──
async function loadAll() {
  const r = await fetch('/api/transactions');
  transactions = await r.json();
  renderAll();
}

async function addTransaction() {
  const tipo  = document.getElementById('tipo').value;
  const desc  = document.getElementById('desc').value.trim();
  const valor = parseFloat(document.getElementById('valor').value);
  const cat   = document.getElementById('categoria').value;
  const data  = document.getElementById('data').value;

  if (!desc || !valor || valor <= 0 || !data) {
    alert('Preenche todos os campos!'); return;
  }

  await fetch('/api/add', {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify({tipo, desc, valor, categoria: cat, data,
      id: Date.now()})
  });

  document.getElementById('desc').value  = '';
  document.getElementById('valor').value = '';
  await loadAll();
}

async function deleteTransaction(id) {
  if (!confirm('Apagar esta transação?')) return;
  await fetch('/api/delete', {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify({id})
  });
  await loadAll();
}

// ── Render ──
function getMonth() { return document.getElementById('monthFilter').value; }

function filtered() {
  const m = getMonth();
  return transactions.filter(t => t.data && t.data.startsWith(m));
}

function renderAll() {
  const txs      = filtered();
  const receitas = txs.filter(t => t.tipo === 'receita');
  const despesas = txs.filter(t => t.tipo === 'despesa');
  const totR     = receitas.reduce((s,t) => s + t.valor, 0);
  const totD     = despesas.reduce((s,t) => s + t.valor, 0);
  const saldo    = totR - totD;
  const poupc    = totR > 0 ? ((saldo / totR) * 100).toFixed(0) : 0;

  document.getElementById('totalReceita').textContent = fmt(totR);
  document.getElementById('totalDespesa').textContent = fmt(totD);
  document.getElementById('totalSaldo').textContent   = fmt(saldo);
  document.getElementById('taxaPoupanca').textContent = `${poupc}%`;

  renderPie(despesas);
  renderBar();
  renderList();
  updateFilterCats();
}

function fmt(v) {
  return v.toLocaleString('pt-PT', {minimumFractionDigits:2, maximumFractionDigits:2}) + ' €';
}

function renderPie(despesas) {
  const bycat = {};
  despesas.forEach(t => { bycat[t.categoria] = (bycat[t.categoria]||0) + t.valor; });
  const labels = Object.keys(bycat);
  const values = Object.values(bycat);

  if (pieChart) pieChart.destroy();
  const ctx = document.getElementById('pieChart').getContext('2d');
  pieChart = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{data: values, backgroundColor: COLORS, borderWidth: 0}]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: {
        legend: {labels: {color:'#94a3b8', font:{size:11}}, position:'bottom'},
        tooltip: {callbacks: {label: c => ` ${c.label}: ${fmt(c.raw)}`}}
      }
    }
  });
}

function renderBar() {
  // Last 6 months
  const months = [];
  const dataR  = [];
  const dataD  = [];
  const now    = new Date();
  for (let i = 5; i >= 0; i--) {
    const d   = new Date(now.getFullYear(), now.getMonth() - i, 1);
    const key = `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}`;
    const lbl = d.toLocaleDateString('pt-PT', {month:'short'});
    months.push(lbl);
    const txs = transactions.filter(t => t.data && t.data.startsWith(key));
    dataR.push(txs.filter(t=>t.tipo==='receita').reduce((s,t)=>s+t.valor,0));
    dataD.push(txs.filter(t=>t.tipo==='despesa').reduce((s,t)=>s+t.valor,0));
  }

  if (barChart) barChart.destroy();
  const ctx = document.getElementById('barChart').getContext('2d');
  barChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: months,
      datasets: [
        {label:'Receitas', data:dataR, backgroundColor:'#4ade8099', borderColor:'#4ade80', borderWidth:1, borderRadius:6},
        {label:'Despesas', data:dataD, backgroundColor:'#f8717199', borderColor:'#f87171', borderWidth:1, borderRadius:6},
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: {legend:{labels:{color:'#94a3b8',font:{size:11}}}},
      scales: {
        x: {ticks:{color:'#94a3b8'}, grid:{color:'#3f3f5a'}},
        y: {ticks:{color:'#94a3b8', callback: v => v+'€'}, grid:{color:'#3f3f5a'}}
      }
    }
  });
}

function renderList() {
  const fTipo = document.getElementById('filterTipo').value;
  const fCat  = document.getElementById('filterCat').value;
  let txs = filtered();
  if (fTipo) txs = txs.filter(t => t.tipo === fTipo);
  if (fCat)  txs = txs.filter(t => t.categoria === fCat);
  txs = [...txs].sort((a,b) => b.data.localeCompare(a.data));

  const el = document.getElementById('txList');
  if (!txs.length) { el.innerHTML = '<div class="empty">Sem transações neste mês 💸</div>'; return; }

  el.innerHTML = txs.map(t => `
    <div class="tx-item">
      <div class="tx-icon ${t.tipo}">${CAT_ICONS[t.categoria]||'📦'}</div>
      <div class="tx-info">
        <div class="tx-desc">${t.desc}</div>
        <div class="tx-meta">${t.categoria} • ${new Date(t.data+'T00:00:00').toLocaleDateString('pt-PT')}</div>
      </div>
      <div class="tx-amount ${t.tipo}">${t.tipo==='receita'?'+':'-'}${fmt(t.valor)}</div>
      <button class="tx-delete" onclick="deleteTransaction(${t.id})">🗑</button>
    </div>`).join('');
}

function updateFilterCats() {
  const cats = [...new Set(transactions.map(t=>t.categoria))].sort();
  const sel  = document.getElementById('filterCat');
  const cur  = sel.value;
  sel.innerHTML = '<option value="">Todas as categorias</option>' +
    cats.map(c=>`<option ${c===cur?'selected':''}>${c}</option>`).join('');
}
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_): pass

    def send_json(self, data, code=200):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif path == "/api/transactions":
            self.send_json(load_data())
        else:
            self.send_response(404); self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body   = json.loads(self.rfile.read(length)) if length else {}
        path   = urlparse(self.path).path
        data   = load_data()

        if path == "/api/add":
            data.append(body)
            save_data(data)
            self.send_json({"ok": True})

        elif path == "/api/delete":
            tid  = body.get("id")
            data = [t for t in data if t["id"] != tid]
            save_data(data)
            self.send_json({"ok": True})

        else:
            self.send_response(404); self.end_headers()


if __name__ == "__main__":
    server = HTTPServer(("localhost", PORT), Handler)
    url    = f"http://localhost:{PORT}"
    print(f"\n  💰  Dashboard de Finanças Pessoais")
    print(f"  🌐  A abrir em {url}")
    print(f"  ⛔  Para parar: Ctrl+C\n")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  👋  App encerrada!")
        server.shutdown()
