from threading import Thread
from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/")
def home():
    return "I am alive"


@app.route("/api/healthz")
def healthz():
    return jsonify({"status": "ok"})


def run():
    app.run(host="0.0.0.0", port=8000)


def keep_alive():
    t = Thread(target=run)
    t.daemon = True
    t.start()
