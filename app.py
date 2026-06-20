"""
================================================================
  HOSTING BY HOAINAM  -  Python Bot/Web Hosting Panel
  Giống bot-hosting.net | Uptime 24/24 | Upload & chạy Python
================================================================
"""
import os
import sys
import json
import time
import signal
import sqlite3
import secrets
import hashlib
import subprocess
import threading
from datetime import datetime, timezone
from functools import wraps

try:
    import psutil
    HAS_PSUTIL = True
except Exception:
    HAS_PSUTIL = False

# ===== TÀI NGUYÊN NHÚNG (giao diện + logo trong 1 file) =====
import base64 as _b64
from jinja2 import DictLoader as _DictLoader
CSS = ":root{\n  --bg:#0a0e17; --bg2:#0f1422; --card:#141b2d; --card2:#1a2236; --card3:#202a42;\n  --line:#2a3550; --line2:#36446a; --txt:#eef2fb; --muted:#94a1bf; --muted2:#6b7796;\n  --pri:#6d5efc; --pri2:#9b6dff; --ok:#2bd99a; --warn:#ffb020; --err:#ff5d6c; --info:#3da9fc;\n  --glow:0 0 28px rgba(109,94,252,.4); --radius:16px;\n}\n*{box-sizing:border-box;margin:0;padding:0}\nhtml{font-size:16px}\nbody{\n  font-family:'Inter','Segoe UI',system-ui,-apple-system,sans-serif;\n  background:\n    radial-gradient(1400px 700px at 85% -15%,rgba(155,109,255,.16),transparent),\n    radial-gradient(1000px 600px at -10% 110%,rgba(43,217,154,.09),transparent),\n    var(--bg);\n  color:var(--txt);min-height:100vh;line-height:1.55;\n  -webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;\n}\na{color:inherit;text-decoration:none}\n.container{max-width:1240px;margin:0 auto;padding:0 24px;width:100%}\n@media(max-width:600px){.container{padding:0 16px}}\n\n/* NAV */\n.nav{position:sticky;top:0;z-index:50;backdrop-filter:blur(16px);\n  background:rgba(10,14,23,.8);border-bottom:1px solid var(--line)}\n.nav-in{display:flex;align-items:center;justify-content:space-between;height:70px;gap:14px}\n.logo{display:flex;align-items:center;gap:12px;font-weight:800;font-size:20px;letter-spacing:-.3px}\n.logo .dot{width:38px;height:38px;border-radius:12px;\n  background:linear-gradient(135deg,var(--pri),var(--pri2));\n  display:grid;place-items:center;font-size:19px;box-shadow:var(--glow)}\n.logo-img{width:40px;height:40px;border-radius:11px;box-shadow:var(--glow)}\n.logo-img.big{width:76px;height:76px;border-radius:20px}\n.logo b{background:linear-gradient(90deg,#fff,#c9bdff);-webkit-background-clip:text;background-clip:text;color:transparent}\n.nav-links{display:flex;align-items:center;gap:6px;flex-wrap:wrap}\n.nav-links a,.nav-links .me{padding:9px 15px;border-radius:11px;font-size:14.5px;font-weight:500;color:var(--muted);transition:.18s;white-space:nowrap}\n.nav-links a:hover{color:#fff;background:var(--card2)}\n.nav-links .me{color:var(--txt);background:var(--card);font-weight:600}\n.badge-admin{background:linear-gradient(135deg,var(--warn),#ff7a45)!important;color:#1a1200!important;font-weight:700!important}\n\n/* BUTTONS */\n.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;cursor:pointer;\n  padding:11px 20px;border-radius:12px;font-size:14.5px;font-weight:600;transition:.18s;\n  background:var(--card3);color:var(--txt);border:1px solid var(--line2);font-family:inherit}\n.btn:hover{transform:translateY(-1px);border-color:var(--pri);box-shadow:0 6px 18px rgba(0,0,0,.3)}\n.btn:active{transform:translateY(0)}\n.btn-pri{background:linear-gradient(135deg,var(--pri),var(--pri2));border:none;box-shadow:var(--glow);color:#fff}\n.btn-ok{background:linear-gradient(135deg,#16a877,var(--ok));border:none;color:#022416}\n.btn-warn{background:linear-gradient(135deg,#c9870f,var(--warn));border:none;color:#1a1200}\n.btn-err{background:linear-gradient(135deg,#c23545,var(--err));border:none;color:#fff}\n.btn-ghost{background:transparent}\n.btn-sm{padding:8px 14px;font-size:13px;border-radius:10px}\n.btn-block{width:100%}\n\n/* CARDS */\n.card{background:linear-gradient(180deg,var(--card),var(--bg2));border:1px solid var(--line);\n  border-radius:var(--radius);padding:26px}\n.grid{display:grid;gap:18px}\n.cols-2{grid-template-columns:repeat(2,1fr)}\n.cols-3{grid-template-columns:repeat(3,1fr)}\n.cols-4{grid-template-columns:repeat(4,1fr)}\n@media(max-width:900px){.cols-4{grid-template-columns:1fr 1fr}.cols-3{grid-template-columns:1fr 1fr}}\n@media(max-width:560px){.cols-2,.cols-3,.cols-4{grid-template-columns:1fr}}\n\n/* AUTH */\n.auth-wrap{min-height:calc(100vh - 70px);display:grid;place-items:center;padding:40px 18px}\n.auth-card{width:100%;max-width:440px;background:linear-gradient(180deg,var(--card),var(--bg2));\n  border:1px solid var(--line);border-radius:24px;padding:40px;box-shadow:0 40px 100px rgba(0,0,0,.55)}\n.auth-card h1{font-size:27px;margin-bottom:8px;letter-spacing:-.5px}\n.auth-card p.sub{color:var(--muted);font-size:15px;margin-bottom:28px}\n.field{margin-bottom:18px}\n.field label{display:block;font-size:13.5px;color:var(--muted);margin-bottom:8px;font-weight:500}\n.field input,.field select,.field textarea{width:100%;padding:14px 16px;border-radius:13px;border:1px solid var(--line2);\n  background:var(--bg);color:var(--txt);font-size:15.5px;outline:none;transition:.18s;font-family:inherit}\n.field input:focus,.field select:focus,.field textarea:focus{border-color:var(--pri);box-shadow:0 0 0 3px rgba(109,94,252,.22)}\n.field .hint{font-size:13px;color:var(--muted2);margin-top:8px;line-height:1.5}\n.pw-wrap{position:relative}\n.pw-wrap input{padding-right:50px}\n.pw-eye{position:absolute;right:8px;top:50%;transform:translateY(-50%);width:38px;height:38px;\n  display:grid;place-items:center;cursor:pointer;color:var(--muted);border-radius:9px;font-size:19px;user-select:none;transition:.15s}\n.pw-eye:hover{color:#fff;background:var(--card2)}\n.auth-foot{text-align:center;margin-top:22px;color:var(--muted);font-size:14.5px}\n.auth-foot a{color:var(--pri2);font-weight:600}\n\n/* FLASH */\n.flash{padding:14px 18px;border-radius:13px;margin-bottom:16px;font-size:14.5px;border:1px solid;display:flex;gap:10px;align-items:center}\n.flash.ok{background:rgba(43,217,154,.12);border-color:rgba(43,217,154,.4);color:#84f0c5}\n.flash.error{background:rgba(255,93,108,.12);border-color:rgba(255,93,108,.4);color:#ff9aa4}\n\n/* STAT */\n.stat{padding:24px;position:relative;overflow:hidden}\n.stat .lbl{color:var(--muted);font-size:13.5px;font-weight:500}\n.stat .num{font-size:34px;font-weight:800;margin-top:8px;letter-spacing:-1px;\n  background:linear-gradient(90deg,#fff,#bcccff);-webkit-background-clip:text;background-clip:text;color:transparent}\n.stat .ic{font-size:26px;position:absolute;top:22px;right:22px;opacity:.85}\n\n/* BOT ITEM */\n.bot{display:flex;align-items:center;justify-content:space-between;gap:16px;\n  padding:20px 22px;border:1px solid var(--line);border-radius:var(--radius);\n  background:linear-gradient(180deg,var(--card),var(--bg2));margin-bottom:14px;flex-wrap:wrap;transition:.18s}\n.bot:hover{border-color:var(--line2);transform:translateY(-1px)}\n.bot .info{display:flex;align-items:center;gap:16px;min-width:0;flex:1}\n.bot .avatar{width:52px;height:52px;border-radius:15px;display:grid;place-items:center;\n  font-size:25px;background:linear-gradient(135deg,#2a3450,#1b2236);flex-shrink:0;border:1px solid var(--line2)}\n.bot .name{font-weight:700;font-size:16.5px;display:flex;align-items:center;gap:10px;flex-wrap:wrap}\n.bot .meta{color:var(--muted);font-size:13px;margin-top:5px}\n.bot .actions{display:flex;gap:8px;flex-wrap:wrap}\n.dot-st{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px}\n.run{background:var(--ok);box-shadow:0 0 10px var(--ok)}\n.stop{background:var(--muted2)}\n.pill{display:inline-flex;align-items:center;padding:5px 12px;border-radius:20px;font-size:12.5px;font-weight:600}\n.pill.run{background:rgba(43,217,154,.15);color:#84f0c5}\n.pill.stop{background:rgba(140,151,179,.15);color:var(--muted)}\n\n/* SECTION */\n.sec-title{display:flex;align-items:center;justify-content:space-between;margin:30px 0 18px;gap:14px;flex-wrap:wrap}\n.sec-title h2{font-size:21px;letter-spacing:-.4px}\n.page-head h1{font-size:28px;letter-spacing:-.6px}\n.page-head p{color:var(--muted);margin-top:6px;font-size:15px}\n.empty{text-align:center;padding:64px 24px;color:var(--muted)}\n.empty .big{font-size:54px;margin-bottom:14px}\n.empty h3{font-size:20px;color:var(--txt)}\n\n/* TABLE */\n.tbl-wrap{overflow-x:auto;border-radius:var(--radius);border:1px solid var(--line)}\ntable{width:100%;border-collapse:collapse;font-size:14.5px;min-width:600px}\nth,td{padding:14px 16px;text-align:left;border-bottom:1px solid var(--line)}\nth{background:var(--card2);color:var(--muted);font-weight:600;font-size:12.5px;text-transform:uppercase;letter-spacing:.5px}\ntr:last-child td{border-bottom:none}\ntr:hover td{background:rgba(255,255,255,.02)}\n\n/* ===== BOT DETAIL LAYOUT (sidebar like bot-hosting.net) ===== */\n.detail{display:grid;grid-template-columns:240px 1fr;gap:22px;margin-top:8px;align-items:start}\n@media(max-width:820px){.detail{grid-template-columns:1fr}}\n.side{background:linear-gradient(180deg,var(--card),var(--bg2));border:1px solid var(--line);\n  border-radius:var(--radius);padding:14px;position:sticky;top:86px}\n@media(max-width:820px){.side{position:static}}\n.side .bot-head{padding:12px 12px 16px;border-bottom:1px solid var(--line);margin-bottom:10px}\n.side .bot-head .nm{font-weight:700;font-size:16px;word-break:break-word}\n.side .bot-head .st{margin-top:8px}\n.tab-btn{display:flex;align-items:center;gap:11px;width:100%;padding:12px 14px;border-radius:11px;\n  background:transparent;border:none;color:var(--muted);font-size:14.5px;font-weight:600;cursor:pointer;\n  text-align:left;transition:.15s;font-family:inherit;margin-bottom:3px}\n.tab-btn:hover{background:var(--card2);color:#fff}\n.tab-btn.active{background:linear-gradient(135deg,rgba(109,94,252,.22),rgba(155,109,255,.12));color:#fff;\n  box-shadow:inset 0 0 0 1px rgba(109,94,252,.35)}\n.tab-btn .i{font-size:17px}\n.pane{display:none}\n.pane.active{display:block;animation:fade .25s ease}\n@keyframes fade{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}\n\n/* control bar */\n.ctrlbar{display:flex;gap:9px;flex-wrap:wrap;align-items:center;margin-bottom:18px}\n\n/* resource bars + charts */\n.metric{margin-bottom:16px}\n.metric .top{display:flex;justify-content:space-between;font-size:14px;margin-bottom:7px}\n.metric .top b{font-weight:700}\n.bar{height:11px;border-radius:20px;background:var(--bg);overflow:hidden;border:1px solid var(--line2)}\n.bar > span{display:block;height:100%;border-radius:20px;transition:width .5s ease;width:0}\n.bar .cpu{background:linear-gradient(90deg,var(--pri),var(--pri2))}\n.bar .ram{background:linear-gradient(90deg,#16a877,var(--ok))}\n.bar .hot{background:linear-gradient(90deg,#c9870f,var(--err))!important}\n.spark{width:100%;height:130px;display:block;background:#05070d;border:1px solid var(--line2);border-radius:13px}\n.chart-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:16px}\n@media(max-width:640px){.chart-grid{grid-template-columns:1fr}}\n\n/* CONSOLE */\n.console{background:#05070d;border:1px solid var(--line2);border-radius:14px;padding:18px;\n  font-family:'SF Mono','JetBrains Mono',Consolas,monospace;font-size:13px;line-height:1.6;color:#a8eecb;\n  height:54vh;min-height:340px;overflow:auto;white-space:pre-wrap;word-break:break-word}\n\n/* FILE MANAGER */\n.fm-bar{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:16px;flex-wrap:wrap}\n.file-row{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:13px 16px;\n  border:1px solid var(--line);border-radius:12px;background:var(--card2);margin-bottom:9px;transition:.15s}\n.file-row:hover{border-color:var(--line2)}\n.file-row .fn{display:flex;align-items:center;gap:12px;min-width:0}\n.file-row .fn .ico{font-size:20px;flex-shrink:0}\n.file-row .fn .nm{font-weight:600;font-size:14.5px;word-break:break-all}\n.file-row .fn .sz{color:var(--muted2);font-size:12.5px}\n.file-row .fa{display:flex;gap:7px;flex-shrink:0}\n.tag-main{font-size:11px;background:rgba(109,94,252,.2);color:#c3b8ff;padding:3px 9px;border-radius:20px;font-weight:700}\n.drop{border:2px dashed var(--line2);border-radius:14px;padding:26px;text-align:center;color:var(--muted);\n  background:var(--bg2);transition:.18s;cursor:pointer}\n.drop:hover{border-color:var(--pri);color:#fff}\n\n/* MODAL */\n.modal{position:fixed;inset:0;background:rgba(0,0,0,.66);backdrop-filter:blur(5px);\n  display:none;place-items:center;z-index:100;padding:20px}\n.modal.show{display:grid}\n.modal-card{width:100%;max-width:460px;background:linear-gradient(180deg,var(--card),var(--bg2));\n  border:1px solid var(--line2);border-radius:22px;padding:30px;max-height:90vh;overflow:auto}\n.modal-card h3{margin-bottom:20px;font-size:20px}\n.x{float:right;cursor:pointer;color:var(--muted);font-size:24px;line-height:1}\n.x:hover{color:#fff}\n.row{display:flex;gap:10px;align-items:center}\n.plan-tag{display:inline-flex;align-items:center;gap:6px;padding:6px 14px;border-radius:20px;\n  font-size:13px;font-weight:700;border:1px solid var(--line2)}\n.code-edit{width:100%;height:46vh;min-height:300px;background:#05070d;color:#a8eecb;border:1px solid var(--line2);\n  border-radius:13px;padding:16px;font-family:'SF Mono',Consolas,monospace;font-size:13px;line-height:1.55;resize:vertical;outline:none}\n"
FAVICON_B64 = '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'
TEMPLATES = {'base.html': '<!DOCTYPE html>\n<html lang="vi">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<meta name="theme-color" content="#0a0e17">\n<title>{% block title %}Hosting By HoaiNam{% endblock %}</title>\n<link rel="icon" type="image/png" href="{{ url_for(\'static\', filename=\'img/favicon.png\') }}">\n<link rel="apple-touch-icon" href="{{ url_for(\'static\', filename=\'img/favicon.png\') }}">\n<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">\n<link rel="stylesheet" href="{{ url_for(\'static\', filename=\'css/style.css\') }}">\n</head>\n<body>\n{% if session.get(\'uid\') %}\n<nav class="nav"><div class="container nav-in">\n  <a href="{{ url_for(\'dashboard\') }}" class="logo">\n    <img src="{{ url_for(\'static\', filename=\'img/favicon.png\') }}" class="logo-img" alt="logo">\n    <span>Hosting By <b>HoaiNam</b></span>\n  </a>\n  <div class="nav-links">\n    <a href="{{ url_for(\'dashboard\') }}">📊 Bảng điều khiển</a>\n    <a href="{{ url_for(\'account\') }}">⚙️ Tài khoản</a>\n    {% if session.get(\'is_admin\') %}<a href="{{ url_for(\'admin\') }}" class="badge-admin">👑 Admin</a>{% endif %}\n    <span class="me">👤 {{ session.get(\'username\') }}</span>\n    <a href="{{ url_for(\'logout\') }}">🚪 Thoát</a>\n  </div>\n</div></nav>\n{% endif %}\n<main class="container" style="padding-top:24px;padding-bottom:50px">\n  {% with msgs = get_flashed_messages(with_categories=true) %}\n    {% for cat,msg in msgs %}<div class="flash {{ cat }}">{{ msg }}</div>{% endfor %}\n  {% endwith %}\n  {% block body %}{% endblock %}\n</main>\n{% block scripts %}{% endblock %}\n</body>\n</html>\n', 'login.html': '{% extends "base.html" %}\n{% block title %}Đăng nhập - Hosting By HoaiNam{% endblock %}\n{% block body %}\n<div class="auth-wrap">\n  <div class="auth-card">\n    <div class="logo" style="justify-content:center;margin-bottom:18px;flex-direction:column;gap:12px">\n      <img src="{{ url_for(\'static\', filename=\'img/favicon.png\') }}" class="logo-img big" alt="logo">\n      <span>Hosting By <b>HoaiNam</b></span>\n    </div>\n    <h1>Đăng nhập</h1>\n    <p class="sub">Chào mừng quay lại! Quản lý bot & web hosting của bạn.</p>\n    <form method="post">\n      <div class="field">\n        <label>Tên tài khoản</label>\n        <input name="username" placeholder="vd: hoainam" autofocus required>\n      </div>\n      <div class="field">\n        <label>Mật khẩu</label>\n        <div class="pw-wrap">\n          <input name="password" id="pw" type="password" placeholder="••••••••" required>\n          <span class="pw-eye" onclick="togglePw(\'pw\',this)">👁️</span>\n        </div>\n      </div>\n      <button class="btn btn-pri btn-block">🔓 Đăng nhập</button>\n    </form>\n    <div class="auth-foot">Chưa có tài khoản? <a href="{{ url_for(\'register\') }}">Tạo ngay</a></div>\n  </div>\n</div>\n<script>\nfunction togglePw(id,el){const i=document.getElementById(id);\n  if(i.type===\'password\'){i.type=\'text\';el.textContent=\'🙈\';}else{i.type=\'password\';el.textContent=\'👁️\';}}\n</script>\n{% endblock %}\n', 'register.html': '{% extends "base.html" %}\n{% block title %}Tạo tài khoản - Hosting By HoaiNam{% endblock %}\n{% block body %}\n<div class="auth-wrap">\n  <div class="auth-card">\n    <div class="logo" style="justify-content:center;margin-bottom:18px;flex-direction:column;gap:12px">\n      <img src="{{ url_for(\'static\', filename=\'img/favicon.png\') }}" class="logo-img big" alt="logo">\n      <span>Hosting By <b>HoaiNam</b></span>\n    </div>\n    <h1>Tạo tài khoản</h1>\n    <p class="sub">Chỉ cần tên tài khoản và mật khẩu — miễn phí, nhanh gọn.</p>\n    <form method="post">\n      <div class="field">\n        <label>Tên tài khoản</label>\n        <input name="username" placeholder="ít nhất 3 ký tự" autofocus required>\n      </div>\n      <div class="field">\n        <label>Mật khẩu</label>\n        <div class="pw-wrap">\n          <input name="password" id="pw" type="password" placeholder="ít nhất 4 ký tự" required>\n          <span class="pw-eye" onclick="togglePw(\'pw\',this)">👁️</span>\n        </div>\n      </div>\n      <button class="btn btn-pri btn-block">✨ Tạo tài khoản</button>\n    </form>\n    <div class="auth-foot">Đã có tài khoản? <a href="{{ url_for(\'login\') }}">Đăng nhập</a></div>\n  </div>\n</div>\n<script>\nfunction togglePw(id,el){const i=document.getElementById(id);\n  if(i.type===\'password\'){i.type=\'text\';el.textContent=\'🙈\';}else{i.type=\'password\';el.textContent=\'👁️\';}}\n</script>\n{% endblock %}\n', 'dashboard.html': '{% extends "base.html" %}\n{% block title %}Bảng điều khiển - Hosting By HoaiNam{% endblock %}\n{% block body %}\n\n{% set pl = limits %}\n<div class="grid cols-4" style="margin-bottom:8px">\n  <div class="card stat"><span class="ic">🤖</span><div class="lbl">Bot đã tạo</div><div class="num">{{ bots|length }}/{{ pl.max_bots }}</div></div>\n  <div class="card stat"><span class="ic">🟢</span><div class="lbl">Đang chạy</div><div class="num">{{ bots|selectattr(\'alive\')|list|length }}</div></div>\n  <div class="card stat"><span class="ic">💎</span><div class="lbl">Gói của bạn</div><div class="num" style="font-size:22px;margin-top:12px">{{ user[\'plan\'] }}</div></div>\n  <div class="card stat"><span class="ic">🧠</span><div class="lbl">RAM / CPU mỗi bot</div><div class="num" style="font-size:17px;margin-top:14px">{{ \'∞\' if pl.ram_mb==0 else pl.ram_mb~\'MB\' }} · {{ pl.cpu }}</div></div>\n</div>\n\n<div class="sec-title">\n  <h2>🚀 Bot & Web Hosting của bạn</h2>\n  {% if bots|length < pl.max_bots %}\n  <button class="btn btn-pri" onclick="document.getElementById(\'m\').classList.add(\'show\')">＋ Tạo mới / Upload</button>\n  {% else %}\n  <span class="plan-tag" style="color:var(--warn);border-color:var(--warn)">⚠ Đã đạt giới hạn gói {{ user[\'plan\'] }}</span>\n  {% endif %}\n</div>\n\n{% if bots %}\n  {% for b in bots %}\n  <div class="bot" data-bot="{{ b.id }}">\n    <div class="info">\n      <div class="avatar">{{ \'🟢\' if b.alive else \'⚫\' }}</div>\n      <div style="min-width:0">\n        <div class="name">{{ b.name }}\n          {% if b.alive %}<span class="pill run"><span class="dot-st run"></span>Online · <span class="up">{{ b.uptime }}</span></span>\n          {% else %}<span class="pill stop"><span class="dot-st stop"></span>Offline</span>{% endif %}\n        </div>\n        <div class="meta">📄 {{ b.main_file }} · 🔁 {{ b.restarts }} lần · 🆔 #{{ b.id }}</div>\n        {% if b.alive %}\n        <div style="margin-top:10px;max-width:340px">\n          <div class="metric" style="margin-bottom:8px">\n            <div class="top"><span>⚡ CPU</span><b><span class="cpuval">0</span>%</b></div>\n            <div class="bar"><span class="cpu" style="width:0%"></span></div>\n          </div>\n          <div class="metric" style="margin-bottom:0">\n            <div class="top"><span>🧠 RAM</span><b><span class="ramval">0</span> MB{% if pl.ram_mb %} / {{ pl.ram_mb }}{% endif %}</b></div>\n            <div class="bar"><span class="ram" style="width:0%"></span></div>\n          </div>\n        </div>\n        {% endif %}\n      </div>\n    </div>\n    <div class="actions">\n      {% if b.alive %}\n        <a href="{{ url_for(\'bot_stop\', bot_id=b.id) }}" class="btn btn-warn btn-sm">⏸ Dừng</a>\n        <a href="{{ url_for(\'bot_restart\', bot_id=b.id) }}" class="btn btn-sm">🔄 Restart</a>\n      {% else %}\n        <a href="{{ url_for(\'bot_start\', bot_id=b.id) }}" class="btn btn-ok btn-sm">▶ Chạy</a>\n      {% endif %}\n      <a href="{{ url_for(\'bot_detail\', bot_id=b.id) }}" class="btn btn-sm">⚙️ Quản lý</a>\n      <a href="{{ url_for(\'bot_delete\', bot_id=b.id) }}" class="btn btn-err btn-sm" onclick="return confirm(\'Xoá bot này?\')">🗑</a>\n    </div>\n  </div>\n  {% endfor %}\n{% else %}\n  <div class="card empty">\n    <div class="big">📦</div>\n    <h3>Chưa có bot nào</h3>\n    <p style="margin-top:6px">Nhấn "Tạo mới / Upload" để upload file Python (.py) hoặc .zip và chạy ngay 24/24.</p>\n  </div>\n{% endif %}\n\n<!-- MODAL UPLOAD -->\n<div class="modal" id="m">\n  <div class="modal-card">\n    <span class="x" onclick="document.getElementById(\'m\').classList.remove(\'show\')">✕</span>\n    <h3>🚀 Tạo Bot mới</h3>\n    <form method="post" action="{{ url_for(\'create_bot\') }}" enctype="multipart/form-data">\n      <div class="field">\n        <label>Tên bot</label>\n        <input name="name" placeholder="vd: Telegram Bot của tôi" autofocus required>\n        <div class="hint">Chỉ cần nhập tên — sau khi tạo, vào trang quản lý để upload file & chọn phiên bản Python.</div>\n      </div>\n      <div class="field">\n        <label>File (tuỳ chọn — có thể bỏ trống)</label>\n        <input name="file" type="file" accept=".py,.zip,.txt,.json,.js,.html,.css">\n        <div class="hint">Bỏ trống cũng được. Có thể upload .py, .zip hoặc nhiều file sau trong mục “Quản lý File”.</div>\n      </div>\n      <button class="btn btn-pri btn-block">✨ Tạo bot</button>\n    </form>\n  </div>\n</div>\n{% endblock %}\n\n{% block scripts %}\n<script>\nasync function poll(){\n  const rows = document.querySelectorAll(\'.bot[data-bot]\');\n  for(const row of rows){\n    const id = row.getAttribute(\'data-bot\');\n    try{\n      const d = await (await fetch(`/bot/${id}/stats`)).json();\n      const cv = row.querySelector(\'.cpuval\'), rv = row.querySelector(\'.ramval\');\n      if(!cv) continue;\n      cv.textContent = d.cpu; rv.textContent = d.ram_mb;\n      const cbar = row.querySelector(\'.bar .cpu\'), rbar = row.querySelector(\'.bar .ram\');\n      cbar.style.width = Math.min(d.cpu,100) + \'%\';\n      cbar.className = \'cpu\' + (d.cpu>85?\' hot\':\'\');\n      const rpct = d.ram_limit ? Math.min(d.ram_mb/d.ram_limit*100,100) : Math.min(d.ram_mb/512*100,100);\n      rbar.style.width = rpct + \'%\';\n      rbar.className = \'ram\' + (rpct>85?\' hot\':\'\');\n      const up = row.querySelector(\'.up\'); if(up) up.textContent = d.uptime;\n    }catch(e){}\n  }\n}\npoll(); setInterval(poll, 3000);\n</script>\n{% endblock %}\n', 'admin.html': '{% extends "base.html" %}\n{% block title %}Admin - Hosting By HoaiNam{% endblock %}\n{% block body %}\n<div class="sec-title"><h2>👑 Trung tâm quản trị Admin</h2></div>\n\n<div class="grid cols-4" style="margin-bottom:8px">\n  <div class="card stat"><span class="ic">👥</span><div class="lbl">Tổng người dùng</div><div class="num">{{ stats.total_users }}</div></div>\n  <div class="card stat"><span class="ic">🟢</span><div class="lbl">User đang hoạt động</div><div class="num">{{ stats.active_users }}</div></div>\n  <div class="card stat"><span class="ic">🤖</span><div class="lbl">Tổng bot/web</div><div class="num">{{ stats.total_bots }}</div></div>\n  <div class="card stat"><span class="ic">⚡</span><div class="lbl">Bot đang chạy</div><div class="num">{{ stats.running_bots }}</div></div>\n</div>\n\n<div class="sec-title"><h2>👥 Người dùng</h2></div>\n<div class="tbl-wrap">\n<table>\n  <tr><th>ID</th><th>Tên tài khoản</th><th>Quyền</th><th>Gói</th><th>Tạo lúc</th><th>Đăng nhập cuối</th><th>Hành động</th></tr>\n  {% for u in users %}\n  <tr>\n    <td>#{{ u.id }}</td>\n    <td><b>{{ u.username }}</b></td>\n    <td>{% if u.is_admin %}<span class="pill run">👑 ADMIN</span>{% else %}<span class="pill stop">User</span>{% endif %}</td>\n    <td>\n      <form method="post" action="{{ url_for(\'admin_set_plan\', uid=u.id) }}" class="row">\n        <select name="plan">\n          {% for p in [\'Free\',\'Premium\',\'VIP\',\'ADMIN-UNLIMITED\'] %}\n          <option {{ \'selected\' if u.plan==p else \'\' }}>{{ p }}</option>{% endfor %}\n        </select>\n        <button class="btn btn-sm">💾</button>\n      </form>\n    </td>\n    <td class="meta">{{ u.created_at or \'—\' }}</td>\n    <td class="meta">{{ u.last_login or \'—\' }}</td>\n    <td>\n      {% if not u.is_admin %}\n      <a href="{{ url_for(\'admin_delete_user\', uid=u.id) }}" class="btn btn-err btn-sm" onclick="return confirm(\'Xoá user {{ u.username }} và toàn bộ bot?\')">🗑 Xoá</a>\n      {% else %}<span class="meta">—</span>{% endif %}\n    </td>\n  </tr>\n  {% endfor %}\n</table>\n</div>\n\n<div class="sec-title"><h2>🤖 Tất cả Bot / Web (ai đang dùng gì)</h2></div>\n<div class="tbl-wrap">\n<table>\n  <tr><th>ID</th><th>Tên bot</th><th>Chủ sở hữu</th><th>Trạng thái</th><th>Uptime</th><th>Restart</th><th>Điều khiển</th></tr>\n  {% for b in bots %}\n  <tr>\n    <td>#{{ b.id }}</td>\n    <td><b>{{ b.name }}</b><div class="meta">{{ b.main_file }}</div></td>\n    <td>👤 {{ b.owner }}</td>\n    <td>{% if b.alive %}<span class="pill run"><span class="dot-st run"></span>Online</span>{% else %}<span class="pill stop"><span class="dot-st stop"></span>Offline</span>{% endif %}</td>\n    <td class="meta">{{ b.uptime }}</td>\n    <td>{{ b.restarts }}</td>\n    <td class="actions">\n      {% if b.alive %}<a href="{{ url_for(\'bot_stop\', bot_id=b.id) }}" class="btn btn-warn btn-sm">⏸</a>\n      {% else %}<a href="{{ url_for(\'bot_start\', bot_id=b.id) }}" class="btn btn-ok btn-sm">▶</a>{% endif %}\n      <a href="{{ url_for(\'bot_detail\', bot_id=b.id) }}" class="btn btn-sm">⚙️</a>\n      <a href="{{ url_for(\'bot_delete\', bot_id=b.id) }}" class="btn btn-err btn-sm" onclick="return confirm(\'Xoá bot?\')">🗑</a>\n    </td>\n  </tr>\n  {% endfor %}\n</table>\n</div>\n{% endblock %}\n', 'account.html': '{% extends "base.html" %}\n{% block title %}Tài khoản - Hosting By HoaiNam{% endblock %}\n{% block body %}\n<div class="sec-title"><h2>⚙️ Tài khoản của tôi</h2></div>\n\n<div class="grid cols-3" style="margin-bottom:18px">\n  <div class="card stat"><span class="ic">👤</span><div class="lbl">Tên tài khoản</div><div class="num" style="font-size:22px;margin-top:12px">{{ user.username }}</div></div>\n  <div class="card stat"><span class="ic">💎</span><div class="lbl">Gói hiện tại</div><div class="num" style="font-size:22px;margin-top:12px">{{ user.plan }}</div></div>\n  <div class="card stat"><span class="ic">📅</span><div class="lbl">Ngày tạo</div><div class="num" style="font-size:16px;margin-top:14px">{{ user.created_at or \'—\' }}</div></div>\n</div>\n\n<div class="grid" style="grid-template-columns:1fr 1fr;gap:16px">\n  <div class="card">\n    <h3 style="margin-bottom:16px">🔒 Đổi mật khẩu</h3>\n    <form method="post">\n      <div class="field"><label>Mật khẩu hiện tại</label>\n        <div class="pw-wrap"><input type="password" id="o" name="old" required><span class="pw-eye" onclick="tg(\'o\',this)">👁️</span></div></div>\n      <div class="field"><label>Mật khẩu mới</label>\n        <div class="pw-wrap"><input type="password" id="n1" name="new" placeholder="≥ 4 ký tự" required><span class="pw-eye" onclick="tg(\'n1\',this)">👁️</span></div></div>\n      <div class="field"><label>Xác nhận mật khẩu mới</label>\n        <div class="pw-wrap"><input type="password" id="n2" name="new2" required><span class="pw-eye" onclick="tg(\'n2\',this)">👁️</span></div></div>\n      <button class="btn btn-pri btn-block">💾 Cập nhật mật khẩu</button>\n    </form>\n    <script>function tg(id,el){const i=document.getElementById(id);if(i.type===\'password\'){i.type=\'text\';el.textContent=\'🙈\';}else{i.type=\'password\';el.textContent=\'👁️\';}}</script>\n  </div>\n\n  <div class="card">\n    <h3 style="margin-bottom:16px">💎 Quyền lợi gói {{ user.plan }}</h3>\n    <div class="metric"><div class="top"><span>Số bot tối đa</span><b>{{ plan.max_bots }}</b></div></div>\n    <div class="metric"><div class="top"><span>RAM mỗi bot</span><b>{{ \'Không giới hạn\' if plan.ram_mb==0 else plan.ram_mb ~ \' MB\' }}</b></div></div>\n    <div class="metric"><div class="top"><span>CPU</span><b>{{ plan.cpu }}</b></div></div>\n    <div class="metric"><div class="top"><span>Uptime</span><b>24/24 (tự khởi động lại)</b></div></div>\n    <div style="margin-top:14px;padding:14px;border:1px dashed var(--line);border-radius:12px;font-size:13px;color:var(--muted)">\n      📈 <b>So sánh gói:</b><br>\n      • <b>Free</b> — 1 bot · 256MB RAM · 0.5 vCPU (yếu nhất)<br>\n      • <b>Premium</b> — 3 bot · 512MB · 1 vCPU<br>\n      • <b>VIP</b> — 10 bot · 1024MB · 2 vCPU (mạnh)<br>\n      Liên hệ admin để nâng cấp gói.\n    </div>\n  </div>\n</div>\n{% endblock %}\n', 'bot_detail.html': '{% extends "base.html" %}\n{% block title %}{{ bot.name }} - Hosting By HoaiNam{% endblock %}\n{% block body %}\n\n<div class="sec-title">\n  <div class="page-head"><h1>⚙️ {{ bot.name }}</h1>\n    <p>Quản lý bot · 🆔 #{{ bot.id }} · 🐍 {{ runtimes.get(bot.runtime, bot.runtime) }}</p></div>\n  <a href="{{ url_for(\'dashboard\') }}" class="btn btn-sm">← Tất cả bot</a>\n</div>\n\n<div class="detail">\n  <!-- SIDEBAR (3 gạch) -->\n  <aside class="side">\n    <div class="bot-head">\n      <div class="nm">{{ bot.name }}</div>\n      <div class="st">\n        <span class="pill {{ \'run\' if bot.alive else \'stop\' }}" id="stpill">\n          <span class="dot-st {{ \'run\' if bot.alive else \'stop\' }}"></span>\n          <span id="sttext">{{ \'Online · \' + bot.uptime if bot.alive else \'Offline\' }}</span>\n        </span>\n      </div>\n    </div>\n    <button class="tab-btn active" data-tab="console"><span class="i">📟</span> Console</button>\n    <button class="tab-btn" data-tab="files"><span class="i">📁</span> Quản lý File</button>\n    <button class="tab-btn" data-tab="settings"><span class="i">🛠️</span> Cài đặt</button>\n  </aside>\n\n  <!-- CONTENT -->\n  <section>\n    <!-- điều khiển -->\n    <div class="ctrlbar">\n      <a href="{{ url_for(\'bot_start\', bot_id=bot.id) }}" class="btn btn-ok btn-sm">▶ Chạy</a>\n      <a href="{{ url_for(\'bot_restart\', bot_id=bot.id) }}" class="btn btn-sm">🔄 Restart</a>\n      <a href="{{ url_for(\'bot_stop\', bot_id=bot.id) }}" class="btn btn-warn btn-sm">⏸ Dừng</a>\n      <a href="{{ url_for(\'bot_delete\', bot_id=bot.id) }}" class="btn btn-err btn-sm" onclick="return confirm(\'Xoá bot này?\')">🗑 Xoá bot</a>\n    </div>\n\n    <!-- ===== CONSOLE PANE ===== -->\n    <div class="pane active" id="pane-console">\n      <div class="chart-grid">\n        <div class="card" style="padding:18px">\n          <div class="metric" style="margin-bottom:10px"><div class="top"><span>⚡ CPU</span><b><span id="cpuval">0</span>%</b></div></div>\n          <canvas class="spark" id="cpuChart"></canvas>\n        </div>\n        <div class="card" style="padding:18px">\n          <div class="metric" style="margin-bottom:10px"><div class="top"><span>🧠 RAM</span><b><span id="ramval">0</span> MB <span id="ramlim" class="meta" style="color:var(--muted2)"></span></b></div></div>\n          <canvas class="spark" id="ramChart"></canvas>\n        </div>\n      </div>\n      <div class="console" id="log">Đang tải log...</div>\n    </div>\n\n    <!-- ===== FILES PANE ===== -->\n    <div class="pane" id="pane-files">\n      <div class="card">\n        <form method="post" action="{{ url_for(\'bot_file_upload\', bot_id=bot.id) }}" enctype="multipart/form-data" id="upform">\n          <label class="drop" id="drop">\n            <input type="file" name="files" id="finput" multiple style="display:none">\n            <div style="font-size:34px;margin-bottom:8px">⬆️</div>\n            <b style="color:var(--txt)">Bấm để chọn file</b> hoặc kéo thả vào đây<br>\n            <span style="font-size:13px">Hỗ trợ nhiều file · .py .txt .json .zip .js … (zip sẽ tự giải nén)</span>\n          </label>\n          <div id="picked" style="margin-top:12px;font-size:13.5px;color:var(--muted)"></div>\n          <button class="btn btn-pri" style="margin-top:14px">⬆ Upload file đã chọn</button>\n        </form>\n      </div>\n\n      <div class="fm-bar" style="margin-top:22px">\n        <h2 style="font-size:18px">📁 Danh sách file ({{ files|length }})</h2>\n      </div>\n\n      {% if files %}\n        {% for f in files %}\n        <div class="file-row">\n          <div class="fn">\n            <span class="ico">{{ \'🐍\' if f.name.endswith(\'.py\') else (\'📦\' if f.name.endswith(\'.zip\') else (\'📜\' if f.name.endswith(\'.js\') else \'📄\')) }}</span>\n            <div style="min-width:0">\n              <div class="nm">{{ f.name }} {% if f.is_main %}<span class="tag-main">FILE CHẠY</span>{% endif %}</div>\n              <div class="sz">{{ (f.size/1024)|round(1) }} KB</div>\n            </div>\n          </div>\n          <div class="fa">\n            <button class="btn btn-sm btn-ghost" onclick="viewFile(\'{{ f.name|e }}\')">✏️ Sửa</button>\n            <form method="post" action="{{ url_for(\'bot_file_delete\', bot_id=bot.id) }}" style="display:inline" onsubmit="return confirm(\'Xoá {{ f.name|e }}?\')">\n              <input type="hidden" name="path" value="{{ f.name|e }}">\n              <button class="btn btn-sm btn-err">🗑</button>\n            </form>\n          </div>\n        </div>\n        {% endfor %}\n      {% else %}\n        <div class="card empty" style="padding:40px"><div class="big">📂</div><h3>Chưa có file nào</h3><p>Upload file ở trên để bắt đầu.</p></div>\n      {% endif %}\n    </div>\n\n    <!-- ===== SETTINGS PANE ===== -->\n    <div class="pane" id="pane-settings">\n      <div class="card">\n        <h2 style="font-size:18px;margin-bottom:18px">🛠️ Cài đặt bot</h2>\n        <form method="post" action="{{ url_for(\'bot_settings\', bot_id=bot.id) }}">\n          <div class="field">\n            <label>Tên bot</label>\n            <input name="name" value="{{ bot.name }}" required>\n          </div>\n          <div class="field">\n            <label>🐍 Phiên bản ngôn ngữ (runtime)</label>\n            <select name="runtime">\n              {% for key,label in runtimes.items() %}\n              <option value="{{ key }}" {{ \'selected\' if bot.runtime==key else \'\' }}>{{ label }}</option>\n              {% endfor %}\n            </select>\n            <div class="hint">Chọn phiên bản Python (hoặc Node.js) để chạy bot — giống bot-hosting.net.</div>\n          </div>\n          <div class="field">\n            <label>📄 File khởi chạy (main file)</label>\n            <input name="main_file" value="{{ bot.main_file }}" placeholder="main.py">\n            <div class="hint">Tên file sẽ được chạy khi bấm “Chạy”. Vd: <code>main.py</code>, <code>bot.py</code>, <code>index.js</code>.</div>\n          </div>\n          <div class="field">\n            <label style="display:flex;align-items:center;gap:10px;cursor:pointer">\n              <input type="checkbox" name="autorestart" {{ \'checked\' if bot.autorestart else \'\' }} style="width:auto">\n              🔁 Tự khởi động lại khi crash (uptime 24/24)\n            </label>\n          </div>\n          <button class="btn btn-pri">💾 Lưu cài đặt</button>\n        </form>\n      </div>\n    </div>\n  </section>\n</div>\n\n<!-- MODAL SỬA FILE -->\n<div class="modal" id="editModal">\n  <div class="modal-card" style="max-width:760px">\n    <span class="x" onclick="document.getElementById(\'editModal\').classList.remove(\'show\')">✕</span>\n    <h3 id="editTitle">Sửa file</h3>\n    <textarea id="editArea" class="code-edit"></textarea>\n    <div class="row" style="margin-top:14px;justify-content:flex-end">\n      <button class="btn btn-ghost btn-sm" onclick="document.getElementById(\'editModal\').classList.remove(\'show\')">Đóng</button>\n      <button class="btn btn-pri btn-sm" onclick="saveFile()">💾 Lưu file</button>\n    </div>\n  </div>\n</div>\n{% endblock %}\n\n{% block scripts %}\n<script>\nconst BID = {{ bot.id }};\n\n/* ----- TABS ----- */\nconst tabs = document.querySelectorAll(\'.tab-btn\');\nfunction showTab(name){\n  tabs.forEach(t=>t.classList.toggle(\'active\', t.dataset.tab===name));\n  document.querySelectorAll(\'.pane\').forEach(p=>p.classList.toggle(\'active\', p.id===\'pane-\'+name));\n  history.replaceState(null,\'\',\'#\'+name);\n}\ntabs.forEach(t=>t.addEventListener(\'click\',()=>showTab(t.dataset.tab)));\nif(location.hash){const h=location.hash.slice(1); if(document.getElementById(\'pane-\'+h)) showTab(h);}\n\n/* ----- FILE PICK ----- */\nconst fi=document.getElementById(\'finput\'), drop=document.getElementById(\'drop\'), picked=document.getElementById(\'picked\');\nfi.addEventListener(\'change\',()=>{picked.textContent = fi.files.length? (\'Đã chọn: \'+[...fi.files].map(f=>f.name).join(\', \')) : \'\';});\n[\'dragover\',\'dragenter\'].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.style.borderColor=\'#6d5efc\';}));\n[\'dragleave\',\'drop\'].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.style.borderColor=\'\';}));\ndrop.addEventListener(\'drop\',ev=>{fi.files=ev.dataTransfer.files;picked.textContent=\'Đã chọn: \'+[...fi.files].map(f=>f.name).join(\', \');});\n\n/* ----- FILE EDIT ----- */\nlet curFile=null;\nasync function viewFile(path){\n  curFile=path;\n  document.getElementById(\'editTitle\').textContent=\'Sửa: \'+path;\n  document.getElementById(\'editArea\').value=\'Đang tải...\';\n  document.getElementById(\'editModal\').classList.add(\'show\');\n  const d=await (await fetch(`/bot/${BID}/files/view?path=`+encodeURIComponent(path))).json();\n  document.getElementById(\'editArea\').value = d.content!==undefined? d.content : (d.error||\'\');\n}\nasync function saveFile(){\n  const body=new URLSearchParams({path:curFile,content:document.getElementById(\'editArea\').value});\n  const r=await fetch(`/bot/${BID}/files/save`,{method:\'POST\',body});\n  if(r.ok){document.getElementById(\'editModal\').classList.remove(\'show\');}\n}\n\n/* ----- CHARTS ----- */\nfunction makeChart(canvas,color){\n  const ctx=canvas.getContext(\'2d\');const data=[];const MAX=40;\n  function resize(){canvas.width=canvas.clientWidth;canvas.height=canvas.clientHeight;}\n  resize();window.addEventListener(\'resize\',resize);\n  return {push(v,top){\n    data.push(v);if(data.length>MAX)data.shift();\n    const w=canvas.width,h=canvas.height,pad=6;ctx.clearRect(0,0,w,h);\n    ctx.strokeStyle=\'rgba(255,255,255,.06)\';ctx.lineWidth=1;\n    for(let i=1;i<4;i++){const y=h/4*i;ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(w,y);ctx.stroke();}\n    const mx=top||Math.max(10,...data)*1.1;\n    const px=i=>pad+(w-2*pad)*(i/(MAX-1));\n    const py=v=>h-pad-(h-2*pad)*(Math.min(v,mx)/mx);\n    ctx.beginPath();ctx.moveTo(px(MAX-data.length),h-pad);\n    data.forEach((v,i)=>ctx.lineTo(px(MAX-data.length+i),py(v)));\n    ctx.lineTo(px(MAX-1),h-pad);ctx.closePath();\n    const g=ctx.createLinearGradient(0,0,0,h);g.addColorStop(0,color+\'66\');g.addColorStop(1,color+\'05\');\n    ctx.fillStyle=g;ctx.fill();\n    ctx.beginPath();data.forEach((v,i)=>{const X=px(MAX-data.length+i),Y=py(v);i?ctx.lineTo(X,Y):ctx.moveTo(X,Y);});\n    ctx.strokeStyle=color;ctx.lineWidth=2;ctx.stroke();\n  }};\n}\nconst cpuChart=makeChart(document.getElementById(\'cpuChart\'),\'#9b6dff\');\nconst ramChart=makeChart(document.getElementById(\'ramChart\'),\'#2bd99a\');\nconst logEl=document.getElementById(\'log\'),stText=document.getElementById(\'sttext\'),stPill=document.getElementById(\'stpill\');\n\nasync function refreshLog(){\n  try{const d=await (await fetch(`/bot/${BID}/logs`)).json();\n    const atBottom=logEl.scrollHeight-logEl.scrollTop-logEl.clientHeight<60;\n    logEl.textContent=d.log||\'(trống)\';if(atBottom)logEl.scrollTop=logEl.scrollHeight;\n    stText.textContent=d.alive?(\'Online · \'+d.uptime):\'Offline\';\n    stPill.className=\'pill \'+(d.alive?\'run\':\'stop\');\n    stPill.querySelector(\'.dot-st\').className=\'dot-st \'+(d.alive?\'run\':\'stop\');\n  }catch(e){}\n}\nasync function refreshStats(){\n  try{const d=await (await fetch(`/bot/${BID}/stats`)).json();\n    document.getElementById(\'cpuval\').textContent=d.cpu;\n    document.getElementById(\'ramval\').textContent=d.ram_mb;\n    document.getElementById(\'ramlim\').textContent=d.ram_limit?(\'/ \'+d.ram_limit+\' MB\'):\'\';\n    cpuChart.push(d.cpu,100);ramChart.push(d.ram_mb,d.ram_limit||null);\n  }catch(e){}\n}\nrefreshLog();refreshStats();\nsetInterval(refreshLog,2500);setInterval(refreshStats,2000);\n</script>\n{% endblock %}\n'}

def _write_assets():
    cdir=os.path.join(BASE_DIR,'static','css'); idir=os.path.join(BASE_DIR,'static','img')
    os.makedirs(cdir,exist_ok=True); os.makedirs(idir,exist_ok=True)
    with open(os.path.join(cdir,'style.css'),'w') as f: f.write(CSS)
    data=_b64.b64decode(FAVICON_B64)
    for nm in ('favicon.png','logo.jpg'):
        with open(os.path.join(idir,nm),'wb') as f: f.write(data)


from flask import (
    Flask, request, redirect, url_for, render_template,
    session, jsonify, send_from_directory, flash, Response
)
from werkzeug.utils import secure_filename

# ------------------------------------------------------------------
# Cấu hình
# ------------------------------------------------------------------
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
DATA_DIR   = os.path.join(BASE_DIR, "data")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
DB_PATH    = os.path.join(DATA_DIR, "hosting.db")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Tài khoản admin mặc định (CẤU HÌNH MẠNH NHẤT)
ADMIN_USER = os.environ.get("HN_ADMIN_USER", "admin")
ADMIN_PASS = os.environ.get("HN_ADMIN_PASS", "HoaiNam@2024")

MAX_UPLOAD_MB = 200
ALLOWED_EXT = {".py", ".txt", ".json", ".env", ".zip", ".js", ".html", ".css"}

# ------------------------------------------------------------------
# GÓI DỊCH VỤ - giới hạn số bot & RAM (Free yếu nhất -> VIP mạnh)
#   max_bots : số bot tối đa được tạo
#   ram_mb   : giới hạn RAM mỗi bot (MB); 0 = không giới hạn
#   cpu      : nhãn hiển thị mức CPU
# ------------------------------------------------------------------
PLANS = {
    "Free":             {"max_bots": 1,   "ram_mb": 256,  "cpu": "0.5 vCPU", "color": "#8c97b3"},
    "Premium":          {"max_bots": 3,   "ram_mb": 512,  "cpu": "1 vCPU",   "color": "#6d5efc"},
    "VIP":              {"max_bots": 10,  "ram_mb": 1024, "cpu": "2 vCPU",   "color": "#ffb020"},
    "ADMIN-UNLIMITED":  {"max_bots": 999, "ram_mb": 0,    "cpu": "Không giới hạn", "color": "#27d796"},
}

def plan_of(user):
    return PLANS.get(user["plan"], PLANS["Free"])

# ------------------------------------------------------------------
# RUNTIME - phiên bản ngôn ngữ cho bot (giống bot-hosting.net)
# ------------------------------------------------------------------
RUNTIMES = {
    "python3":     "Python 3 (mặc định)",
    "python3.10":  "Python 3.10",
    "python3.11":  "Python 3.11",
    "python3.12":  "Python 3.12",
    "node":        "Node.js (JavaScript)",
}

def runtime_cmd(runtime, main_file):
    import shutil as _sh
    if runtime == "node":
        exe = _sh.which("node") or "node"
        return [exe, main_file]
    exe = _sh.which(runtime or "python3") or sys.executable
    return [exe, "-u", main_file]

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024
app.secret_key = os.environ.get("HN_SECRET", secrets.token_hex(32))
app.jinja_loader = _DictLoader(TEMPLATES)
_write_assets()


# ------------------------------------------------------------------
# Quản lý tiến trình bot đang chạy (in-memory)
#   running[bot_id] = {"proc": Popen, "started": ts, "log": "path"}
# ------------------------------------------------------------------
running = {}
_lock = threading.Lock()


# ------------------------------------------------------------------
# Database helpers
# ------------------------------------------------------------------
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = db()
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        is_admin INTEGER DEFAULT 0,
        plan TEXT DEFAULT 'Free',
        created_at TEXT,
        last_login TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS bots(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        folder TEXT NOT NULL,
        main_file TEXT DEFAULT 'main.py',
        status TEXT DEFAULT 'stopped',
        autorestart INTEGER DEFAULT 1,
        runtime TEXT DEFAULT 'python3',
        created_at TEXT,
        last_started TEXT,
        restarts INTEGER DEFAULT 0
    )""")
    conn.commit()

    # migration an toàn: thêm cột runtime nếu DB cũ chưa có
    cols = [r["name"] for r in c.execute("PRAGMA table_info(bots)").fetchall()]
    if "runtime" not in cols:
        c.execute("ALTER TABLE bots ADD COLUMN runtime TEXT DEFAULT 'python3'")
        conn.commit()

    # Tạo admin nếu chưa có
    c.execute("SELECT id FROM users WHERE username=?", (ADMIN_USER,))
    if not c.fetchone():
        c.execute(
            "INSERT INTO users(username,password,is_admin,plan,created_at) VALUES(?,?,?,?,?)",
            (ADMIN_USER, hash_pw(ADMIN_PASS), 1, "ADMIN-UNLIMITED", now_iso())
        )
        conn.commit()
    conn.close()


def hash_pw(pw):
    return hashlib.sha256(("hn$" + pw).encode()).hexdigest()


def now_iso():
    return datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S")


# ------------------------------------------------------------------
# Auth decorators
# ------------------------------------------------------------------
def login_required(f):
    @wraps(f)
    def wrap(*a, **kw):
        if "uid" not in session:
            return redirect(url_for("login"))
        return f(*a, **kw)
    return wrap


def admin_required(f):
    @wraps(f)
    def wrap(*a, **kw):
        if not session.get("is_admin"):
            return "403 - Chỉ admin mới được truy cập", 403
        return f(*a, **kw)
    return wrap


def current_user():
    if "uid" not in session:
        return None
    conn = db()
    u = conn.execute("SELECT * FROM users WHERE id=?", (session["uid"],)).fetchone()
    conn.close()
    return u


# ------------------------------------------------------------------
# Bot process manager
# ------------------------------------------------------------------
def bot_dir(bot):
    return os.path.join(UPLOAD_DIR, bot["folder"])


def log_path(bot):
    return os.path.join(bot_dir(bot), "_console.log")


def start_bot(bot):
    """Khởi chạy 1 bot python."""
    with _lock:
        if bot["id"] in running and running[bot["id"]]["proc"].poll() is None:
            return False, "Bot đang chạy rồi"

        folder = bot_dir(bot)
        main = os.path.join(folder, bot["main_file"])
        if not os.path.exists(main):
            return False, f"Không tìm thấy file {bot['main_file']}"

        # cài requirements nếu có
        req = os.path.join(folder, "requirements.txt")
        if os.path.exists(req):
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", "-r", req],
                               cwd=folder, timeout=300, capture_output=True)
            except Exception:
                pass

        logf = open(log_path(bot), "a", buffering=1)
        logf.write(f"\n===== START {now_iso()} =====\n")
        try:
            rt = bot["runtime"]
        except Exception:
            rt = "python3"
        cmd = runtime_cmd(rt, bot["main_file"])
        proc = subprocess.Popen(
            cmd,
            cwd=folder, stdout=logf, stderr=subprocess.STDOUT,
            start_new_session=True
        )
        running[bot["id"]] = {"proc": proc, "started": time.time(), "logf": logf}

    conn = db()
    conn.execute("UPDATE bots SET status='running', last_started=?, restarts=restarts+1 WHERE id=?",
                 (now_iso(), bot["id"]))
    conn.commit()
    conn.close()
    return True, "Đã khởi chạy bot"


def stop_bot(bot):
    with _lock:
        info = running.get(bot["id"])
        if info:
            try:
                os.killpg(os.getpgid(info["proc"].pid), signal.SIGTERM)
            except Exception:
                try:
                    info["proc"].terminate()
                except Exception:
                    pass
            running.pop(bot["id"], None)
    conn = db()
    conn.execute("UPDATE bots SET status='stopped' WHERE id=?", (bot["id"],))
    conn.commit()
    conn.close()
    return True, "Đã dừng bot"


def is_alive(bot_id):
    info = running.get(bot_id)
    return bool(info and info["proc"].poll() is None)


def uptime_str(bot_id):
    info = running.get(bot_id)
    if not info or info["proc"].poll() is not None:
        return "—"
    s = int(time.time() - info["started"])
    d, s = divmod(s, 86400)
    h, s = divmod(s, 3600)
    m, s = divmod(s, 60)
    parts = []
    if d: parts.append(f"{d}d")
    if h: parts.append(f"{h}h")
    if m: parts.append(f"{m}m")
    parts.append(f"{s}s")
    return " ".join(parts)


def bot_stats(bot_id):
    """Trả về CPU% và RAM (MB) của tiến trình bot + tiến trình con."""
    info = running.get(bot_id)
    if not info or info["proc"].poll() is not None or not HAS_PSUTIL:
        return {"cpu": 0.0, "ram_mb": 0.0}
    try:
        p = psutil.Process(info["proc"].pid)
        procs = [p] + p.children(recursive=True)
        cpu = 0.0
        ram = 0.0
        for pr in procs:
            try:
                cpu += pr.cpu_percent(interval=None)
                ram += pr.memory_info().rss
            except Exception:
                pass
        ncpu = psutil.cpu_count() or 1
        return {"cpu": round(min(cpu / ncpu, 100.0), 1), "ram_mb": round(ram / 1048576, 1)}
    except Exception:
        return {"cpu": 0.0, "ram_mb": 0.0}


# ------------------------------------------------------------------
# WATCHDOG: tự khởi động lại bot bị crash -> uptime 24/24
# ------------------------------------------------------------------
def watchdog():
    while True:
        time.sleep(10)
        try:
            conn = db()
            bots = conn.execute("""SELECT b.*, u.plan AS owner_plan FROM bots b
                                   JOIN users u ON u.id=b.owner_id
                                   WHERE b.status='running' AND b.autorestart=1""").fetchall()
            conn.close()
            for b in bots:
                if not is_alive(b["id"]):
                    # bot chết -> restart (uptime 24/24)
                    start_bot(b)
                    continue
                # kiểm soát RAM theo gói
                limit = PLANS.get(b["owner_plan"], PLANS["Free"])["ram_mb"]
                if limit:
                    st = bot_stats(b["id"])
                    if st["ram_mb"] > limit:
                        info = running.get(b["id"])
                        if info:
                            try:
                                with open(log_path(b), "a") as lf:
                                    lf.write(f"\n[HOSTING] ⚠ Vượt giới hạn RAM gói "
                                             f"({st['ram_mb']}MB > {limit}MB). Bot bị dừng.\n")
                            except Exception:
                                pass
                        stop_bot(b)
                        conn2 = db()
                        conn2.execute("UPDATE bots SET autorestart=0 WHERE id=?", (b["id"],))
                        conn2.commit(); conn2.close()
        except Exception:
            pass


# ------------------------------------------------------------------
# Routes - Auth
# ------------------------------------------------------------------
@app.route("/")
def home():
    if "uid" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        u = request.form.get("username", "").strip()
        p = request.form.get("password", "")
        if not u or not p:
            flash("Nhập đầy đủ tên tài khoản và mật khẩu", "error")
            return redirect(url_for("register"))
        if len(u) < 3 or len(p) < 4:
            flash("Tên ≥ 3 ký tự, mật khẩu ≥ 4 ký tự", "error")
            return redirect(url_for("register"))
        conn = db()
        try:
            conn.execute("INSERT INTO users(username,password,created_at) VALUES(?,?,?)",
                         (u, hash_pw(p), now_iso()))
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            flash("Tên tài khoản đã tồn tại", "error")
            return redirect(url_for("register"))
        conn.close()
        flash("Tạo tài khoản thành công! Đăng nhập ngay.", "ok")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = request.form.get("username", "").strip()
        p = request.form.get("password", "")
        conn = db()
        row = conn.execute("SELECT * FROM users WHERE username=?", (u,)).fetchone()
        if row and row["password"] == hash_pw(p):
            conn.execute("UPDATE users SET last_login=? WHERE id=?", (now_iso(), row["id"]))
            conn.commit()
            conn.close()
            session["uid"] = row["id"]
            session["username"] = row["username"]
            session["is_admin"] = bool(row["is_admin"])
            return redirect(url_for("dashboard"))
        conn.close()
        flash("Sai tên tài khoản hoặc mật khẩu", "error")
        return redirect(url_for("login"))
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ------------------------------------------------------------------
# Routes - Dashboard / Bots
# ------------------------------------------------------------------
@app.route("/dashboard")
@login_required
def dashboard():
    conn = db()
    bots = conn.execute("SELECT * FROM bots WHERE owner_id=? ORDER BY id DESC",
                        (session["uid"],)).fetchall()
    conn.close()
    bots_data = []
    for b in bots:
        b = dict(b)
        b["alive"] = is_alive(b["id"])
        b["uptime"] = uptime_str(b["id"])
        bots_data.append(b)
    user = current_user()
    return render_template("dashboard.html", bots=bots_data, user=user, limits=plan_of(user))


@app.route("/create_bot", methods=["POST"])
@login_required
def create_bot():
    name = request.form.get("name", "").strip() or "MyBot"
    file = request.files.get("file")

    # kiểm tra giới hạn số bot theo gói
    user = current_user()
    limit = plan_of(user)["max_bots"]
    conn0 = db()
    cnt = conn0.execute("SELECT COUNT(*) c FROM bots WHERE owner_id=?", (session["uid"],)).fetchone()["c"]
    conn0.close()
    if cnt >= limit:
        flash(f"Gói {user['plan']} chỉ cho phép tối đa {limit} bot. Nâng cấp gói để tạo thêm.", "error")
        return redirect(url_for("dashboard"))

    folder = f"u{session['uid']}_{secrets.token_hex(4)}"
    fpath = os.path.join(UPLOAD_DIR, folder)
    os.makedirs(fpath, exist_ok=True)
    main_file = "main.py"

    # File là TUỲ CHỌN - có thể tạo bot rỗng rồi upload file sau
    if file and file.filename:
        fname = secure_filename(file.filename)
        ext = os.path.splitext(fname)[1].lower()
        if ext not in ALLOWED_EXT:
            import shutil as _sh; _sh.rmtree(fpath, ignore_errors=True)
            flash(f"Định dạng {ext} không được hỗ trợ", "error")
            return redirect(url_for("dashboard"))
        if ext == ".zip":
            import zipfile
            zp = os.path.join(fpath, fname)
            file.save(zp)
            try:
                with zipfile.ZipFile(zp) as z:
                    z.extractall(fpath)
            except Exception:
                flash("File zip lỗi", "error")
                return redirect(url_for("dashboard"))
            os.remove(zp)
            cand = None
            for root, _, files in os.walk(fpath):
                for f in files:
                    if f in ("main.py", "bot.py", "app.py", "index.py"):
                        cand = os.path.relpath(os.path.join(root, f), fpath); break
                if cand: break
            if not cand:
                for root, _, files in os.walk(fpath):
                    for f in files:
                        if f.endswith(".py"):
                            cand = os.path.relpath(os.path.join(root, f), fpath); break
                    if cand: break
            main_file = cand or "main.py"
        else:
            if ext == ".py":
                main_file = fname
            file.save(os.path.join(fpath, fname))

    conn = db()
    conn.execute("""INSERT INTO bots(owner_id,name,folder,main_file,created_at)
                    VALUES(?,?,?,?,?)""",
                 (session["uid"], name, folder, main_file, now_iso()))
    conn.commit()
    new_id = conn.execute("SELECT last_insert_rowid() id").fetchone()["id"]
    conn.close()
    flash("Tạo bot thành công! Vào quản lý để upload file và chạy.", "ok")
    return redirect(url_for("bot_detail", bot_id=new_id))


def _get_bot_owned(bot_id):
    conn = db()
    b = conn.execute("SELECT * FROM bots WHERE id=?", (bot_id,)).fetchone()
    conn.close()
    if not b:
        return None
    if b["owner_id"] != session["uid"] and not session.get("is_admin"):
        return None
    return b


@app.route("/bot/<int:bot_id>/start")
@login_required
def bot_start(bot_id):
    b = _get_bot_owned(bot_id)
    if not b: return "Không tìm thấy", 404
    ok, msg = start_bot(b)
    flash(msg, "ok" if ok else "error")
    return redirect(request.referrer or url_for("dashboard"))


@app.route("/bot/<int:bot_id>/stop")
@login_required
def bot_stop(bot_id):
    b = _get_bot_owned(bot_id)
    if not b: return "Không tìm thấy", 404
    # tắt autorestart khi dừng thủ công
    conn = db()
    conn.execute("UPDATE bots SET autorestart=0 WHERE id=?", (bot_id,))
    conn.commit()
    conn.close()
    ok, msg = stop_bot(b)
    flash(msg, "ok" if ok else "error")
    return redirect(request.referrer or url_for("dashboard"))


@app.route("/bot/<int:bot_id>/restart")
@login_required
def bot_restart(bot_id):
    b = _get_bot_owned(bot_id)
    if not b: return "Không tìm thấy", 404
    stop_bot(b)
    time.sleep(1)
    conn = db()
    conn.execute("UPDATE bots SET autorestart=1 WHERE id=?", (bot_id,))
    conn.commit()
    b = conn.execute("SELECT * FROM bots WHERE id=?", (bot_id,)).fetchone()
    conn.close()
    ok, msg = start_bot(b)
    flash("Đã restart bot", "ok")
    return redirect(request.referrer or url_for("dashboard"))


@app.route("/bot/<int:bot_id>/delete")
@login_required
def bot_delete(bot_id):
    b = _get_bot_owned(bot_id)
    if not b: return "Không tìm thấy", 404
    stop_bot(b)
    import shutil
    try:
        shutil.rmtree(bot_dir(b))
    except Exception:
        pass
    conn = db()
    conn.execute("DELETE FROM bots WHERE id=?", (bot_id,))
    conn.commit()
    conn.close()
    flash("Đã xoá bot", "ok")
    return redirect(url_for("dashboard"))


@app.route("/bot/<int:bot_id>")
@app.route("/bot/<int:bot_id>/console")
@login_required
def bot_detail(bot_id):
    b = _get_bot_owned(bot_id)
    if not b: return "Không tìm thấy", 404
    b = dict(b)
    b["alive"] = is_alive(b["id"])
    b["uptime"] = uptime_str(b["id"])
    files = list_files(b)
    return render_template("bot_detail.html", bot=b, files=files,
                           runtimes=RUNTIMES, plan=plan_of(current_user()))


# ---- File manager helpers ----
def safe_join(base, rel):
    rel = (rel or "").lstrip("/").replace("..", "")
    p = os.path.normpath(os.path.join(base, rel))
    if not p.startswith(os.path.normpath(base)):
        return None
    return p


def list_files(bot):
    base = bot_dir(bot)
    out = []
    if not os.path.isdir(base):
        return out
    for root, dirs, files in os.walk(base):
        for f in files:
            if f == "_console.log":
                continue
            full = os.path.join(root, f)
            rel = os.path.relpath(full, base)
            try:
                sz = os.path.getsize(full)
            except Exception:
                sz = 0
            out.append({"name": rel, "size": sz,
                        "is_main": rel == bot["main_file"]})
    out.sort(key=lambda x: x["name"])
    return out


@app.route("/bot/<int:bot_id>/files/upload", methods=["POST"])
@login_required
def bot_file_upload(bot_id):
    b = _get_bot_owned(bot_id)
    if not b: return "Không tìm thấy", 404
    base = bot_dir(b)
    os.makedirs(base, exist_ok=True)
    files = request.files.getlist("files")
    n = 0
    for file in files:
        if not file or not file.filename:
            continue
        fname = secure_filename(file.filename)
        ext = os.path.splitext(fname)[1].lower()
        if ext == ".zip":
            import zipfile
            zp = os.path.join(base, fname)
            file.save(zp)
            try:
                with zipfile.ZipFile(zp) as z:
                    z.extractall(base)
            except Exception:
                pass
            os.remove(zp); n += 1
        else:
            file.save(os.path.join(base, fname)); n += 1
    flash(f"Đã upload {n} file", "ok")
    return redirect(url_for("bot_detail", bot_id=bot_id) + "#files")


@app.route("/bot/<int:bot_id>/files/delete", methods=["POST"])
@login_required
def bot_file_delete(bot_id):
    b = _get_bot_owned(bot_id)
    if not b: return "Không tìm thấy", 404
    p = safe_join(bot_dir(b), request.form.get("path", ""))
    if p and os.path.isfile(p):
        os.remove(p)
        flash("Đã xoá file", "ok")
    return redirect(url_for("bot_detail", bot_id=bot_id) + "#files")


@app.route("/bot/<int:bot_id>/files/view")
@login_required
def bot_file_view(bot_id):
    b = _get_bot_owned(bot_id)
    if not b: return "Không tìm thấy", 404
    p = safe_join(bot_dir(b), request.args.get("path", ""))
    if not p or not os.path.isfile(p):
        return jsonify({"error": "not found"}), 404
    try:
        with open(p, "r", errors="replace") as f:
            return jsonify({"content": f.read()[:100000]})
    except Exception:
        return jsonify({"content": "(không đọc được - file nhị phân)"})


@app.route("/bot/<int:bot_id>/files/save", methods=["POST"])
@login_required
def bot_file_save(bot_id):
    b = _get_bot_owned(bot_id)
    if not b: return "Không tìm thấy", 404
    p = safe_join(bot_dir(b), request.form.get("path", ""))
    if p:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(request.form.get("content", ""))
        return jsonify({"ok": True})
    return jsonify({"ok": False}), 400


@app.route("/bot/<int:bot_id>/settings", methods=["POST"])
@login_required
def bot_settings(bot_id):
    b = _get_bot_owned(bot_id)
    if not b: return "Không tìm thấy", 404
    main_file = request.form.get("main_file", b["main_file"]).strip() or "main.py"
    runtime = request.form.get("runtime", "python3")
    if runtime not in RUNTIMES:
        runtime = "python3"
    autorestart = 1 if request.form.get("autorestart") == "on" else 0
    name = request.form.get("name", b["name"]).strip() or b["name"]
    conn = db()
    conn.execute("UPDATE bots SET main_file=?, runtime=?, autorestart=?, name=? WHERE id=?",
                 (main_file, runtime, autorestart, name, bot_id))
    conn.commit()
    conn.close()
    flash("Đã lưu cài đặt", "ok")
    return redirect(url_for("bot_detail", bot_id=bot_id) + "#settings")


@app.route("/bot/<int:bot_id>/logs")
@login_required
def bot_logs(bot_id):
    b = _get_bot_owned(bot_id)
    if not b: return "Không tìm thấy", 404
    lp = log_path(b)
    if not os.path.exists(lp):
        return jsonify({"log": "(chưa có log)", "alive": is_alive(bot_id), "uptime": uptime_str(bot_id)})
    with open(lp, "r", errors="replace") as f:
        data = f.read()[-15000:]
    return jsonify({"log": data, "alive": is_alive(bot_id), "uptime": uptime_str(bot_id)})


@app.route("/bot/<int:bot_id>/stats")
@login_required
def bot_stats_api(bot_id):
    b = _get_bot_owned(bot_id)
    if not b:
        return jsonify({"error": "not found"}), 404
    # gói của chủ bot để biết giới hạn RAM
    conn = db()
    owner = conn.execute("SELECT plan FROM users WHERE id=?", (b["owner_id"],)).fetchone()
    conn.close()
    pl = PLANS.get(owner["plan"], PLANS["Free"]) if owner else PLANS["Free"]
    st = bot_stats(bot_id)
    return jsonify({
        "cpu": st["cpu"],
        "ram_mb": st["ram_mb"],
        "ram_limit": pl["ram_mb"],
        "cpu_label": pl["cpu"],
        "alive": is_alive(bot_id),
        "uptime": uptime_str(bot_id),
    })


# ------------------------------------------------------------------
# Tài khoản: đổi mật khẩu
# ------------------------------------------------------------------
@app.route("/account", methods=["GET", "POST"])
@login_required
def account():
    user = current_user()
    if request.method == "POST":
        old = request.form.get("old", "")
        new = request.form.get("new", "")
        new2 = request.form.get("new2", "")
        if user["password"] != hash_pw(old):
            flash("Mật khẩu hiện tại không đúng", "error")
        elif len(new) < 4:
            flash("Mật khẩu mới phải ≥ 4 ký tự", "error")
        elif new != new2:
            flash("Xác nhận mật khẩu không khớp", "error")
        else:
            conn = db()
            conn.execute("UPDATE users SET password=? WHERE id=?", (hash_pw(new), user["id"]))
            conn.commit()
            conn.close()
            flash("Đổi mật khẩu thành công!", "ok")
        return redirect(url_for("account"))
    pl = plan_of(user)
    return render_template("account.html", user=user, plan=pl)


# ------------------------------------------------------------------
# Routes - Admin
# ------------------------------------------------------------------
@app.route("/admin")
@login_required
@admin_required
def admin():
    conn = db()
    users = conn.execute("SELECT * FROM users ORDER BY id").fetchall()
    bots = conn.execute("""SELECT b.*, u.username AS owner FROM bots b
                           JOIN users u ON u.id=b.owner_id ORDER BY b.id DESC""").fetchall()
    conn.close()
    users = [dict(u) for u in users]
    bots_data = []
    active_users = set()
    for b in bots:
        b = dict(b)
        b["alive"] = is_alive(b["id"])
        b["uptime"] = uptime_str(b["id"])
        if b["alive"]:
            active_users.add(b["owner_id"])
        bots_data.append(b)
    stats = {
        "total_users": len(users),
        "total_bots": len(bots_data),
        "running_bots": sum(1 for b in bots_data if b["alive"]),
        "active_users": len(active_users),
    }
    return render_template("admin.html", users=users, bots=bots_data, stats=stats)


@app.route("/admin/delete_user/<int:uid>")
@login_required
@admin_required
def admin_delete_user(uid):
    if uid == session["uid"]:
        flash("Không thể tự xoá chính mình", "error")
        return redirect(url_for("admin"))
    conn = db()
    bots = conn.execute("SELECT * FROM bots WHERE owner_id=?", (uid,)).fetchall()
    for b in bots:
        stop_bot(b)
        import shutil
        try: shutil.rmtree(bot_dir(b))
        except Exception: pass
    conn.execute("DELETE FROM bots WHERE owner_id=?", (uid,))
    conn.execute("DELETE FROM users WHERE id=?", (uid,))
    conn.commit()
    conn.close()
    flash("Đã xoá user và toàn bộ bot của họ", "ok")
    return redirect(url_for("admin"))


@app.route("/admin/set_plan/<int:uid>", methods=["POST"])
@login_required
@admin_required
def admin_set_plan(uid):
    plan = request.form.get("plan", "Free")
    conn = db()
    conn.execute("UPDATE users SET plan=? WHERE id=?", (plan, uid))
    conn.commit()
    conn.close()
    flash("Đã cập nhật gói", "ok")
    return redirect(url_for("admin"))


# ------------------------------------------------------------------
# API trạng thái (health check / uptime monitor)
# ------------------------------------------------------------------
@app.route("/api/status")
def api_status():
    conn = db()
    total = conn.execute("SELECT COUNT(*) c FROM bots").fetchone()["c"]
    users = conn.execute("SELECT COUNT(*) c FROM users").fetchone()["c"]
    conn.close()
    return jsonify({
        "service": "Hosting By HoaiNam",
        "status": "online",
        "time": now_iso(),
        "total_bots": total,
        "running_bots": sum(1 for bid in running if is_alive(bid)),
        "total_users": users,
    })


# ------------------------------------------------------------------
# Khởi động: tự chạy lại các bot đang ở trạng thái running
# ------------------------------------------------------------------
def resume_bots():
    conn = db()
    bots = conn.execute("SELECT * FROM bots WHERE status='running'").fetchall()
    conn.close()
    for b in bots:
        start_bot(b)


init_db()
threading.Thread(target=watchdog, daemon=True).start()
resume_bots()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    print(f"\n  Hosting By HoaiNam đang chạy tại http://0.0.0.0:{port}\n")
    app.run(host="0.0.0.0", port=port, threaded=True)
