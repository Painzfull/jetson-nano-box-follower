# A Jetson Nano Car That Sees a Box and Drives Around It

A small autonomous vehicle built for a university design course. A camera on
the front, a YOLOv8 detector trained on boxes I photographed and labelled
myself, and two DC motors driven from the Jetson's own GPIO. When the car
sees a box ahead of it, it stops, steers around it, and carries on.

![Training results](docs/results.png)

## The detector

YOLOv8n, trained on 3,034 images with 291 held back for validation, three
classes (`box`, `qr`, `box1`). Training ran to epoch 134 of a planned 150 at
640×640.

| Metric | Value |
|---|---|
| Precision | 0.903 |
| Recall | 0.878 |
| mAP@50 | 0.935 |
| mAP@50-95 | 0.825 |

On the car it runs at 320×320 with a 0.5 confidence floor — the smaller input
is what keeps it real time on a Nano.

<p align="center">
  <img src="docs/PR_curve.png" width="45%">
  <img src="docs/confusion_matrix.png" width="45%">
</p>

## Why it is split into two processes

The obvious way to write this is one script: read a frame, detect, set the
motor pins. That is not what runs here, and the reason is worth explaining.

Ultralytics on a JetPack 4 Nano is far easier to run from NVIDIA's prebuilt
container than to install against the system Python. But inside that
container, driving the GPIO cleanly is awkward. So the two halves live apart:

- **`perception/yolo_inference1.py`** runs inside the container (camera and
  `gpiochip0` passed through, `--runtime=nvidia`), reads frames, and writes
  one line per detection — `BOX <x_centre> <confidence>` — to a TCP socket.
- **`robot/main_motor.py`** runs on the host as root, owns the GPIO, listens
  on port 9999, and turns those lines into motor commands.

A local socket between them is a boring interface, which is the point: either
side can be restarted or debugged on its own.

## The driving

Two DC motors through an H-bridge: direction on four pins, speed as PWM duty
cycle on the enable pins. Duty cycles are low (around 7%) because the car is
geared for torque rather than speed and anything faster overshoots the turns.

Before any of it works the Nano's pins have to be muxed into PWM mode, which
is a `busybox devmem` write to four registers at startup. This is the kind of
detail that costs an evening the first time:

```python
subprocess.run(["busybox", "devmem", "0x700031fc", "32", "0x45"], check=True)
```

The manoeuvre itself is a sequence rather than a controller. Once a detection
clears both gates — confidence 65 or better, and within 160 px of the frame
centre, so the car ignores boxes off to the side — it drives on for two
seconds, stops, turns right, goes forward, turns left, and resumes.

An earlier version closed the loop properly: the box's offset from the centre
of the frame fed a PID controller whose output was added to one wheel and
subtracted from the other, so the car continuously steered toward the target.
It worked, but on this chassis the timed sequence was steadier, so that is
what shipped. The PID version is not in this repository.

## Streaming the view back

`robot/sender.sh` pipes the Jetson's screen to a laptop over the network with
GStreamer, using the board's hardware H.264 encoder (`nvv4l2h264enc`) rather
than the CPU. Set `RECEIVER_IP` before running it.

## Running it

```bash
export RECEIVER_IP=<your laptop>
./startProgram.sh
```

That starts the stream, the motor process, and the container. `bringup/` has
the small scripts used to check the camera, the GPIO pins, the PWM output and
the motors on their own, which is where to start if something does not move.

The trained weights are in `models/last.pt`. The dataset is not included;
`training/data.yaml` shows the layout it expects.

## Hardware

NVIDIA Jetson Nano · USB camera · two DC motors through an H-bridge ·
direction on pins 16, 18, 37, 38 and PWM on 32 and 33 (BOARD numbering).

## Licence

MIT
