import RPi.GPIO as GPIO
import time

# GPIO-Pins
SENSOR_PIN = 27  # Digitaler Ausgang des HW-103 Sensors (DO)
RELAIS_PIN = 17  # Relais für die Pumpe

# GPIO einrichten
GPIO.setmode(GPIO.BCM)
GPIO.setup(SENSOR_PIN, GPIO.IN)

# Standardzustand der Pumpe: GPIO erstmal auf INPUT lassen
GPIO.setup(RELAIS_PIN, GPIO.IN)

def ist_boden_trocken():
    """
    Misst die Bodenfeuchtigkeit dreimal in 1 Sekunde
    und gibt True zurück, wenn alle drei Werte trocken (1) sind.
    """
    messwerte = []
    for _ in range(3):  # Drei Messungen machen
        messwerte.append(GPIO.input(SENSOR_PIN))
        time.sleep(0.3)  # 300ms warten zwischen den Messungen
    
    # Wenn ALLE Messwerte trocken (1) sind, dann ist der Boden wirklich trocken
    return all(messwert == 1 for messwert in messwerte)

try:
    while True:
        if ist_boden_trocken():  # Nur wenn alle Messwerte trocken sind, Pumpe einschalten
            print("💧 Boden ist trocken! Pumpe AN für 10 Sekunden")
            
            GPIO.setup(RELAIS_PIN, GPIO.OUT)  # Nur wenn nötig, auf OUTPUT setzen
            GPIO.output(RELAIS_PIN, GPIO.LOW)  # Relais AN
            
            time.sleep(10)  # Pumpe läuft für 10 Sekunden
            
            print("🚫 Pumpe AUS")
            GPIO.output(RELAIS_PIN, GPIO.HIGH)  # Relais AUS
            time.sleep(1)
            GPIO.setup(RELAIS_PIN, GPIO.IN)  # GPIO zurücksetzen, damit nichts schaltet

        else:
            print("✅ Boden ist feucht. Keine Bewässerung nötig.")
            GPIO.setup(RELAIS_PIN, GPIO.IN)  # Direkt INPUT setzen, damit kein Signal anliegt

        time.sleep(30)  # Alle 30 Sekunden prüfen

except KeyboardInterrupt:
    print("❌ Steuerung gestoppt")
finally:
    GPIO.cleanup()  # GPIO zurücksetzen
