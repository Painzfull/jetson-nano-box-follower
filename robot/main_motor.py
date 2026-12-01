import socket, time, subprocess, os, Jetson.GPIO as GPIO

open = __builtins__.open
os.system("fuser -k 9999/tcp")

def pwm_pinleri_aktif_et():
    try:
        subprocess.run(["busybox","devmem","0x700031fc","32","0x45"], check=True)
        subprocess.run(["busybox","devmem","0x6000d504","32","0x02"], check=True)
        subprocess.run(["busybox","devmem","0x70003248","32","0x46"], check=True)
        subprocess.run(["busybox","devmem","0x6000d100","32","0x00"], check=True)
        print("✅ PWM pinleri aktif.")
    except subprocess.CalledProcessError as e:
        print("❌ PWM aktif hatası:", e)

pwm_pinleri_aktif_et()
print("🎥 Kamera için 5 s bekleniyor…")
time.sleep(5)

GPIO.cleanup(); GPIO.setwarnings(False); GPIO.setmode(GPIO.BOARD)
IN1, IN2, IN3, IN4 = 16, 18, 37, 38
ENA1, ENA2 = 33, 32
GPIO.setup([IN1, IN2, IN3, IN4, ENA1, ENA2], GPIO.OUT)

pwm_sol = GPIO.PWM(ENA1, 49)
pwm_sag = GPIO.PWM(ENA2, 50)
pwm_sol.start(0)
pwm_sag.start(0)
time.sleep(0.4)

def motor_hizla(sol_pwm, sag_pwm):
    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.HIGH)
    pwm_sol.ChangeDutyCycle(sol_pwm)
    pwm_sag.ChangeDutyCycle(sag_pwm)

def motor_dur():
    pwm_sol.ChangeDutyCycle(0)
    pwm_sag.ChangeDutyCycle(0)
    GPIO.output([IN1, IN2, IN3, IN4], GPIO.LOW)

def don_saga(hiz=8.0, sure=0.5):
    print("↪️ Yerinde sağa dönülüyor... (daha dengeli)")
    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.HIGH)
    GPIO.output(IN4, GPIO.LOW)
    pwm_sol.ChangeDutyCycle(hiz)
    pwm_sag.ChangeDutyCycle(hiz * 0.99)
    time.sleep(sure)
    motor_dur()

def don_sola(hiz=8.0, sure=0.5):
    print("↩️ Yerinde sola dönülüyor... (daha dengeli)")
    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.HIGH)
    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.HIGH)
    pwm_sol.ChangeDutyCycle(hiz)
    pwm_sag.ChangeDutyCycle(hiz * 0.99)
    time.sleep(sure)
    motor_dur()

hiz_normal = 7.1
HOST, PORT = "0.0.0.0", 9999
srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.bind((HOST, PORT)); srv.listen(1)
print(f"🔌 Dinleniyor → {HOST}:{PORT}")
cli, addr = srv.accept(); print("✅ Bağlandı:", addr)

frame_center = 320
veri_baslangic = None
hazir_mi = False
kalkis_yapildi = False
kutu_gecildi = False

try:
    while True:
        raw = cli.recv(1024).decode().strip()
        now = time.time()
        if not raw:
            continue
        print(f"[RX] {raw}")

        if veri_baslangic is None:
            veri_baslangic = now
            print("⏳ Kamera verisi geldi → 2 s bekleniyor…")
            continue

        if not hazir_mi:
            if now - veri_baslangic >= 2:
                hazir_mi = True
                print("✅ Sistem hazır.")
            else:
                continue

        if not kalkis_yapildi:
            print("🚗 Başlangıç hizalaması...")
            motor_hizla(hiz_normal, hiz_normal)
            time.sleep(1.5)
            kalkis_yapildi = True
            continue

        lines = raw.replace("BOX", "\nBOX").splitlines()
        kutu_var_mi = False
        for line in lines:
            if not line.startswith("BOX"):
                continue
            try:
                _, kutu_x, conf = line.strip().split()
                kutu_x = int(kutu_x)
                conf = float(conf)
            except:
                print("⚠️ Veri ayrıştırılamadı:", line)
                continue

            uzaklik_merkezi = abs(kutu_x - frame_center)
            if kutu_x != -1 and conf >= 65 and uzaklik_merkezi <= 160:
                kutu_var_mi = True
                break

        if not kutu_var_mi:
            kutu_gecildi = False
            motor_hizla(hiz_normal, hiz_normal)
            continue

        if kutu_var_mi and not kutu_gecildi:
            print("📍 Kutu tespit edildi → 1 saniye daha ileri gidiliyor...")
            motor_hizla(hiz_normal, hiz_normal)
            time.sleep(2.0)
            motor_dur()
            kutu_gecildi = True
            print("🛑 Kutu görüldü → sıralı manevra başlatılıyor...")
            motor_dur()
            time.sleep(1)

            don_saga()
            time.sleep(0.5)

            print("➡️ 1.5 saniye ileri")
            motor_hizla(hiz_normal, hiz_normal)
            time.sleep(2.2)
            motor_dur()
            time.sleep(0.5)

            don_sola()
            time.sleep(0.9)

            print("🚗 Düz sürüşe geçiliyor")
            motor_hizla(hiz_normal, hiz_normal)
            continue

except KeyboardInterrupt:
    print("\n🛑 Durduruldu.")

finally:
    motor_dur(); GPIO.cleanup()
    cli.close(); srv.close()
    print("✅ Temizlik tamam.")
