import requests
import time
import RPi.GPIO as GPIO
import random  # Simuliert Sensorwerte (ersetzen durch echten Sensor-Code)

# GPIO-Setup
PUMP_PIN = 17      # GPIO-Pin für die Bewässerungspumpe
GPIO.setmode(GPIO.BCM)
GPIO.setup(PUMP_PIN, GPIO.OUT)
GPIO.output(PUMP_PIN, GPIO.LOW)  # Pumpe standardmäßig aus

# API-Endpunkte
STATUS_URL = "https://deine-api-url.com/status.php"
SENSOR_URL = "https://deine-api-url.com/sensor.php"

# Schwellwerte für Automatikmodus
FEUCHTIGKEIT_MIN = 30  # Wenn unter diesem Wert -> Bewässerung an
FEUCHTIGKEIT_MAX = 50  # Wenn über diesem Wert -> Bewässerung aus

# Timer für Sensor-Datenbank-Updates
letzte_speicherung = time.time()

def lese_bodenfeuchtigkeit():
    """Simuliert einen Sensorwert (ersetzen durch echten Sensor-Code)"""
    return random.uniform(20, 60)  # Zufälliger Wert zw. 20 und 60%

def schalte_bewässerung(ein):
    """Steuert die Pumpe basierend auf dem Status"""
    if ein:
        GPIO.output(PUMP_PIN, GPIO.HIGH)
        print("💧 Bewässerung AN")
    else:
        GPIO.output(PUMP_PIN, GPIO.LOW)
        print("🚫 Bewässerung AUS")

def hole_status():
    """Liest den aktuellen Status und Automatik-Modus aus der Datenbank"""
    try:
        response = requests.get(STATUS_URL, timeout=5)
        if response.status_code == 200:
            return response.json()
        else:
            print("❌ Fehler beim Abrufen des Status:", response.status_code)
            return None
    except requests.RequestException as e:
        print("❌ Fehler bei der Serververbindung:", e)
        return None

def sende_sensorwert(feuchtigkeit):
    """Sendet den Bodenfeuchtigkeitswert an die Datenbank (nur alle 20 Minuten)"""
    global letzte_speicherung
    jetzt = time.time()
    
    if jetzt - letzte_speicherung >= 1200:  # 20 Minuten = 1200 Sekunden
        try:
            data = {"feuchtigkeit": feuchtigkeit}
            response = requests.post(SENSOR_URL, json=data, timeout=5)
            if response.status_code == 200:
                print(f"✅ Sensorwert gespeichert: {feuchtigkeit}%")
                letzte_speicherung = jetzt
            else:
                print("❌ Fehler beim Senden:", response.status_code)
        except requests.RequestException as e:
            print("❌ Fehler bei der Serververbindung:", e)

def steuerung():
    """Hauptlogik der Bewässerung"""
    while True:
        status_data = hole_status()

        if status_data:
            automatik = status_data.get("automatik", 0)
            status = status_data.get("status", 0)

            feuchtigkeit = lese_bodenfeuchtigkeit()
            sende_sensorwert(feuchtigkeit)  # Speichert den Wert nur alle 20 Min.

            if automatik == 1:
                # Automatische Steuerung anhand des Feuchtigkeitswerts
                if feuchtigkeit < FEUCHTIGKEIT_MIN:
                    schalte_bewässerung(True)
                elif feuchtigkeit > FEUCHTIGKEIT_MAX:
                    schalte_bewässerung(False)
            else:
                # Manuelle Steuerung (nimmt einfach den Wert aus `status`)
                schalte_bewässerung(status == 1)

        time.sleep(30)  # Status alle 30 Sekunden abrufen

try:
    steuerung()
except KeyboardInterrupt:
    print("🚫 Programm beendet")
    GPIO.cleanup()
