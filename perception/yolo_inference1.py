import cv2
import torch
import socket
import time
from ultralytics import YOLO

device = 0 if torch.cuda.is_available() else 'cpu'
model = YOLO("/app/last.pt")
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

HOST = '127.0.0.1'
PORT = 9999

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((HOST, PORT))

print("🎯 Kamera açık, kutu tahmini başlatıldı...")

prev_time = time.time()

# Sabitleyici değişkenler
son_kutu_x = -1
sabitlik_sayaci = 0
sabitlik_limit = 3

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        results = model.predict(source=frame, device=device, imgsz=320, conf=0.72, verbose=False)
        kutu_x = -1
        confidence = 0.0

        for pred in results[0].boxes.data.tolist():
            cls_id = int(pred[5])
            if results[0].names[cls_id] != "box":
                continue

            x1, y1, x2, y2 = pred[0:4]
            kutu_genislik = x2 - x1
            kutu_yukseklik = y2 - y1
            confidence = float(pred[4]) * 100

            # 🧱 Boyut filtresi
            if kutu_genislik * kutu_yukseklik < 800:
                continue

            # Geçerli kutu bulundu
            kutu_x = int((x1 + x2) / 2)
            break

        # 🔄 Sabitleyici kontrolü
        if kutu_x != -1 and abs(kutu_x - son_kutu_x) < 40:
            sabitlik_sayaci += 1
        else:
            sabitlik_sayaci = 0

        son_kutu_x = kutu_x

        if sabitlik_sayaci >= sabitlik_limit:
            message = f"BOX {kutu_x} {confidence:.2f}"
        else:
            message = "BOX -1 0.0"  # geçersiz veri

        client_socket.sendall(message.encode())
        print(f"[TX] Gönderilen: {message}")

        current_time = time.time()
        fps = 1 / (current_time - prev_time)
        prev_time = current_time
        print(f"🎥 FPS: {fps:.2f}")

        annotated = results[0].plot()
        cv2.imshow("YOLO Kutu Takibi", annotated)
        if cv2.waitKey(1) & 0xFF == 27:
            break

except KeyboardInterrupt:
    print("⛔ Tahmin durduruldu.")

finally:
    cap.release()
    client_socket.close()
    cv2.destroyAllWindows()

