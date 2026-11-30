#!/usr/bin/env python3
"""Idle GPU holder: allocate N GiB on the one visible GPU and do nothing else.

Used between live-study runs so no other user's job can take GPU 2 while no vLLM is up. It runs no
model and keeps no cache, so it cannot touch a cell's cold-cache start (D84). Start it pinned to the
live study's core set with CUDA_VISIBLE_DEVICES set to the GPU 2 UUID; stop it by PID (SIGTERM) right
before the next run's vLLM starts.

Usage: CUDA_VISIBLE_DEVICES=<uuid> python3 gpu_holder.py 85
"""
import signal
import sys
import time

import torch

GIB = float(sys.argv[1]) if len(sys.argv) > 1 else 85.0
stop = False


def _stop(signum, _frm):
    global stop
    stop = True


signal.signal(signal.SIGTERM, _stop)
signal.signal(signal.SIGINT, _stop)
buf = torch.empty(int(GIB * 2 ** 30), dtype=torch.uint8, device="cuda")
buf.fill_(0)
torch.cuda.synchronize()
print("holding %.1f GiB on %s pid-ready" % (GIB, torch.cuda.get_device_name(0)), flush=True)
while not stop:
    time.sleep(2.0)
print("released", flush=True)
