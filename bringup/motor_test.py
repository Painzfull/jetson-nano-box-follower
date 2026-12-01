import Jetson.GPIO as GPIO
import time

GPIO.cleanup()
# Kullanılan pinler
PWM_PIN = 32  # PWM çıkışı için (Jetson Nano BOARD Pin 32)
IN1_PIN = 16  # Motor yön kontrol (BOARD Pin 16)
IN2_PIN = 18  # Motor yön kontrol (BOARD Pin 18)
freq = 500
# GPIO ayarları
GPIO.setmode(GPIO.BOARD)  
GPIO.setup(PWM_PIN, GPIO.OUT)
GPIO.setup(IN1_PIN, GPIO.OUT)
GPIO.setup(IN2_PIN, GPIO.OUT)

# PWM başlatılıyor (Frekans = 1000Hz)
pwm = GPIO.PWM(PWM_PIN, freq)  # PWM nesnesi oluşturuldu
pwm.start(0)  # Başlangıçta %0 duty cycle

try:
    while True:
        # Motoru ileri döndür
        GPIO.output(IN1_PIN, GPIO.HIGH)
        GPIO.output(IN2_PIN, GPIO.LOW)

        print("Motor ileri yönde dönüyor...")

        # Hız artırma
        for duty in range(0, 101, 10):  # %0'dan %100'e kadar
            if duty == 100: duty = 99
            pwm.ChangeDutyCycle(duty)
            print(f"Hız: %{duty}")
            time.sleep(1.5)

        # Hız azaltma
        for duty in range(100, -1, -10):
            if duty == 100: duty = 99
            pwm.ChangeDutyCycle(duty)
            print(f"Hız: %{duty}")
            time.sleep(1.5)

        # Motoru durdur
        GPIO.output(IN1_PIN, GPIO.LOW)
        GPIO.output(IN2_PIN, GPIO.LOW)
        pwm.ChangeDutyCycle(0)
        print("Motor durdu.")
        time.sleep(2)

        # Motoru geri döndür
        GPIO.output(IN1_PIN, GPIO.LOW)
        GPIO.output(IN2_PIN, GPIO.HIGH)
        pwm.ChangeDutyCycle(99)  # %50 hızla geri
        print("Motor geri yönde dönüyor...")
        time.sleep(3)

except KeyboardInterrupt:
    print("Çıkış yapılıyor...")
finally:
    pwm.stop()
    GPIO.cleanup()

