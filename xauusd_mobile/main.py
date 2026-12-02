from analysis_engine import analyse
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from urllib.request import urlopen
from datetime import datetime
import json

app = FastAPI(title="XAUUSD Mobile")

@app.get("/api/status")
def status():
    return {"status": "online", "mt5_connected": False,
            "message": "Gold API mode"}

@app.get("/api/price")
def price():
    try:
        url = "https://api.gold-api.com/price/XAU"
        with urlopen(url, timeout=10) as r:
            data = json.loads(r.read())
        return {
            "symbol": "XAUUSD",
            "price": data["price"],
            "currency": data["currency"],
            "updated": data["updatedAt"],
            "status": "live"
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/signal")
def signal():
    result = analyse()
    result["symbol"] = "XAUUSD.vx"
    return result

@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <html>
    <head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>GOLD SIGNAL PRO</title>
    <style>
    body{background:#10151f;color:white;font-family:Arial;padding:20px}
    .card{background:#202a39;padding:20px;border-radius:15px;margin:15px 0}
    h1{color:#f5c542}
    .price{font-size:32px;color:#f5c542;font-weight:bold}
    .wait{font-size:28px;color:#f5c542}
    </style>
    </head>
    <body>
    <h1>GOLD SIGNAL PRO</h1>
    <p>XAUUSD.vx | Mobile Dashboard</p>
    <div class="card">
    <h3>LIVE GOLD PRICE (USD/oz)</h3>
    <div class="price" id="price">Loading...</div>
    <p id="updated">Connecting...</p>
    <small>Source: Gold-API.com</small>
    </div>
    <div class="card">
    <h3>MARKET SIGNAL</h3>
    <div class="wait">WAIT</div>
    <p>Menunggu analisis candle</p>
    </div>
    <div class="card">
    <h3>SYSTEM STATUS</h3>
    <p id="status">Checking...</p>
    <p>MT5: Not Connected</p>
    </div>
    <script>
    async function refresh(){
      try{
        let d=await fetch('/api/price').then(r=>r.json());
        if(d.status==='live'){
          document.getElementById('price').textContent='$'+Number(d.price).toFixed(2);
          document.getElementById('updated').textContent='Updated: '+d.updated;
          document.getElementById('status').textContent='ONLINE';
        }else{
          document.getElementById('status').textContent='API ERROR';
          document.getElementById('updated').textContent=d.message;
        }
      }catch(e){
        document.getElementById('status').textContent='CONNECTION ERROR';
      }
    }
    refresh();
    setInterval(refresh,30000);
    </script>
    </body>
    </html>
    """
