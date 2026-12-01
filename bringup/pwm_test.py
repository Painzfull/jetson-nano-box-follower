"""import Jetson.GPIO as GPIO
import time

# Kullanılacak pin (PWM uyumlu bir pin seçilmesi önemli)
PWM_PIN = 32  # BOARD pin numarası: Pin 32 = GPIO PWM2

GPIO.setmode(GPIO.BOARD)
GPIO.setup(PWM_PIN, GPIO.OUT)

# PWM objesi oluşturuluyor: frekansı 1000 Hz yapalım
pwm = GPIO.PWM(PWM_PIN, 1000)  # (pin, frequency)

pwm.start(0)  # PWM'i %0 duty cycle ile başlat

try:
    while True:
        # Duty Cycle artır
        for duty_cycle in range(0, 101, 5):  # 0% -> 100% arası
            pwm.ChangeDutyCycle(duty_cycle)
            print(f"PWM Duty Cycle: {duty_cycle}%")
            time.sleep(0.1)

        # Duty Cycle azalt
        for duty_cycle in range(100, -1, -5):
            pwm.ChangeDutyCycle(duty_cycle)
            print(f"PWM Duty Cycle: {duty_cycle}%")
            time.sleep(0.1)

except KeyboardInterrupt:
    print("Çıkış yapılıyor...")
finally:
    pwm.stop()       # PWM'i durdur
    GPIO.cleanup()   # GPIO pinlerini sıfırla

"""
import Jetson.GPIO as GPIO
import time

PWM_PIN = 32  # Jetson BOARD Pin 32

GPIO.setmode(GPIO.BOARD)
GPIO.setup(PWM_PIN, GPIO.OUT)

pwm = GPIO.PWM(PWM_PIN, 500)  # 500Hz frekans
pwm.start(0)

try:
    while True:
        for dc in range(0, 101, 5):
            pwm.ChangeDutyCycle(dc)
            print(f"Duty Cycle: {dc}%")
            time.sleep(0.1)
        for dc in range(100, -1, -5):
            pwm.ChangeDutyCycle(dc)
            print(f"Duty Cycle: {dc}%")
            time.sleep(0.1)

except KeyboardInterrupt:
    pwm.stop()
    GPIO.cleanup()

