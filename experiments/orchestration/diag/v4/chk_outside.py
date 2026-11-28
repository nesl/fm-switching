"""Applies the harness start/monitor rule (study_f3_latency.snapshot: ours_outside_job) to the live process table.
usage: chk_outside.py HARNESS_PID -> prints the flagged processes (user-owned, not in tree(HARNESS_PID), matching OURS_PAT or pcpu>20, not SAFE)."""
import os, subprocess, sys
OURS_PAT = ("python", "vllm", "ffmpeg", "torch")
SAFE_CMDS = ("claude", "node", "sshd", "bash", "tmux", "systemd", "sd-pam", "pipewire", "dbus", "ps ", "nvidia-smi",
             "sleep", "sh ", "code-server", "/bin/sh", "tail", "grep", "awk", "cat")
root = int(sys.argv[1]); me = os.environ.get("USER") or subprocess.run(["id", "-un"], capture_output=True, text=True).stdout.strip()
ps = subprocess.run(["ps", "-eo", "user=,pid=,ppid=,pcpu=,args="], capture_output=True, text=True).stdout.splitlines()
kids, rows = {}, []
for l in ps:
    p = l.split(None, 4)
    if len(p) < 5: continue
    rows.append((p[0], int(p[1]), int(p[2]), float(p[3]), p[4])); kids.setdefault(int(p[2]), []).append(int(p[1]))
seen, st = set(), [root]
while st:
    x = st.pop()
    if x not in seen: seen.add(x); st += kids.get(x, [])
flag = []
for user, pid, pp, pcpu, args in rows:
    if user == me and pid not in seen:
        low = args.lower()
        if (any(k in low for k in OURS_PAT) or pcpu > 20) and not any(low.startswith(s) or f"/{s}" in low.split()[0] for s in SAFE_CMDS):
            flag.append((pid, pcpu, args[:120]))
print("in_tree", sorted(seen)[:12], "n", len(seen)); print("py-spy in tree:", [r[1] for r in rows if "py-spy" in r[4] and r[1] in seen])
print("FLAGGED ours_outside_job:", flag)
