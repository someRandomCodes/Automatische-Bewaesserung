import RPi.GPIO as GPIO
import time

# GPIO-Pin für das Relais
RELAIS_PIN = 17  

# GPIO einrichten
GPIO.setmode(GPIO.BCM)
GPIO.setup(RELAIS_PIN, GPIO.OUT)

try:
    print("🔵 Relais AN (Pumpe ein)")
    GPIO.output(RELAIS_PIN, GPIO.HIGH)  # Relais EIN
    time.sleep(5)  # 5 Sekunden warten

    print("🔴 Relais AUS (Pumpe aus)")
    GPIO.output(RELAIS_PIN, GPIO.LOW)   # Relais AUS

except KeyboardInterrupt:
    print("❌ Test abgebrochen")

finally:
    GPIO.cleanup()  # GPIO zurücksetzen
    print("✅ GPIO gereinigt")
