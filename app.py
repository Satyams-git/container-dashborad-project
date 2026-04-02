import socket
import platform
import psutil
import os
from datetime import datetime, timezone
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)

START_TIME = datetime.now(timezone.utc)

# ── helpers ──────────────────────────────────────────────
def get_uptime():
    delta = datetime.now(timezone.utc) - START_TIME
    h, rem = divmod(int(delta.total_seconds()), 3600)
    m, s   = divmod(rem, 60)
    return f"{h}h {m}m {s}s"

def get_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "unavailable"

# ── routes ───────────────────────────────────────────────
@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/api/info")
def info():
    mem   = psutil.virtual_memory()
    disk  = psutil.disk_usage("/")
    cpu   = psutil.cpu_percent(interval=0.3)

    return jsonify({
        "hostname":   socket.gethostname(),
        "ip":         get_ip(),
        "os":         platform.system() + " " + platform.release(),
        "python":     platform.python_version(),
        "cpu":        cpu,
        "mem_used":   round(mem.used  / (1024**3), 2),
        "mem_total":  round(mem.total / (1024**3), 2),
        "mem_pct":    mem.percent,
        "disk_used":  round(disk.used  / (1024**3), 2),
        "disk_total": round(disk.total / (1024**3), 2),
        "disk_pct":   disk.percent,
        "uptime":     get_uptime(),
        "pid":        os.getpid(),
    })

# ── HTML (embedded — no templates folder needed) ─────────
HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Container Dashboard</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Syne:wght@400;700;800&display=swap" rel="stylesheet"/>
<style>
  :root {
    --bg:    #060a0f;
    --panel: #0c1117;
    --line:  #1a2535;
    --cyan:  #00e5ff;
    --green: #00ff9d;
    --amber: #ffb300;
    --red:   #ff4c6a;
    --dim:   #3a5068;
    --text:  #c8dae8;
  }

  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    background: var(--bg);
    color: var(--text);
    font-family: 'Share Tech Mono', monospace;
    min-height: 100vh;
    padding: 2rem;
    overflow-x: hidden;
  }

  /* scanline overlay */
  body::after {
    content: '';
    position: fixed; inset: 0;
    background: repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0,229,255,0.015) 2px, rgba(0,229,255,0.015) 4px);
    pointer-events: none; z-index: 999;
  }

  header {
    display: flex;
    align-items: baseline;
    gap: 1.5rem;
    margin-bottom: 2.5rem;
    border-bottom: 1px solid var(--line);
    padding-bottom: 1rem;
  }

  header h1 {
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    font-size: clamp(1.4rem, 3vw, 2rem);
    color: var(--cyan);
    letter-spacing: 0.05em;
  }

  .live-dot {
    width: 8px; height: 8px;
    background: var(--green);
    border-radius: 50%;
    animation: pulse 1.4s infinite;
    flex-shrink: 0;
    align-self: center;
  }

  @keyframes pulse {
    0%, 100% { opacity: 1; box-shadow: 0 0 6px var(--green); }
    50%       { opacity: 0.3; box-shadow: none; }
  }

  .subtitle {
    font-size: .75rem;
    color: var(--dim);
    letter-spacing: .1em;
    margin-left: auto;
    text-transform: uppercase;
  }

  /* ── grid ── */
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 1rem;
  }

  .card {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 4px;
    padding: 1.4rem 1.6rem;
    position: relative;
    overflow: hidden;
    opacity: 0;
    transform: translateY(12px);
    animation: fadeUp .5s forwards;
  }

  .card:nth-child(1) { animation-delay: .05s; }
  .card:nth-child(2) { animation-delay: .12s; }
  .card:nth-child(3) { animation-delay: .19s; }
  .card:nth-child(4) { animation-delay: .26s; }
  .card:nth-child(5) { animation-delay: .33s; }
  .card:nth-child(6) { animation-delay: .40s; }

  @keyframes fadeUp {
    to { opacity: 1; transform: none; }
  }

  /* accent top strip */
  .card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: var(--accent, var(--cyan));
    opacity: .6;
  }

  .card-label {
    font-size: .65rem;
    letter-spacing: .18em;
    text-transform: uppercase;
    color: var(--dim);
    margin-bottom: .6rem;
  }

  .card-value {
    font-family: 'Syne', sans-serif;
    font-size: clamp(1.1rem, 2.5vw, 1.5rem);
    font-weight: 700;
    color: var(--accent, var(--cyan));
    word-break: break-all;
  }

  .card-sub {
    font-size: .7rem;
    color: var(--dim);
    margin-top: .3rem;
  }

  /* bar */
  .bar-track {
    margin-top: .8rem;
    background: var(--line);
    border-radius: 2px;
    height: 4px;
    overflow: hidden;
  }

  .bar-fill {
    height: 100%;
    border-radius: 2px;
    background: var(--accent, var(--cyan));
    transition: width .6s ease;
    box-shadow: 0 0 8px var(--accent, var(--cyan));
  }

  /* wide card */
  .card.wide { grid-column: 1 / -1; }

  .info-row {
    display: flex;
    justify-content: space-between;
    padding: .35rem 0;
    border-bottom: 1px solid var(--line);
    font-size: .8rem;
    gap: 1rem;
  }
  .info-row:last-child { border-bottom: none; }
  .info-row span:first-child { color: var(--dim); text-transform: uppercase; letter-spacing: .1em; font-size: .7rem; }
  .info-row span:last-child  { color: var(--text); text-align: right; }

  footer {
    margin-top: 2rem;
    font-size: .65rem;
    color: var(--dim);
    text-align: center;
    letter-spacing: .1em;
  }

  /* refresh btn */
  .refresh-btn {
    background: transparent;
    border: 1px solid var(--line);
    color: var(--dim);
    font-family: 'Share Tech Mono', monospace;
    font-size: .7rem;
    letter-spacing: .15em;
    text-transform: uppercase;
    padding: .4rem 1rem;
    border-radius: 2px;
    cursor: pointer;
    transition: border-color .2s, color .2s;
    margin-left: auto;
    display: block;
  }
  .refresh-btn:hover { border-color: var(--cyan); color: var(--cyan); }
</style>
</head>
<body>

<header>
  <div class="live-dot"></div>
  <h1>CONTAINER DASHBOARD</h1>
  <span class="subtitle" id="ts">—</span>
</header>

<div class="grid" id="grid">
  <!-- cards injected by JS -->
</div>

<footer>
  AUTO-REFRESHES EVERY 3s &nbsp;|&nbsp; FLASK + PSUTIL &nbsp;|&nbsp; DOCKER DEMO
</footer>

<script>
const $ = id => document.getElementById(id);

function bar(pct, accent) {
  return `<div class="bar-track"><div class="bar-fill" style="width:${pct}%;--accent:${accent}"></div></div>`;
}

function card(label, value, sub, accent, extra='') {
  return `<div class="card" style="--accent:${accent}">
    <div class="card-label">${label}</div>
    <div class="card-value">${value}</div>
    ${sub ? `<div class="card-sub">${sub}</div>` : ''}
    ${extra}
  </div>`;
}

function cpuColor(pct) {
  if (pct < 50)  return 'var(--green)';
  if (pct < 80)  return 'var(--amber)';
  return 'var(--red)';
}

async function refresh() {
  const res  = await fetch('/api/info');
  const d    = await res.json();
  const now  = new Date().toLocaleTimeString();
  $('ts').textContent = 'LAST UPDATE: ' + now;

  const cc = cpuColor(d.cpu);

  $('grid').innerHTML =
    card('CONTAINER HOSTNAME', d.hostname, 'changes on every docker run', 'var(--cyan)') +
    card('CONTAINER IP',        d.ip,      'internal bridge network',    'var(--green)') +
    card('CPU USAGE', d.cpu + '%', 'across all cores', cc, bar(d.cpu, cc)) +
    card('MEMORY', d.mem_used + ' / ' + d.mem_total + ' GB',
         d.mem_pct + '% used', 'var(--amber)', bar(d.mem_pct, 'var(--amber)')) +
    card('DISK', d.disk_used + ' / ' + d.disk_total + ' GB',
         d.disk_pct + '% used', 'var(--cyan)', bar(d.disk_pct, 'var(--cyan)')) +

    `<div class="card wide" style="--accent:var(--dim)">
      <div class="card-label">SYSTEM INFO</div>
      <div class="info-row"><span>Uptime</span><span>${d.uptime}</span></div>
      <div class="info-row"><span>OS</span><span>${d.os}</span></div>
      <div class="info-row"><span>Python</span><span>${d.python}</span></div>
      <div class="info-row"><span>PID</span><span>${d.pid}</span></div>
    </div>`;
}

refresh();
setInterval(refresh, 6000);
</script>
</body>
</html>"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
