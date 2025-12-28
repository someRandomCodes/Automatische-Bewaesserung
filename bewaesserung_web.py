from flask import Flask, render_template, jsonify
import RPi.GPIO as GPIO
import time

# GPIO-Pins
SENSOR_PIN = 27  # Bodenfeuchtigkeitssensor
RELAIS_PIN = 17  # Relais für die Pumpe

# GPIO einrichten
GPIO.setmode(GPIO.BCM)
GPIO.setup(SENSOR_PIN, GPIO.IN)
GPIO.setup(RELAIS_PIN, GPIO.OUT)
GPIO.output(RELAIS_PIN, GPIO.HIGH)  # Relais standardmäßig AUS

app = Flask(__name__)

def ist_boden_trocken():
    """Misst die Bodenfeuchtigkeit dreimal in 1 Sekunde"""
    messwerte = []
    for _ in range(3):
        messwerte.append(GPIO.input(SENSOR_PIN))
        time.sleep(0.3)
    return all(messwert == 1 for messwert in messwerte)

def pumpe_steuern(status):
    """Steuert die Pumpe: True = AN, False = AUS"""
    if status:
        GPIO.output(RELAIS_PIN, GPIO.LOW)  # Relais AN
        return "Pumpe AN"
    else:
        GPIO.output(RELAIS_PIN, GPIO.HIGH)  # Relais AUS
        return "Pumpe AUS"

@app.route("/")
def index():
    """Webseite mit Statusanzeige"""
    feuchtigkeit = "Trocken" if ist_boden_trocken() else "Feucht"
    pumpe_status = "AN" if GPIO.input(RELAIS_PIN) == GPIO.LOW else "AUS"
    return render_template("index.html", feuchtigkeit=feuchtigkeit, pumpe_status=pumpe_status)

@app.route("/status")
def status():
    """API: Gibt den Status von Pumpe & Feuchtigkeit als JSON zurück"""
    return jsonify({
        "bodenfeuchtigkeit": "Trocken" if ist_boden_trocken() else "Feucht",
        "pumpe": "AN" if GPIO.input(RELAIS_PIN) == GPIO.LOW else "AUS"
    })

@app.route("/pumpe/an")
def pumpe_an():
    """API: Schaltet die Pumpe ein"""
    return pumpe_steuern(True)

@app.route("/pumpe/aus")
def pumpe_aus():
    """API: Schaltet die Pumpe aus"""
    return pumpe_steuern(False)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
