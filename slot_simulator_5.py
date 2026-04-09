"""
=============================================================
  SLOT SIMULATOR 5 — Interface Visual Completa
=============================================================
  Projeto 5 de 5 — Portfólio Game Math Design iGaming
  
  Interface web interativa com:
  - Escolha de math model
  - Rolos animados
  - Histórico de prêmios
  - RTP acumulado da sessão
  - Saldo em tempo real
  - Relatório da sessão
=============================================================
"""

from flask import Flask, render_template_string, jsonify, request
import random
import json
import datetime

app = Flask(__name__)

# ─────────────────────────────────────────────
#  1. MATH MODELS
# ─────────────────────────────────────────────

MATH_MODELS = {
    "conservador": {
        "nome": "Crystal Valley",
        "descricao": "Baixa volatilidade — paga com frequência",
        "rtp_alvo": "~50%",
        "volatilidade": "Baixa",
        "simbolos": ["🍒", "🍋", "🍊", "⭐", "💎", "7️⃣"],
        "pesos": [35, 28, 18, 10, 6, 3],
        "pagamentos": {
            "🍒": {3: 3,  4: 8,   5: 15},
            "🍋": {3: 5,  4: 12,  5: 25},
            "🍊": {3: 8,  4: 20,  5: 40},
            "⭐": {3: 15, 4: 40,  5: 80},
            "💎": {3: 30, 4: 80,  5: 150},
            "7️⃣": {3: 60, 4: 150, 5: 300},
        }
    },
    "equilibrado": {
        "nome": "Dragon Reels",
        "descricao": "Volatilidade média — bônus e Wild",
        "rtp_alvo": "~35%",
        "volatilidade": "Média",
        "simbolos": ["🍒", "🍋", "🍊", "⭐", "💎", "7️⃣", "🃏", "🌟"],
        "pesos": [30, 25, 16, 10, 5, 2, 1, 1],
        "pagamentos": {
            "🍒": {3: 2,  4: 5,   5: 10},
            "🍋": {3: 3,  4: 8,   5: 15},
            "🍊": {3: 5,  4: 15,  5: 30},
            "⭐": {3: 10, 4: 30,  5: 60},
            "💎": {3: 25, 4: 70,  5: 150},
            "7️⃣": {3: 50, 4: 150, 5: 400},
            "🃏": {3: 50, 4: 150, 5: 400},
            "🌟": {3: 5,  4: 10,  5: 20},
        }
    },
    "agressivo": {
        "nome": "Thunder Strike",
        "descricao": "Alta volatilidade — jackpot explosivo",
        "rtp_alvo": "~37%",
        "volatilidade": "Alta",
        "simbolos": ["🍒", "🍋", "🍊", "⭐", "💎", "7️⃣", "🃏"],
        "pesos": [45, 28, 14, 7, 4, 1, 1],
        "pagamentos": {
            "🍒": {3: 1,  4: 2,   5: 5},
            "🍋": {3: 2,  4: 5,   5: 10},
            "🍊": {3: 5,  4: 15,  5: 40},
            "⭐": {3: 15, 4: 50,  5: 150},
            "💎": {3: 50, 4: 200, 5: 800},
            "7️⃣": {3: 150,4: 600, 5: 3000},
            "🃏": {3: 150,4: 600, 5: 3000},
        }
    }
}

LINHAS_PAGAMENTO = {
    1: [1,1,1,1,1], 2: [0,0,0,0,0], 3: [2,2,2,2,2],
    4: [0,1,2,1,0], 5: [2,1,0,1,2], 6: [0,0,1,2,2],
    7: [2,2,1,0,0], 8: [1,0,0,0,1], 9: [1,2,2,2,1],
    10: [0,1,0,1,0],
}

# Estado da sessão
sessao = {
    "saldo": 1000.0,
    "total_apostado": 0.0,
    "total_ganho": 0.0,
    "rodadas": 0,
    "historico": [],
    "model_atual": "conservador",
}

# ─────────────────────────────────────────────
#  2. LÓGICA DO JOGO
# ─────────────────────────────────────────────

def criar_rolo(model_key):
    modelo = MATH_MODELS[model_key]
    rolo = []
    for simbolo, peso in zip(modelo["simbolos"], modelo["pesos"]):
        rolo.extend([simbolo] * peso)
    return rolo

def girar(model_key):
    modelo = MATH_MODELS[model_key]
    rolos = [criar_rolo(model_key) for _ in range(5)]
    grade = []
    for rolo in rolos:
        pos = random.randint(0, len(rolo) - 1)
        coluna = [rolo[(pos+i) % len(rolo)] for i in range(3)]
        grade.append(coluna)
    return grade

def calcular_premio(grade, model_key, aposta_linha=1.0):
    modelo = MATH_MODELS[model_key]
    pagamentos = modelo["pagamentos"]
    wild = "🃏"
    total = 0.0
    linhas_ganhadoras = []

    for num_linha, padrao in LINHAS_PAGAMENTO.items():
        simbolos = [grade[r][padrao[r]] for r in range(5)]
        base = next((s for s in simbolos if s != wild), wild)
        cont = 0
        for s in simbolos:
            if s == base or s == wild:
                cont += 1
            else:
                break
        if cont >= 3 and base in pagamentos:
            mult = pagamentos[base].get(cont, 0)
            if mult > 0:
                premio = aposta_linha * mult
                total += premio
                linhas_ganhadoras.append({
                    "linha": num_linha,
                    "simbolo": base,
                    "quantidade": cont,
                    "multiplicador": mult,
                    "premio": premio
                })

    return total, linhas_ganhadoras

# ─────────────────────────────────────────────
#  3. HTML DA INTERFACE
# ─────────────────────────────────────────────

HTML = '''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Slot Math Simulator 5</title>
<style>
* { margin:0; padding:0; box-sizing:border-box; }
body { font-family: 'Segoe UI', sans-serif; background: #0d0d1a; color: white; min-height: 100vh; }

.header { background: linear-gradient(135deg, #1a1a2e, #16213e); padding: 16px 24px; display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #333; }
.header h1 { font-size: 20px; color: #FFD700; }
.header .badge { background: #2ecc71; color: white; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: bold; }

.container { max-width: 1100px; margin: 0 auto; padding: 20px; display: grid; grid-template-columns: 1fr 320px; gap: 20px; }

.slot-area { display: flex; flex-direction: column; gap: 16px; }

.model-selector { background: #16213e; border-radius: 12px; padding: 16px; border: 1px solid #333; }
.model-selector h3 { font-size: 13px; color: #aaa; margin-bottom: 12px; text-transform: uppercase; letter-spacing: 1px; }
.model-btns { display: flex; gap: 8px; }
.model-btn { flex: 1; padding: 10px; border-radius: 8px; border: 1px solid #444; background: #1a1a2e; color: #aaa; cursor: pointer; font-size: 13px; transition: all 0.2s; text-align: center; }
.model-btn:hover { border-color: #FFD700; color: #FFD700; }
.model-btn.active { background: #FFD700; color: #1a1a2e; border-color: #FFD700; font-weight: bold; }
.model-info { margin-top: 10px; font-size: 12px; color: #888; }

.slot-machine { background: #16213e; border-radius: 16px; padding: 24px; border: 2px solid #333; }
.slot-title { text-align: center; font-size: 22px; font-weight: bold; color: #FFD700; margin-bottom: 20px; }

.reels { display: flex; gap: 8px; justify-content: center; margin-bottom: 20px; }
.reel { background: #0d0d1a; border-radius: 10px; border: 2px solid #444; width: 90px; overflow: hidden; }
.reel-inner { display: flex; flex-direction: column; }
.cell { height: 72px; display: flex; align-items: center; justify-content: center; font-size: 32px; border-bottom: 1px solid #222; transition: all 0.3s; }
.cell:last-child { border-bottom: none; }
.cell.win { background: rgba(255, 215, 0, 0.15); }
.cell.center { border: 2px solid #FFD700; border-radius: 4px; }

.payline { border: 2px dashed #FFD700; opacity: 0.3; height: 2px; width: 100%; margin: -36px 0; position: relative; z-index: 10; pointer-events: none; }

.controls { display: flex; gap: 12px; align-items: center; justify-content: center; }
.bet-control { display: flex; align-items: center; gap: 8px; background: #1a1a2e; padding: 8px 16px; border-radius: 8px; border: 1px solid #444; }
.bet-control label { font-size: 12px; color: #888; }
.bet-control input { background: none; border: none; color: #FFD700; font-size: 16px; font-weight: bold; width: 60px; text-align: center; outline: none; }
.bet-btn { background: #333; border: none; color: white; width: 28px; height: 28px; border-radius: 6px; cursor: pointer; font-size: 16px; }
.bet-btn:hover { background: #555; }

.spin-btn { padding: 14px 40px; background: #FFD700; color: #1a1a2e; border: none; border-radius: 10px; font-size: 18px; font-weight: bold; cursor: pointer; transition: all 0.2s; letter-spacing: 1px; }
.spin-btn:hover { background: #ffc107; transform: scale(1.03); }
.spin-btn:active { transform: scale(0.97); }
.spin-btn:disabled { background: #555; color: #888; cursor: not-allowed; transform: none; }

.result-area { min-height: 48px; text-align: center; padding: 10px; border-radius: 8px; margin-top: 8px; }
.result-win { background: rgba(46, 204, 113, 0.15); border: 1px solid #2ecc71; color: #2ecc71; font-size: 18px; font-weight: bold; }
.result-lose { background: rgba(231, 76, 60, 0.1); border: 1px solid #444; color: #888; font-size: 14px; }
.result-bigwin { background: rgba(255, 215, 0, 0.2); border: 2px solid #FFD700; color: #FFD700; font-size: 22px; font-weight: bold; animation: pulse 0.5s ease-in-out 3; }
@keyframes pulse { 0%,100%{transform:scale(1)} 50%{transform:scale(1.05)} }

.sidebar { display: flex; flex-direction: column; gap: 16px; }

.stats-card { background: #16213e; border-radius: 12px; padding: 16px; border: 1px solid #333; }
.stats-card h3 { font-size: 13px; color: #aaa; margin-bottom: 12px; text-transform: uppercase; letter-spacing: 1px; }
.stat-row { display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px solid #222; font-size: 14px; }
.stat-row:last-child { border-bottom: none; }
.stat-label { color: #888; }
.stat-value { font-weight: bold; color: white; }
.stat-value.positive { color: #2ecc71; }
.stat-value.negative { color: #e74c3c; }
.stat-value.gold { color: #FFD700; }

.saldo-display { text-align: center; padding: 16px; background: #1a1a2e; border-radius: 10px; margin-bottom: 12px; border: 1px solid #333; }
.saldo-label { font-size: 12px; color: #888; text-transform: uppercase; letter-spacing: 1px; }
.saldo-valor { font-size: 32px; font-weight: bold; color: #FFD700; }

.rtp-bar { margin-top: 8px; }
.rtp-bar-label { display: flex; justify-content: space-between; font-size: 12px; color: #888; margin-bottom: 4px; }
.rtp-bar-bg { background: #333; border-radius: 4px; height: 8px; }
.rtp-bar-fill { height: 8px; border-radius: 4px; background: #3498db; transition: width 0.5s; }

.historico { max-height: 280px; overflow-y: auto; }
.historico-item { display: flex; justify-content: space-between; align-items: center; padding: 7px 10px; border-radius: 6px; margin-bottom: 4px; font-size: 13px; }
.historico-item.win { background: rgba(46, 204, 113, 0.1); border: 1px solid rgba(46,204,113,0.2); }
.historico-item.lose { background: rgba(255,255,255,0.03); border: 1px solid #222; }
.historico-item.bigwin { background: rgba(255, 215, 0, 0.1); border: 1px solid rgba(255,215,0,0.3); }
.hist-rodada { color: #666; min-width: 28px; }
.hist-valor { font-weight: bold; }
.hist-valor.positive { color: #2ecc71; }
.hist-valor.negative { color: #e74c3c; }
.hist-valor.gold { color: #FFD700; }

.footer { text-align: center; padding: 16px; color: #555; font-size: 12px; border-top: 1px solid #222; margin-top: 20px; }

::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: #1a1a2e; }
::-webkit-scrollbar-thumb { background: #444; border-radius: 2px; }
</style>
</head>
<body>

<div class="header">
  <h1>🎰 Slot Math Simulator 5</h1>
  <span class="badge">Portfólio iGaming — Gleuson Paiva</span>
</div>

<div class="container">
  <div class="slot-area">

    <div class="model-selector">
      <h3>Math Model</h3>
      <div class="model-btns">
        <div class="model-btn active" onclick="setModel('conservador', this)">
          🔵 Crystal Valley<br><small>Baixa volatilidade</small>
        </div>
        <div class="model-btn" onclick="setModel('equilibrado', this)">
          🟢 Dragon Reels<br><small>Volatilidade média</small>
        </div>
        <div class="model-btn" onclick="setModel('agressivo', this)">
          🔴 Thunder Strike<br><small>Alta volatilidade</small>
        </div>
      </div>
      <div class="model-info" id="model-info">RTP alvo: ~50% · Baixa volatilidade · Sem bônus, sem jackpot</div>
    </div>

    <div class="slot-machine">
      <div class="slot-title" id="game-title">Crystal Valley</div>

      <div class="reels" id="reels">
        <!-- 5 rolos, 3 células cada -->
        <div class="reel" id="reel-0">
          <div class="reel-inner">
            <div class="cell" id="r0c0">🍒</div>
            <div class="cell center" id="r0c1">🍋</div>
            <div class="cell" id="r0c2">🍊</div>
          </div>
        </div>
        <div class="reel" id="reel-1">
          <div class="reel-inner">
            <div class="cell" id="r1c0">⭐</div>
            <div class="cell center" id="r1c1">💎</div>
            <div class="cell" id="r1c2">7️⃣</div>
          </div>
        </div>
        <div class="reel" id="reel-2">
          <div class="reel-inner">
            <div class="cell" id="r2c0">🍒</div>
            <div class="cell center" id="r2c1">🍋</div>
            <div class="cell" id="r2c2">🍊</div>
          </div>
        </div>
        <div class="reel" id="reel-3">
          <div class="reel-inner">
            <div class="cell" id="r3c0">⭐</div>
            <div class="cell center" id="r3c1">💎</div>
            <div class="cell" id="r3c2">7️⃣</div>
          </div>
        </div>
        <div class="reel" id="reel-4">
          <div class="reel-inner">
            <div class="cell" id="r4c0">🍒</div>
            <div class="cell center" id="r4c1">🍋</div>
            <div class="cell" id="r4c2">🍊</div>
          </div>
        </div>
      </div>

      <div class="controls">
        <div class="bet-control">
          <label>Aposta</label>
          <button class="bet-btn" onclick="changeBet(-1)">−</button>
          <input type="text" id="bet-input" value="10" readonly>
          <button class="bet-btn" onclick="changeBet(1)">+</button>
        </div>
        <button class="spin-btn" id="spin-btn" onclick="spin()">GIRAR</button>
      </div>

      <div class="result-area" id="result-area"></div>
    </div>

  </div>

  <div class="sidebar">
    <div class="stats-card">
      <div class="saldo-display">
        <div class="saldo-label">Saldo</div>
        <div class="saldo-valor" id="saldo">R$ 1.000,00</div>
      </div>
      <h3>Estatísticas da Sessão</h3>
      <div class="stat-row">
        <span class="stat-label">Rodadas</span>
        <span class="stat-value" id="stat-rodadas">0</span>
      </div>
      <div class="stat-row">
        <span class="stat-label">Total apostado</span>
        <span class="stat-value" id="stat-apostado">R$ 0,00</span>
      </div>
      <div class="stat-row">
        <span class="stat-label">Total ganho</span>
        <span class="stat-value positive" id="stat-ganho">R$ 0,00</span>
      </div>
      <div class="stat-row">
        <span class="stat-label">Lucro/Prejuízo</span>
        <span class="stat-value" id="stat-lucro">R$ 0,00</span>
      </div>
      <div class="stat-row">
        <span class="stat-label">RTP da sessão</span>
        <span class="stat-value gold" id="stat-rtp">0.00%</span>
      </div>
      <div class="rtp-bar">
        <div class="rtp-bar-label">
          <span>0%</span>
          <span id="rtp-bar-label">RTP: 0%</span>
          <span>100%</span>
        </div>
        <div class="rtp-bar-bg">
          <div class="rtp-bar-fill" id="rtp-bar" style="width:0%"></div>
        </div>
      </div>
    </div>

    <div class="stats-card">
      <h3>Histórico</h3>
      <div class="historico" id="historico"></div>
    </div>
  </div>
</div>

<div class="footer">
  Slot Math Simulator 5 · Portfólio Game Math Design · github.com/GleusonPaiva · Projeto 5 de 5
</div>

<script>
let currentModel = 'conservador';
let betValue = 10;
let spinning = false;

const modelInfos = {
  conservador: 'RTP alvo: ~50% · Baixa volatilidade · Paga com frequência',
  equilibrado: 'RTP alvo: ~35% · Volatilidade média · Com bônus e Wild',
  agressivo: 'RTP alvo: ~37% · Alta volatilidade · Jackpot explosivo'
};

const modelTitles = {
  conservador: 'Crystal Valley',
  equilibrado: 'Dragon Reels',
  agressivo: 'Thunder Strike'
};

function setModel(model, btn) {
  currentModel = model;
  document.querySelectorAll('.model-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  document.getElementById('model-info').textContent = modelInfos[model];
  document.getElementById('game-title').textContent = modelTitles[model];
}

function changeBet(delta) {
  const bets = [1, 2, 5, 10, 20, 50, 100];
  const idx = bets.indexOf(betValue);
  const newIdx = Math.max(0, Math.min(bets.length-1, idx + delta));
  betValue = bets[newIdx];
  document.getElementById('bet-input').value = betValue;
}

function animateReels(grade, callback) {
  const symbols = ['🍒','🍋','🍊','⭐','💎','7️⃣','🃏','🌟'];
  let completed = 0;
  
  for (let r = 0; r < 5; r++) {
    let ticks = 8 + r * 3;
    let count = 0;
    
    const interval = setInterval(() => {
      for (let c = 0; c < 3; c++) {
        const cell = document.getElementById(`r${r}c${c}`);
        cell.textContent = symbols[Math.floor(Math.random() * symbols.length)];
      }
      count++;
      if (count >= ticks) {
        clearInterval(interval);
        for (let c = 0; c < 3; c++) {
          document.getElementById(`r${r}c${c}`).textContent = grade[r][c];
        }
        completed++;
        if (completed === 5) callback();
      }
    }, 80);
  }
}

function highlightWins(linhasGanhadoras, grade) {
  document.querySelectorAll('.cell').forEach(c => c.classList.remove('win'));
  linhasGanhadoras.forEach(linha => {
    const padrao = [
      [1,1,1,1,1],[0,0,0,0,0],[2,2,2,2,2],
      [0,1,2,1,0],[2,1,0,1,2],[0,0,1,2,2],
      [2,2,1,0,0],[1,0,0,0,1],[1,2,2,2,1],[0,1,0,1,0]
    ][linha.linha - 1];
    for (let r = 0; r < 5; r++) {
      document.getElementById(`r${r}c${padrao[r]}`).classList.add('win');
    }
  });
}

async function spin() {
  if (spinning) return;
  spinning = true;
  document.getElementById('spin-btn').disabled = true;
  document.getElementById('result-area').className = 'result-area';
  document.getElementById('result-area').textContent = '';

  const response = await fetch('/spin', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({model: currentModel, aposta: betValue})
  });
  const data = await response.json();

  animateReels(data.grade, () => {
    if (data.linhas_ganhadoras.length > 0) {
      highlightWins(data.linhas_ganhadoras, data.grade);
    }

    const resultArea = document.getElementById('result-area');
    if (data.premio > 0) {
      const mult = data.premio / betValue;
      if (mult >= 50) {
        resultArea.className = 'result-area result-bigwin';
        resultArea.textContent = `🏆 MEGA WIN! +R$ ${data.premio.toFixed(2)} (${mult.toFixed(0)}x)`;
      } else if (mult >= 10) {
        resultArea.className = 'result-area result-bigwin';
        resultArea.textContent = `🎉 BIG WIN! +R$ ${data.premio.toFixed(2)} (${mult.toFixed(0)}x)`;
      } else {
        resultArea.className = 'result-area result-win';
        resultArea.textContent = `✅ Ganhou! +R$ ${data.premio.toFixed(2)}`;
      }
    } else {
      resultArea.className = 'result-area result-lose';
      resultArea.textContent = 'Sem prêmio desta vez...';
    }

    updateStats(data.sessao);
    addHistorico(data);
    spinning = false;
    document.getElementById('spin-btn').disabled = false;
  });
}

function updateStats(sessao) {
  document.getElementById('saldo').textContent = `R$ ${sessao.saldo.toFixed(2).replace('.',',')}`;
  document.getElementById('stat-rodadas').textContent = sessao.rodadas;
  document.getElementById('stat-apostado').textContent = `R$ ${sessao.total_apostado.toFixed(2)}`;
  document.getElementById('stat-ganho').textContent = `R$ ${sessao.total_ganho.toFixed(2)}`;
  
  const lucro = sessao.total_ganho - sessao.total_apostado;
  const lucroEl = document.getElementById('stat-lucro');
  lucroEl.textContent = `R$ ${lucro.toFixed(2)}`;
  lucroEl.className = `stat-value ${lucro >= 0 ? 'positive' : 'negative'}`;

  const rtp = sessao.total_apostado > 0 ? (sessao.total_ganho / sessao.total_apostado * 100) : 0;
  document.getElementById('stat-rtp').textContent = `${rtp.toFixed(2)}%`;
  document.getElementById('rtp-bar').style.width = `${Math.min(rtp, 100)}%`;
  document.getElementById('rtp-bar-label').textContent = `RTP: ${rtp.toFixed(1)}%`;

  const bar = document.getElementById('rtp-bar');
  bar.style.background = rtp > 95 ? '#2ecc71' : rtp > 50 ? '#3498db' : '#e74c3c';
}

function addHistorico(data) {
  const hist = document.getElementById('historico');
  const item = document.createElement('div');
  const mult = data.premio / betValue;
  
  let cls = 'lose';
  if (data.premio > 0) cls = mult >= 10 ? 'bigwin' : 'win';
  
  item.className = `historico-item ${cls}`;
  item.innerHTML = `
    <span class="hist-rodada">#${data.sessao.rodadas}</span>
    <span>${data.grade[0][1]}${data.grade[1][1]}${data.grade[2][1]}${data.grade[3][1]}${data.grade[4][1]}</span>
    <span class="hist-valor ${data.premio > 0 ? (mult >= 10 ? 'gold' : 'positive') : 'negative'}">
      ${data.premio > 0 ? '+' : ''}R$ ${(data.premio - betValue).toFixed(2)}
    </span>
  `;
  hist.insertBefore(item, hist.firstChild);
  if (hist.children.length > 50) hist.removeChild(hist.lastChild);
}

document.addEventListener('keydown', (e) => {
  if (e.code === 'Space') { e.preventDefault(); spin(); }
});
</script>
</body>
</html>'''

# ─────────────────────────────────────────────
#  4. ROTAS DA API
# ─────────────────────────────────────────────

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/spin', methods=['POST'])
def spin():
    data = request.get_json()
    model_key = data.get('model', 'conservador')
    aposta = float(data.get('aposta', 10))

    if sessao['saldo'] < aposta:
        return jsonify({"erro": "Saldo insuficiente"})

    grade = girar(model_key)
    premio, linhas_ganhadoras = calcular_premio(grade, model_key, aposta / 10)

    sessao['saldo'] -= aposta
    sessao['saldo'] += premio
    sessao['total_apostado'] += aposta
    sessao['total_ganho'] += premio
    sessao['rodadas'] += 1
    sessao['model_atual'] = model_key

    return jsonify({
        "grade": grade,
        "premio": premio,
        "linhas_ganhadoras": linhas_ganhadoras,
        "sessao": {
            "saldo": sessao['saldo'],
            "total_apostado": sessao['total_apostado'],
            "total_ganho": sessao['total_ganho'],
            "rodadas": sessao['rodadas'],
        }
    })

@app.route('/reset', methods=['POST'])
def reset():
    sessao['saldo'] = 1000.0
    sessao['total_apostado'] = 0.0
    sessao['total_ganho'] = 0.0
    sessao['rodadas'] = 0
    sessao['historico'] = []
    return jsonify({"ok": True})

if __name__ == '__main__':
    print("\n" + "="*55)
    print("  🎰 SLOT MATH SIMULATOR 5 — Interface Visual")
    print("="*55)
    print("\n  Acesse no navegador:")
    print("  → http://localhost:5000")
    print("\n  Pressione CTRL+C para encerrar")
    print("="*55 + "\n")
    app.run(debug=False, port=5000)
