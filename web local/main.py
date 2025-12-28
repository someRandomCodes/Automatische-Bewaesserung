from flask import Flask, jsonify, render_template
import RPi.GPIO as GPIO
import time
import threading
import atexit
from datetime import datetime

# GPIO-Pins
SENSOR_PIN = 27  
RELAIS_PIN = 17  

# GPIO einrichten
GPIO.setmode(GPIO.BCM)
GPIO.setup(SENSOR_PIN, GPIO.IN)
GPIO.setup(RELAIS_PIN, GPIO.IN)

# Status-Variable
status = {"bewässerung": False, "feuchtigkeit": "Unbekannt"}

# Flask-App starten
app = Flask(__name__)

def log_schreiben(nachricht):
    """Schreibt Log-Nachrichten in eine Datei."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("bewässerung.log", "a") as logdatei:
        logdatei.write(f"[{timestamp}] {nachricht}\n")

def ist_boden_trocken():
    """Misst die Bodenfeuchtigkeit dreimal in 1 Sekunde."""
    messwerte = []
    for _ in range(3):
        messwerte.append(GPIO.input(SENSOR_PIN))
        time.sleep(0.3)
    
    return all(messwert == 1 for messwert in messwerte)

def bewässerungsschleife():
    """Läuft unabhängig im Hintergrund und prüft den Feuchtigkeitsstatus."""
    global status
    while True:
        trocken = ist_boden_trocken()
        status["feuchtigkeit"] = "Trocken" if trocken else "Feucht"

        if trocken:
            print("💧 Boden ist trocken! Pumpe AN für 10 Sekunden")
            log_schreiben("Boden trocken -> Pumpe AN für 10 Sekunden")
            status["bewässerung"] = True

            GPIO.setup(RELAIS_PIN, GPIO.OUT)
            GPIO.output(RELAIS_PIN, GPIO.LOW)
            time.sleep(10)

            print("🚫 Pumpe AUS")
            log_schreiben("Pumpe AUS")
            GPIO.output(RELAIS_PIN, GPIO.HIGH)
            GPIO.setup(RELAIS_PIN, GPIO.IN)
            status["bewässerung"] = False

        else:
            print("✅ Boden ist feucht. Keine Bewässerung nötig.")
            log_schreiben("Boden feucht -> Keine Bewässerung")
            GPIO.setup(RELAIS_PIN, GPIO.IN)
            status["bewässerung"] = False

        time.sleep(30)

# Hintergrund-Thread starten
threading.Thread(target=bewässerungsschleife, daemon=True).start()

@app.route('/')
def index():
    return render_template("index.html", status=status)

@app.route('/status')
def status_api():
    return jsonify(status)

@app.route('/logs')
def zeige_logs():
    """Zeigt die letzten 20 Log-Einträge an."""
    try:
        with open("bewässerung.log", "r") as logdatei:
            logs = logdatei.readlines()[-20:]  # Zeige nur die letzten 20 Zeilen an
    except FileNotFoundError:
        logs = ["Keine Logs gefunden"]
    return "<br>".join(logs)

# Sicherstellen, dass GPIOs aufgeräumt werden, wenn das Skript beendet wird
atexit.register(GPIO.cleanup)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
