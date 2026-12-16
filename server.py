import os
from datetime import datetime, timezone
from flask import Flask, request, jsonify
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
import requests

app = Flask(__name__)
MAX_SCORE = 1_000_000_000
SUPABASE_URL = os.environ["SUPABASE_URL"].rstrip("/")
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
SECRET_KEY = os.environ["SECRET_KEY"]
PINS = {"1": os.environ["PLAYER1_PIN"], "2": os.environ["PLAYER2_PIN"]}
serializer = URLSafeTimedSerializer(SECRET_KEY, salt="geek-battle-session")

def db_headers():
    return {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}",
            "Content-Type": "application/json", "Prefer": "return=representation"}

def db_get(path, params=None):
    r = requests.get(f"{SUPABASE_URL}/rest/v1/{path}", headers=db_headers(), params=params, timeout=15)
    r.raise_for_status()
    return r.json()

def db_post(path, payload):
    r = requests.post(f"{SUPABASE_URL}/rest/v1/{path}", headers=db_headers(), json=payload, timeout=15)
    r.raise_for_status()
    return r.json()

def db_patch(path, params, payload):
    r = requests.patch(f"{SUPABASE_URL}/rest/v1/{path}", headers=db_headers(), params=params,
                       json=payload, timeout=15)
    r.raise_for_status()
    return r.json()

def current_player():
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    try:
        data = serializer.loads(auth[7:], max_age=60*60*24*30)
        return data.get("player")
    except (BadSignature, SignatureExpired):
        return None

@app.get("/")
def home():
    return jsonify({"app": "GEEK BATTLE API", "status": "online"})

@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    player = str(data.get("player", ""))
    pin = str(data.get("pin", ""))
    if player not in PINS or pin != PINS[player]:
        return jsonify({"error": "Pseudo ou code incorrect."}), 401
    token = serializer.dumps({"player": player})
    return jsonify({"token": token, "player": player})

@app.get("/api/state")
def state():
    player = current_player()
    if not player:
        return jsonify({"error": "Connexion expirée."}), 401
    rows = db_get("geek_battle_scores", {"id": "eq.1", "select": "*"})
    if not rows:
        return jsonify({"error": "Initialisez la base de données avec le fichier database.sql."}), 503
    events = db_get("geek_battle_history", {"select": "*", "order": "created_at.desc", "limit": "30"})
    return jsonify({"scores": rows[0], "history": events, "me": player, "max": MAX_SCORE})

@app.post("/api/points")
def points():
    player = current_player()
    if not player:
        return jsonify({"error": "Connexion expirée."}), 401
    data = request.get_json(silent=True) or {}
    try:
        amount = int(data.get("amount"))
    except (TypeError, ValueError):
        return jsonify({"error": "Nombre de points invalide."}), 400
    if amount <= 0 or amount > MAX_SCORE:
        return jsonify({"error": "Entre 1 et 1 milliard de points sont autorisés par opération."}), 400

    rows = db_get("geek_battle_scores", {"id": "eq.1", "select": "*"})
    if not rows:
        return jsonify({"error": "Base de données non initialisée."}), 503
    row = rows[0]
    field = "player1_score" if player == "1" else "player2_score"
    new_score = min(MAX_SCORE, int(row[field]) + amount)
    db_patch("geek_battle_scores", {"id": "eq.1"}, {field: new_score, "updated_at": datetime.now(timezone.utc).isoformat()})
    db_post("geek_battle_history", {"player": player, "change": new_score-int(row[field]),
                                    "new_score": new_score, "created_at": datetime.now(timezone.utc).isoformat()})
    return jsonify({"success": True, "score": new_score})

@app.get("/health")
def health():
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
