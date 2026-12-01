#!/bin/bash

RECEIVER_IP="${RECEIVER_IP:?set RECEIVER_IP to the host that should receive the stream}"
PORT=5000

export DISPLAY=:0
export XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}"

gst-launch-1.0 -v \
ximagesrc use-damage=0 do-timestamp=true ! \
video/x-raw,framerate=60/1 ! \
queue ! videoconvert ! queue ! videoscale ! queue ! videorate ! \
video/x-raw,width=1024,height=600,framerate=60/1,format=I420 ! \
nvvidconv ! \
'video/x-raw(memory:NVMM),format=I420' ! \
nvv4l2h264enc maxperf-enable=1 bitrate=3000000 insert-sps-pps=true ! \
h264parse ! \
rtph264pay config-interval=1 pt=96 ! \
udpsink host=$RECEIVER_IP port=$PORT sync=false async=false

