import RPi.GPIO as GPIO
import time

# GPIO-Pin für den digitalen Ausgang
SENSOR_PIN = 27  # Falls du einen anderen GPIO nutzt, ändere die Zahl hier

# GPIO einrichten
GPIO.setmode(GPIO.BCM)
GPIO.setup(SENSOR_PIN, GPIO.IN)

try:
    while True:
        feuchtigkeit = GPIO.input(SENSOR_PIN)  # 0 = Feucht, 1 = Trocken

        if feuchtigkeit == 1:
            print("💧 Boden ist trocken (1) → Bewässerung nötig!")
        else:
            print("✅ Boden ist feucht (0) → Keine Bewässerung nötig!")

        time.sleep(2)  # Alle 2 Sekunden messen

except KeyboardInterrupt:
    print("❌ Test abgebrochen")
finally:
    GPIO.cleanup()  # GPIOs zurücksetzen
