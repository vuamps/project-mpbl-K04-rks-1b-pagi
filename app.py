"""app.py - server Flask Veriscan: API + file statis + pencatatan log."""
import json, logging, os
from logging.handlers import RotatingFileHandler
from flask import Flask, jsonify, request, send_from_directory
from detector import analyze

BASE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(BASE, "logs"), exist_ok=True)

# ---- LOG: semua hasil disimpan di logs/veriscan.log ----
log = logging.getLogger("veriscan")
log.setLevel(logging.INFO)
fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
for h in (RotatingFileHandler(os.path.join(BASE, "logs", "veriscan.log"), maxBytes=1_000_000, backupCount=3, encoding="utf-8"),
          logging.StreamHandler()):
    h.setFormatter(fmt)
    log.addHandler(h)

app = Flask(__name__, static_folder="static", static_url_path="")
with open(os.path.join(BASE, "scenarios.json"), encoding="utf-8") as f:
    SCENARIOS = json.load(f)


def preview(text, n=60):
    """Hanya potongan awal pesan yang dicatat (menjaga privasi)."""
    t = " ".join(text.split())
    return t[:n] + ("..." if len(t) > n else "")


def fail(msg, code=400):
    log.warning("ERROR %s | %s", code, msg)
    return jsonify(error=msg), code


@app.get("/")
def home():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/scenarios")
def scenarios():
    return jsonify([{"id": s["id"], "title": s["title"], "teaser": s["teaser"]} for s in SCENARIOS])


@app.get("/api/scenarios/<int:sid>")
def scenario(sid):
    s = next((x for x in SCENARIOS if x["id"] == sid), None)
    if not s:
        return fail("Scenario not found", 404)
    return jsonify({k: s[k] for k in ("id", "title", "sender", "text")})


@app.post("/api/analyze")
def api_analyze():
    text = str((request.get_json(silent=True) or {}).get("text", "")).strip()
    if not text:
        return fail("Please paste a message or link first.")
    if len(text) > 500:
        return fail("Message is too long (max 500 characters).")
    r = analyze(text)
    log.info("ANALYZE | score=%s level=%s indicators=%s len=%s text=%r", r["score"], r["level"],
             [i["id"] for i in r["indicators"]], len(text), preview(text))
    return jsonify(r)


@app.post("/api/simulation/answer")
def api_sim():
    d = request.get_json(silent=True) or {}
    s = next((x for x in SCENARIOS if x["id"] == d.get("scenario_id")), None)
    if not s or d.get("answer") not in ("yes", "no"):
        return fail("Invalid scenario or answer.")
    r = analyze(s["text"])
    ok = d["answer"] == ("no" if s["label"] == "rendah" else "yes")
    r["sim"] = {"title": s["title"], "user_score": 100 if ok else 0,
                "classification": "Fraud Fighter" if ok else "Easily Hooked"}
    log.info("SIMULATION | scenario=%s answer=%s correct=%s system_score=%s", s["id"], d["answer"], ok, r["score"])
    return jsonify(r)


@app.post("/api/feedback")
def api_feedback():
    d = request.get_json(silent=True) or {}
    rating = d.get("rating")
    if not isinstance(rating, int) or isinstance(rating, bool) or not 1 <= rating <= 5:
        return fail("Please choose a star rating.")
    comment = str(d.get("comment", ""))[:300]
    log.info("FEEDBACK | rating=%s comment=%r", rating, comment)
    return jsonify(ok=True)


if __name__ == "__main__":
    log.info("Veriscan started")
    app.run(host="127.0.0.1", port=5000, debug=True)