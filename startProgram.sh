#!/bin/bash

cd "$(dirname "$(readlink -f "$0")")"

bash ./robot/sender.sh &

sudo python3 robot/main_motor.py &

python3 robot/launcher_socket2.py &

