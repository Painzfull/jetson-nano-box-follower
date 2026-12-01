import Jetson.GPIO as GPIO
import time

# Kullanacağın GPIO pin numarası
PIN = 18  # Örneğin pin 18 (BOARD pin 12'ye karşılık geliyor)

# Pin numaralandırma modu seç (BOARD veya BCM)
GPIO.setmode(GPIO.BOARD)

# PIN çıkış olarak ayarlanıyor
GPIO.setup(PIN, GPIO.OUT)

try:
    while True:
        GPIO.output(PIN, GPIO.HIGH)  # Pin HIGH (3.3V) yapılır
        print("LED ON")
        time.sleep(2)                # 1 saniye bekle
        GPIO.output(PIN, GPIO.LOW)   # Pin LOW (0V) yapılır
        print("LED OFF")
        time.sleep(2)                # 1 saniye bekle
except KeyboardInterrupt:
    print("Çıkış yapılıyor...")
finally:
    GPIO.cleanup()  # Pinleri sıfırla

