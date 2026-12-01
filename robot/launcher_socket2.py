	
import os
import subprocess
from pathlib import Path

# Repository root; mounted into the container as /app
PROJECT_DIR = Path(__file__).resolve().parent.parent


# Jetson'da GUI erişimi için X11 erişim izni ver
os.environ["DISPLAY"] = ":0"
os.system("xhost +si:localuser:root")

# DISPLAY değişkeni akıllı kontrol
display_env = os.environ.get("DISPLAY")
if not display_env:
    display_env = ":0" if os.path.exists("/tmp/.X11-unix/X0") else ":1"

docker_command = [
    "sudo", "docker", "run", "--rm", "-it",
    "--network=host",
    "--ipc=host", "--runtime=nvidia",
    "--privileged",
    "--device=/dev/video0",
    "--device=/dev/gpiochip0",
    "-e", f"DISPLAY={display_env}",
    "-v", "/tmp/.X11-unix:/tmp/.X11-unix",
    "-v", f"{PROJECT_DIR}:/app",
    "ultralytics/ultralytics:latest-jetson-jetpack4",
    "python3", "/app/perception/yolo_inference1.py"
]

print("🚀 Docker konteyner başlatılıyor ve YOLO + GPIO + Kamera tahmini çalıştırılıyor...\n")

try:
    subprocess.run(docker_command, check=True)
except subprocess.CalledProcessError as e:
    print("❌ Docker komutu başarısız oldu:", e)
except KeyboardInterrupt:
    print("\n⏹️ Kullanıcı tarafından durduruldu.")

