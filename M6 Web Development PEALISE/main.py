import os, certifi, requests # # Модулі запитів і SSL
from flask import Flask, jsonify, render_template_string, request, session # # Веб-фреймворк Flask

# # SSL і налаштування Flask
os.environ.setdefault("SSL_CERT_FILE", certifi.where())
app = Flask(__name__)
app.secret_key = "dev-key"

# # Точки областей, швидкі міста/селища/села та коди опадів
UA_POINTS = [
    {"name": "Говерла", "lat": 48.1603, "lon": 24.5000},
    {"name": "Чернівці", "lat": 48.2915, "lon": 25.9403},
    {"name": "Київ", "lat": 50.4501, "lon": 30.5234},
    {"name": "Львів", "lat": 49.8397, "lon": 24.0297},
    {"name": "Одеса", "lat": 46.4825, "lon": 30.7233},
    {"name": "Харків", "lat": 49.9935, "lon": 36.2304},
    {"name": "Дніпро", "lat": 48.4647, "lon": 35.0462},
    {"name": "Ужгород", "lat": 48.6208, "lon": 22.2879},
]
QUICK_CITIES = [
    "Чернівці", "Київ", "Львів", "Одеса", "Харків", "Дніпро",
    "Ужгород", "Івано-Франківськ", "Тернопіль", "Вінниця",
    "Яремче", "Славське", "Вижниця", "Хотин", "Ворохта", "Затока"
]
RAIN_CODES = (51, 53, 55, 61, 63, 65, 80, 81, 82, 95, 96, 99)

# # HTML + CSS + JS
HTML = """<!doctype html>
<html lang="uk">
<head>
  <!-- # Заголовок, шрифт, Leaflet і Chart.js -->
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Погода в Україні</title>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Caveat:wght@600;700&family=Mountains+of+Christmas:wght@700&display=swap">
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>
    /* # Теми, шрифт і загальний фон */
    *{box-sizing:border-box}
    body{margin:0;min-height:100vh;font-family:system-ui,-apple-system,sans-serif;color:#0f172a;display:flex;justify-content:center;padding:20px 18px 150px;overflow-x:hidden;background:linear-gradient(135deg,#dbeafe,#fef9c3)}
    h3,.temp,.bubble{font-family:"Mountains of Christmas","Caveat",cursive,sans-serif;letter-spacing:.4px}
    h3{font-size:28px;margin:0}
    body.dark{background:linear-gradient(135deg,#0b1120,#1e293b);color:#f8fafc}
    body.dark .card,body.dark .box,body.dark .day,body.dark .ua-item,#giftHud,#sug{background:rgba(30,41,59,.94);color:#f8fafc;border-color:#334155}
    body.dark button,body.dark .chip,body.dark input{background:rgba(15,23,42,.88);color:#f8fafc;border-color:#475569}
    body.cold{background:linear-gradient(160deg,#1d4ed8,#e0f2fe)}
    body.rainy{background:linear-gradient(160deg,#1e293b,#94a3b8)}
    body.summer{background:linear-gradient(160deg,#0284c7,#fde047)}

    /* # Сітка, картки, кнопки та погода */
    .layout{width:100%;max-width:980px;display:flex;flex-direction:column;gap:18px;position:relative;z-index:2}
    @media(min-width:880px){.layout{display:grid;grid-template-columns:320px 1fr;column-gap:28px;align-items:start}}
    .row{display:flex;gap:8px;margin-bottom:10px;align-items:center;flex-wrap:wrap}
    .between{justify-content:space-between}
    input{flex:1;min-width:160px;padding:10px 12px;border-radius:10px;border:1px solid #cbd5e1;font-size:15px;background:rgba(255,255,255,.94);color:#0f172a}
    button,.chip{padding:8px 12px;border-radius:10px;border:1px solid #cbd5e1;background:rgba(255,255,255,.92);color:#0f172a;text-decoration:none;font-size:13px;cursor:pointer;transition:.15s}
    button:hover,.chip:hover{transform:translateY(-1px)}
    button.main{background:#2563eb;color:#fff;border:none;font-weight:600}
    .card,.box{background:rgba(255,255,255,.92);backdrop-filter:blur(6px);padding:14px;border-radius:14px;margin-top:10px;border:1px solid rgba(255,255,255,.65);box-shadow:0 6px 18px rgba(15,23,42,.08)}
    .temp{font-size:46px;font-weight:700;line-height:1;margin:4px 0}
    .badge{background:#eff6ff;color:#1d4ed8;padding:3px 9px;border-radius:999px;font-size:12px;font-weight:700}
    .mini-hours{display:flex;gap:6px;flex-wrap:wrap}
    .mini-hr{background:rgba(37,99,235,.1);padding:5px 9px;border-radius:10px;font-size:12px;text-align:center}
    .err{background:#fee2e2;color:#991b1b;padding:10px 12px;border-radius:10px;margin-top:8px;font-weight:500}
    .alert-danger{background:#dc2626;color:#fff;padding:10px 12px;border-radius:10px;margin-top:8px;font-weight:700}
    .ua-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}
    .ua-item{background:rgba(255,255,255,.88);padding:8px 4px;border-radius:10px;text-align:center;text-decoration:none;color:inherit;font-size:12px;border:1px solid #e2e8f0}
    #miniMap{height:200px;border-radius:10px;margin-top:8px;z-index:5}
    .grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
    .day{background:rgba(255,255,255,.88);padding:8px;border-radius:10px;text-align:center;font-size:13px;border:1px solid #e2e8f0}

    /* # Підказки пошуку, сніг і дощ */
    .search-wrap{position:relative;margin-bottom:10px}
    #sug{position:absolute;top:100%;left:0;right:0;background:#fff;color:#0f172a;border:1px solid #cbd5e1;border-radius:10px;display:none;z-index:25;max-height:240px;overflow-y:auto;box-shadow:0 10px 24px rgba(0,0,0,.12)}
    .sug-item{padding:8px 12px;cursor:pointer;border-bottom:1px solid rgba(148,163,184,.2);font-size:13px}
    .sug-item:last-child{border-bottom:none}
    .flake,.drop{position:fixed;top:-20px;pointer-events:none;z-index:1}
    .flake{width:6px;height:6px;border-radius:50%;background:#fff;animation:fall linear infinite}
    .drop{width:2px;height:16px;background:rgba(224,242,254,.75);animation:fall linear infinite}
    @keyframes fall{to{transform:translateY(105vh)}}

    /* # HUD, подарунки, вогник, сніжок і персонажі внизу */
    #giftHud{position:fixed;bottom:10px;right:14px;z-index:60;background:rgba(255,255,255,.94);padding:5px 11px;border-radius:999px;border:2px solid #f59e0b;font-size:12px;font-weight:700;display:flex;align-items:center;gap:9px;box-shadow:0 4px 12px rgba(0,0,0,.1)}
    #gameToggle{padding:3px 9px;border-radius:999px;font-size:12px}
    body.hide-game .walker,body.hide-game .gift,body.hide-game .fire,body.hide-game .snowball{display:none!important}
    .gift{position:fixed;bottom:22px;z-index:45;font-size:26px;cursor:pointer;user-select:none}
    .fire,.snowball{position:fixed;bottom:34px;z-index:46;font-size:22px;pointer-events:none}
    .walker{position:fixed;bottom:10px;z-index:40;cursor:grab;user-select:none;touch-action:none;display:flex;flex-direction:column;align-items:center;opacity:.88}
    .walker:hover{opacity:1}
    .bubble{max-width:155px;background:#fff;color:#0f172a;font-size:13px;line-height:1.1;padding:4px 8px;border-radius:10px;box-shadow:0 3px 10px rgba(0,0,0,.12);margin-bottom:3px;text-align:center}
    .g-bubble{background:#fef2f2;color:#7f1d1d;border:1px solid #fca5a5}
    .s-bubble{background:#eff6ff;color:#1e3a8a;border:1px solid #93c5fd}
    .avatar{position:relative;width:72px;height:72px;display:flex;align-items:center;justify-content:center}
    .char-img{width:72px;height:72px;object-fit:contain;pointer-events:none;animation:bob .9s ease-in-out infinite alternate}
    .mood{position:absolute;top:-3px;right:-3px;font-size:18px;background:#fff;border-radius:50%;padding:1px 4px;pointer-events:none}
    @keyframes bob{from{transform:translateY(0)}to{transform:translateY(-4px)}}
  </style>
</head>
<body>
  <!-- # Опади та нижній лічильник -->
  {% if weather and weather.temp <= 0 %}{% for i in range(15) %}<div class="flake" style="left:{{(i*13)%100}}%;animation-duration:{{4+(i%4)}}s;"></div>{% endfor %}
  {% elif weather and weather.is_rain %}{% for i in range(18) %}<div class="drop" style="left:{{(i*11)%100}}%;animation-duration:{{0.6+(i%3)*0.2}}s;"></div>{% endfor %}{% endif %}
  <div id="giftHud"><span>🎁 <b id="giftCount">0</b></span><span>🔥 <b id="stolenCount">0</b></span><span>❄️ <b id="blockedCount">0</b></span><button id="gameToggle" type="button" onclick="toggleGame()">👾 Сховати</button></div>

  <!-- # Миколай, Сніговик і Грінч -->
  <div id="santaWalker" class="walker"><div id="santaSay" class="bubble">🎅 Подарунки внизу!</div><div class="avatar"><span id="santaMood" class="mood">😊</span><img class="char-img" src="/static/mykolay.png" onerror="this.outerHTML='<div style=font-size:54px>🎅</div>'"></div></div>
  <div id="snowmanWalker" class="walker"><div id="snowmanSay" class="bubble s-bubble">⛄ Сніжок проти Грінча!</div><div class="avatar"><span id="snowmanMood" class="mood">🥊</span><img class="char-img" src="/static/snowman.png" onerror="this.outerHTML='<div style=font-size:54px>⛄</div>'"></div></div>
  <div id="grinchWalker" class="walker"><div id="grinchSay" class="bubble g-bubble">😈 Поцуплю й підпалю!</div><div class="avatar"><span id="grinchMood" class="mood">🔥</span><img class="char-img" src="/static/grinch.png" onerror="this.outerHTML='<div style=font-size:54px>👹</div>'"></div></div>

  <div class="layout">
    <!-- # Карта, радар, міста та історія -->
    <aside>
      <div class="box"><div class="row between" style="margin-bottom:4px;"><strong>🛰️ Карта</strong><button type="button" onclick="toggleRadar()">🌧️ Радар</button></div><div id="miniMap"></div></div>
      <div class="box">
        <strong>📌 Міста, села та області:</strong>
        <div class="row" style="margin-top:8px;">{% for qc in quick_cities %}<a class="chip" href="/?city={{qc}}">{{qc}}</a>{% endfor %}</div>
        {% if history %}<div style="margin-top:10px;"><strong>🕒 Нещодавні:</strong> <a href="/clear" style="color:#dc2626;font-size:12px;">Очистити</a><div class="row" style="margin-top:6px;">{% for h in history %}<a class="chip" href="/?city={{h}}">{{h}}</a>{% endfor %}</div></div>{% endif %}
      </div>
    </aside>

    <!-- # Пошук, картка погоди, графік і прогноз -->
    <main>
      <div class="row between"><h3>🇺🇦 Погода</h3><div class="row" style="margin-bottom:0;"><button id="unitBtn" type="button" onclick="toggleUnit()">°F</button><button type="button" onclick="toggleDark()">🌓 Тема</button></div></div>
      <div class="search-wrap"><form method="get" class="row" autocomplete="off"><input id="cityInput" name="city" value="{{city}}" placeholder="Місто, село або область..."><button class="main" type="submit">Пошук</button></form><div id="sug"></div></div>
      <div class="row"><button type="button" onclick="myGeo()">📍 Моє місто</button><a class="chip" href="/?demo=-12">🥶 -12°C</a><a class="chip" href="/?demo=14&code=95">⚡ Гроза</a><a class="chip" href="/?demo=26">🏖️ +26°C</a><a class="chip" href="/">🔄 Скинути</a></div>

      {% if ua_board %}<div class="box"><div class="ua-grid">{% for p in ua_board %}<a class="ua-item" href="/?lat={{p.lat}}&lon={{p.lon}}&label={{p.name}}"><div>{{p.badge}} <b>{{p.name}}</b></div><div><b>{{p.temp}}°C</b></div></a>{% endfor %}</div></div>{% endif %}
      {% if error %}<div class="err">{{error}}</div>{% endif %}
      {% if danger %}<div class="alert-danger">⚠️ {{danger}}</div>{% endif %}

      <div class="card">
        <div class="row between" style="margin-bottom:0;"><div><strong>{{weather.city if weather else "Оберіть місто"}}</strong> {% if weather %}<span class="badge">{{weather.desc}}</span>{% endif %}</div>{% if weather %}<button id="copyBtn" type="button" onclick="copyWeather()">📋 Копіювати</button>{% endif %}</div>
        <div class="row between" style="margin:6px 0;">
          <div class="temp">{{(weather.temp|round|int)~"°C" if weather else "--°C"}}</div>
          {% if next_hours %}<div class="mini-hours">{% for nh in next_hours %}<div class="mini-hr"><div>{{nh.time}}</div><b>{{nh.temp}}°</b></div>{% endfor %}</div>{% endif %}
        </div>
        {% if weather %}<div>Відчувається: <b>{{weather.feels|round|int}}°C</b> | Вітер: <b>{{weather.wind}} км/год</b> ({{weather.wind_status}}) | УФ: <b>{{weather.uv}}</b> ({{weather.uv_status}})</div>{% endif %}
      </div>
      {% if advice %}<div class="box"><b>🧥 Одяг:</b> {{advice}}</div>{% endif %}
      {% if hourly_labels %}<div class="box"><canvas id="tempChart" height="120"></canvas></div>{% endif %}
      {% if forecast %}<div class="box"><div class="grid3">{% for d in forecast %}<div class="day"><b>{{d.date}}</b><br>{{d.max}}° / {{d.min}}°</div>{% endfor %}</div></div>{% endif %}
    </main>
  </div>

  <script>
    // # Тема та приховування тусовки
    if (localStorage.getItem("dark") === "1") document.body.classList.add("dark");
    function toggleDark(){ document.body.classList.toggle("dark"); localStorage.setItem("dark", document.body.classList.contains("dark") ? "1" : "0"); }
    let gameHidden = localStorage.getItem("hideGame") === "1";
    function syncGameBtn(){ document.body.classList.toggle("hide-game", gameHidden); document.getElementById("gameToggle").textContent = gameHidden ? "👾 Гра" : "👾 Сховати"; }
    function toggleGame(){ gameHidden = !gameHidden; localStorage.setItem("hideGame", gameHidden ? "1" : "0"); syncGameBtn(); }
    syncGameBtn();

    // # Карта та дощовий радар
    const miniMap = L.map("miniMap").setView([48.5, 31.2], 5);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png").addTo(miniMap);
    let radarLayer = null;
    async function loadRadar(){
      try{
        const d = await (await fetch("https://api.rainviewer.com/public/weather-maps.json")).json();
        const f = (d?.radar?.past || []).at(-1);
        if(!f) return;
        if(radarLayer) miniMap.removeLayer(radarLayer);
        radarLayer = L.tileLayer(`${d.host}${f.path}/256/{z}/{x}/{y}/2/1_1.png`, {opacity:.65}).addTo(miniMap);
      }catch(e){}
    }
    const toggleRadar = () => radarLayer && miniMap.hasLayer(radarLayer) ? miniMap.removeLayer(radarLayer) : loadRadar();
    loadRadar();
    miniMap.on("click", e => location.href = `/?lat=${e.latlng.lat.toFixed(4)}&lon=${e.latlng.lng.toFixed(4)}&label=Точка`);

    // # Пошук, географія, графік, °C/°F і копіювання
    const myGeo = () => navigator.geolocation?.getCurrentPosition(p => location.href = `/?lat=${p.coords.latitude}&lon=${p.coords.longitude}`);
    const inp = document.getElementById("cityInput"), sug = document.getElementById("sug");
    inp.addEventListener("input", async () => {
      const q = inp.value.trim();
      if(q.length < 2){ sug.style.display = "none"; return; }
      try{
        const list = await (await fetch(`/suggest?q=${encodeURIComponent(q)}`)).json();
        sug.innerHTML = list.map(x => `<div class="sug-item" onclick="location.href='/?lat=${x.lat}&lon=${x.lon}&label=${encodeURIComponent(x.name)}'"><b>${x.name}</b> <small>(${x.region})</small></div>`).join("");
        sug.style.display = list.length ? "block" : "none";
      }catch(e){ sug.style.display = "none"; }
    });
    document.addEventListener("click", e => { if(!e.target.closest(".search-wrap")) sug.style.display = "none"; });

    const labels = {{hourly_labels|tojson}}, temps = {{hourly_temps|tojson}};
    if(labels.length) new Chart(document.getElementById("tempChart"), {type:"line", data:{labels, datasets:[{label:"°C", data:temps, borderColor:"#2563eb", fill:true}]}});
    const t = {{weather.temp if weather else "null"}}, rain = {{"true" if weather and weather.is_rain else "false"}};
    if(t !== null) document.body.classList.add(t <= 0 ? "cold" : rain ? "rainy" : t >= 20 ? "summer" : "");
    let isF = false;
    function toggleUnit(){ const el = document.querySelector(".temp"); if(t === null || !el) return; isF = !isF; el.textContent = isF ? `${Math.round(t * 9 / 5 + 32)}°F` : `${Math.round(t)}°C`; document.getElementById("unitBtn").textContent = isF ? "°C" : "°F"; }
    const shareText = {{share_text|tojson}};
    function copyWeather(){ if(!shareText) return; navigator.clipboard?.writeText(shareText); const btn = document.getElementById("copyBtn"); btn.textContent = "✅"; setTimeout(() => btn.textContent = "📋 Копіювати", 1200); }

    // # Незалежний патруль персонажів без налазіння у купу
    let gifts = 0, stolen = 0, blocked = 0, tick = 0, stun = 0, tipI = 0;
    const activeGifts = [], tips = ["💡 Клік по карті покаже погоду!", "🌡️ °F перемикає шкалу градусів!", "⚡ Демо -12°C і Гроза вмикають ефекти!"];
    const laneMaxX = () => Math.max(260, document.documentElement.clientWidth - 260);
    const clampX = x => Math.min(laneMaxX(), Math.max(16, x));
    const syncHud = () => { document.getElementById("giftCount").textContent = gifts; document.getElementById("stolenCount").textContent = stolen; document.getElementById("blockedCount").textContent = blocked; };

    function spawnFire(x){
      if(gameHidden) return;
      const f = document.createElement("div"); f.className = "fire"; f.textContent = "🔥";
      f.style.left = clampX(x) + "px"; document.body.appendChild(f); setTimeout(() => f.remove(), 1600);
    }

    function throwSnowball(){
      if(gameHidden) return;
      const sb = document.createElement("div"); sb.className = "snowball"; sb.textContent = "❄️";
      let sx = snowman.x() + 24; sb.style.left = sx + "px"; document.body.appendChild(sb);
      const timer = setInterval(() => {
        const dx = grinch.x() - sx;
        if(Math.abs(dx) < 26){ clearInterval(timer); sb.remove(); blocked++; stun = 150; syncHud(); document.querySelectorAll(".fire").forEach(el => el.remove()); grinch.say("🥶", "Ой, сніжок!"); snowman.say("💪", "Відбив!"); return; }
        sx += Math.sign(dx || 1) * 7; sb.style.left = sx + "px";
      }, 25);
      setTimeout(() => { clearInterval(timer); sb.remove(); }, 1600);
    }

    function dropGift(x){
      if(gameHidden || activeGifts.length >= 3) return;
      const el = document.createElement("div"); el.className = "gift"; el.textContent = "🎁";
      const gx = clampX(x); el.style.left = gx + "px";
      const item = { el, x: gx };
      el.onclick = () => { const i = activeGifts.indexOf(item); if(i !== -1) activeGifts.splice(i, 1); el.remove(); gifts++; syncHud(); santa.say("🥳", `Зібрав: ${gifts}`); };
      activeGifts.push(item); document.body.appendChild(el);
    }

    function createChar(id, sayId, moodId, ratio, vx, onTap){
      const el = document.getElementById(id), sayEl = document.getElementById(sayId), moodEl = document.getElementById(moodId);
      let drag = false, moved = false, ox = 0, x = clampX(laneMaxX() * ratio);
      el.style.left = x + "px";
      el.onpointerdown = e => { drag = true; moved = false; ox = e.clientX - x; el.setPointerCapture(e.pointerId); };
      el.onpointermove = e => { if(!drag) return; moved = true; x = clampX(e.clientX - ox); el.style.left = x + "px"; };
      el.onpointerup = e => { drag = false; if(el.hasPointerCapture(e.pointerId)) el.releasePointerCapture(e.pointerId); if(!moved && onTap) onTap(); };
      return {
        x: () => x,
        dir: () => Math.sign(vx || 1),
        flip: () => { vx = -vx; },
        moveTo: nx => { if(drag) return; x = clampX(nx); el.style.left = x + "px"; },
        step: () => { if(drag) return; x += vx; if(x <= 16 || x >= laneMaxX()) vx = -vx; x = clampX(x); el.style.left = x + "px"; },
        say: (m, s) => { moodEl.textContent = m; sayEl.textContent = s; }
      };
    }

    // # Три персонажі на різних ділянках і захист від злипання
    const santa = createChar("santaWalker", "santaSay", "santaMood", 0.08, 0.55, () => santa.say("💡", tips[tipI++ % tips.length]));
    const snowman = createChar("snowmanWalker", "snowmanSay", "snowmanMood", 0.45, -0.5, () => { throwSnowball(); snowman.say("❄️", "Сніжок у Грінча!"); });
    const grinch = createChar("grinchWalker", "grinchSay", "grinchMood", 0.82, -0.6, () => { spawnFire(grinch.x() + 15); grinch.say("🔥", "Підпалив!"); });

    function separateChars(){
      const list = [santa, snowman, grinch];
      for(let i = 0; i < list.length; i++){
        for(let j = i + 1; j < list.length; j++){
          const dx = list[j].x() - list[i].x();
          if(Math.abs(dx) < 125){
            const push = (125 - Math.abs(dx)) * 0.5 * Math.sign(dx || (j - i));
            list[i].moveTo(list[i].x() - push);
            list[j].moveTo(list[j].x() + push);
          }
        }
      }
    }

    function loop(){
      if(!gameHidden){
        tick++;
        if(tick % 480 === 0) dropGift(santa.x() + 45);
        santa.step();
        snowman.step();
        if(stun > 0) stun--;
        const gx = grinch.x();
        if(stun === 0 && tick % 300 === 0) throwSnowball();
        if(stun === 0 && activeGifts.length){
          const target = activeGifts[0];
          grinch.moveTo(gx + Math.sign(target.x - gx) * 0.85);
          if(Math.abs(gx - target.x) < 28){ activeGifts.shift(); target.el.remove(); stolen++; syncHud(); spawnFire(target.x); grinch.say("😈", `Поцупив: ${stolen}`); }
        } else { grinch.step(); }
        separateChars();
      }
      requestAnimationFrame(loop);
    }
    window.addEventListener("resize", separateChars);
    syncHud();
    requestAnimationFrame(loop);
  </script>
</body>
</html>"""

# # Запити до Open-Meteo та текстові описи
def api_get(url, params, timeout=10):
    return requests.get(url, params=params, timeout=timeout, verify=certifi.where()).json()

def weather_desc(code: int):
    if code == 0: return "☀️ Ясно"
    if code in (1, 2, 3): return "⛅ Хмарно"
    if code in (45, 48): return "🌫️ Туман"
    if code in (71, 73, 75, 77, 85, 86): return "❄️ Сніг"
    if code in (95, 96, 99): return "⚡ Гроза"
    if code in RAIN_CODES: return "🌧️ Дощ"
    return "🌤️ Мінлива"

def wind_desc(speed: float):
    return "слабкий" if speed < 12 else "помірний" if speed < 25 else "сильний" if speed < 40 else "шторм"

def uv_desc(uv: float):
    return "низький" if uv < 3 else "помірний" if uv < 6 else "високий"

# # Дані погоди, табло областей, поради та пошук населених пунктів
def get_ua_leaderboard():
    try:
        rows = api_get("https://api.open-meteo.com/v1/forecast", {"latitude": ",".join(str(p["lat"]) for p in UA_POINTS), "longitude": ",".join(str(p["lon"]) for p in UA_POINTS), "current": "temperature_2m"}, 8)
        if isinstance(rows, dict): rows = [rows]
        return [{**p, "temp": round(r["current"]["temperature_2m"]), "badge": "🌡️"} for p, r in zip(UA_POINTS, rows) if r.get("current")]
    except Exception:
        return []

def get_weather(lat: float, lon: float, label: str):
    r = api_get("https://api.open-meteo.com/v1/forecast", {"latitude": lat, "longitude": lon, "current": "temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m,weather_code", "hourly": "temperature_2m", "daily": "temperature_2m_max,temperature_2m_min,sunrise,sunset,uv_index_max", "forecast_days": 3, "timezone": "auto"})
    c, h, d = r["current"], r.get("hourly", {}), r["daily"]
    code, wind, uv = int(c.get("weather_code", 0)), c["wind_speed_10m"], round(d["uv_index_max"][0], 1)
    w = {"city": label, "lat": lat, "lon": lon, "temp": c["temperature_2m"], "feels": c["apparent_temperature"], "wind": wind, "wind_status": wind_desc(wind), "code": code, "desc": weather_desc(code), "is_rain": code in RAIN_CODES, "uv": uv, "uv_status": uv_desc(uv)}
    forecast = [{"date": dt[5:], "max": round(hi), "min": round(lo)} for dt, hi, lo in zip(d["time"], d["temperature_2m_max"], d["temperature_2m_min"])]
    h_times, h_vals = [t[11:16] for t in h.get("time", [])[:24]], [round(v, 1) for v in h.get("temperature_2m", [])[:24]]
    return w, forecast, h_times, h_vals, [{"time": h_times[i], "temp": round(h_vals[i])} for i in range(3, min(15, len(h_times)), 3)]

def get_danger_alert(w):
    a = []
    if w["temp"] <= -10: a.append("Мороз нижче -10°C!")
    if w["wind"] >= 40: a.append(f"Шторм ({w['wind']} км/год)!")
    if w["code"] in (95, 96, 99): a.append("Гроза!")
    return " ".join(a)

def advice_text(w):
    p = ["Тепла куртка і шапка." if w["temp"] < -5 else "Куртка або кофта." if w["temp"] <= 10 else "Легкий одяг."]
    if w["wind"] >= 20: p.append("Вітряно.")
    if w["is_rain"]: p.append("Візьміть парасолю.")
    return " ".join(p)

def ua_places(q: str, limit: int = 10):
    clean = q.replace("область", "").replace("обл.", "").replace("село", "").replace("с.", "").replace("місто", "").replace("м.", "").strip() or q
    res = api_get("https://geocoding-api.open-meteo.com/v1/search", {"name": clean, "count": limit, "language": "uk", "countryCode": "UA"}).get("results") or []
    return [{"name": x["name"], "region": ", ".join(part for part in (x.get("admin2"), x.get("admin1")) if part) or "Україна", "lat": x["latitude"], "lon": x["longitude"]} for x in res]

def remember(name: str):
    session["h"] = ([name] + [x for x in session.get("h", []) if x != name])[:6]

# # Маршрути та запуск сервера
@app.route("/clear")
def clear_history():
    session.pop("h", None)
    return index()

@app.route("/suggest")
def suggest():
    q = request.args.get("q", "").strip()
    return jsonify(ua_places(q) if len(q) >= 2 else [])

@app.route("/")
def index():
    city, demo = request.args.get("city", "").strip(), request.args.get("demo")
    lat, lon, label = request.args.get("lat"), request.args.get("lon"), request.args.get("label", "Моє місце")
    weather = error = None
    forecast = h_labels = h_temps = next_hours = []
    try:
        if demo is not None:
            t, code = float(demo), int(request.args.get("code", 0))
            wind, uv = 10, (5.5 if t >= 20 else 1.2)
            weather = {"city": "Тест", "temp": t, "feels": t - 2, "wind": wind, "wind_status": wind_desc(wind), "code": code, "desc": weather_desc(code), "is_rain": code in RAIN_CODES, "uv": uv, "uv_status": uv_desc(uv)}
            forecast = [{"date": f"День {i}", "max": round(t + 2), "min": round(t - 3)} for i in (1, 2, 3)]
            h_labels, h_temps = [f"{h:02d}:00" for h in range(0, 24, 3)], [round(t - 2 + (i % 4), 1) for i in range(8)]
            next_hours = [{"time": h_labels[i], "temp": round(h_temps[i])} for i in range(1, 5)]
        elif lat and lon:
            weather, forecast, h_labels, h_temps, next_hours = get_weather(float(lat), float(lon), label)
        elif city:
            places = ua_places(city, limit=1)
            if not places: raise ValueError("Населений пункт або область в Україні не знайдено")
            p = places[0]
            weather, forecast, h_labels, h_temps, next_hours = get_weather(p["lat"], p["lon"], p["name"])
            remember(p["name"])
    except Exception as e:
        error = str(e)

    share_text = f"{weather['city']}: {round(weather['temp'])}°C, {weather['desc']}" if weather else ""
    return render_template_string(HTML, city=city, weather=weather, forecast=forecast, hourly_labels=h_labels, hourly_temps=h_temps, next_hours=next_hours, danger=get_danger_alert(weather) if weather else None, advice=advice_text(weather) if weather else None, ua_board=get_ua_leaderboard(), quick_cities=QUICK_CITIES, error=error, history=session.get("h", []), share_text=share_text)

if __name__ == "__main__":
    app.run(debug=True)