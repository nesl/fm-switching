#!/usr/bin/env python3
"""StudyLIVE2-pilot (round 1, block 0): runner glue around flash's UNCHANGED live2 code. PILOT, NOT A ROUND-1 RESULT.

Per run: restart the round-1 server (the LIVE2-pre Part 2 command: ENG1c KV-HOST flags with host 27 GiB, or 256 GiB for
the roomy check; ENG1 stat-logger plugin as there), generate the fleet trace (fleet/trace.py, seed 0, 50 : 50, mode A,
per-frame bytes from the Part-1 manifests), build the arm and the live2 coordinator exactly as run_live2_cell.py does
(FINAL calibration, cost model pol4, mu EWMA, H = 0.5 s, decision period 100 ms, GPU budget default, targets D71 / D82),
drive it from the real-time fleet emulator through bridge.EmulatorBridge (as live2/tests/test_live2_fix2.py's end-to-end
test wires it), stop the server, then score with scorer/score.py.

Adapters (implementation only, recorded in the report): (1) `frames_root` is a directory of symlinks named by frame_ref
(the coordinator resolves frames_root / frame_ref) pointing at the Part-1 stored JPEGs; (2) the bridge instance carries
kind = "vllm" so the emulator's run_meta records a real server, and run_meta is annotated with the header's memory
setting after the run, so the scorer reads the run as what it is; (3) device-only sends no request and is run without a
server.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
L2 = HERE / "live2"
for p in (L2, L2 / "fleet", L2 / "scorer", HERE / "live", HERE / "baselines", REPO / "experiments/lib", HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

OUT = REPO / os.environ.get("FM_PILOT_OUT", "results/orchestration/live2/pilot")     # D351: per-queue (queue B: pilot_b)
WORK = Path(os.environ["FM_PILOT_WORK"]) if os.environ.get("FM_PILOT_WORK") else Path.home() / "data/live2/pilot"
STORE = Path.home() / "data/live2/jpeg"
FRAMES = Path.home() / "data/live2/frames_by_ref"
MANIFEST = STORE / "combined_manifest.jsonl"
CAL = REPO / "results/orchestration/live2/calibration/live2_calibration_dense_jpeg.json"
GPU_KV, HOST_TIGHT, HOST_ROOMY = 62944, 27.0, 256.0
SEED, RATIO, MODE = 0, "50:50", "A"
LABEL = "PILOT, NOT A ROUND-1 RESULT"


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "pilot.log", "a") as f:
        f.write(line + "\n")


def prep():
    """Symlinks named by frame_ref and one plain manifest for the trace generator (read-only on the stores)."""
    FRAMES.mkdir(parents=True, exist_ok=True)
    n = 0
    with open(MANIFEST, "w") as man:
        for name in ("nexar_q90", "sember_d2_q88"):
            for ln in open(STORE / name / "manifest.jsonl"):
                r = json.loads(ln)
                man.write(json.dumps(dict(frame_ref=r["frame_ref"], bytes=r["bytes"], sha256=r["sha256"])) + "\n")
                link = FRAMES / r["frame_ref"]
                if not link.exists():
                    os.symlink(r["path"], link)
                n += 1
    log(f"prep: {n} frame symlinks under {FRAMES}; manifest {MANIFEST}")


def start_server(host_gib, scheduling_policy=None, extra_flags=None):
    sys.path.insert(0, str(REPO / "experiments/cost"))
    import study_live2_pre as LP
    import study_eng1_steptime as M
    X, E, F = M.X, M.E, M.F
    X.META_PATH = OUT / "pilot_servers_meta.json"
    X.CURRENT = REPO / "logs/live2_pilot_current.json"
    M.G.X.META_PATH = X.META_PATH
    E.MON = OUT / "pilot_monitor.jsonl"
    snap = E.snapshot("pre_start")
    if snap["ours_outside_job"] or snap["foreign_on_gpu"]:
        raise SystemExit(f"GPU 2 not exclusive: {snap['foreign_on_gpu']} {snap['ours_outside_job']}: STOP")
    F.require_idle()
    ref = next(x["flags"] for x in json.loads(LP.ENG1C_META.read_text())["servers"] if x["label"] == "DE_c38")
    flags = M.E.COMMON + ["--kv-offloading-backend", "native", "--kv-offloading-size", f"{host_gib:g}"] + \
        M.D.LOGFLAGS + ["--enable-logging-iteration-details"]
    diff = [(a, b) for a, b in zip(ref, flags) if a != b]
    if diff != [("38", f"{host_gib:g}")] or len(ref) != len(flags):
        raise SystemExit(f"flag diff vs DE_c38 {diff}: STOP")
    # vllm-priority (flash's "H100 wiring for vllm-priority", step 1): the ONLY addition to the round-1
    # command, appended after the DE_c38 equality check so every other flag is verified unchanged
    if scheduling_policy not in (None, "fcfs", "priority"):
        raise SystemExit(f"unknown scheduling policy {scheduling_policy!r}: STOP")
    if scheduling_policy == "priority":
        flags = flags + ["--scheduling-policy", "priority"]
    # D130 tuned-engine (cards/tuned_engine.md P1): only these flag lists are accepted, appended after the DE_c38
    # check. The 2048 entry is the ENGINE-FLAG DIAGNOSTIC pre-registered in research/prereg_c5_engine_flag.md
    # (committed before any cell of runs/C5DIAG_CELLS runs); it is a DIAGNOSTIC, never a headline, it is
    # server-wide so it changes every arm in the cells it is used for, and the committed configuration is the one
    # with NO extra flags. The allowlist stays an allowlist: an unlisted flag still STOPS.
    # D189 (user ruling, relayed 2026-11-23): the REAL-ENGINE 0.25x KV entry. The committed
    # _kv0.5 and _kv0.25 tags shrink only the HARNESS'S LOGICAL pool: the H100 confirmed from the
    # _kv0.5 server logs that vLLM's own GPU KV cache stayed at 62,944 tokens throughout, so that
    # sweep is a belief-and-enforcement condition and NOT a real memory condition. To shrink the
    # ENGINE, 62,944 tokens is 3,934 blocks of 16, so 984 blocks is 15,744 tokens. --max-model-len
    # must come with it, because vLLM 0.31 REFUSES TO START when the KV cache cannot hold one
    # max_model_len request (v1/core/kv_cache_utils.py around 916-927).
    #
    # CONSEQUENCE, ruled and NOT worked around: prompts over 15,744 become ENGINE REFUSALS. Those
    # are already handled correctly by the committed scorer rather than needing a policy change:
    # `scorer/score.py:refused_request_ids` nulls the delivery of a request that never returned an
    # answer, so the DEVICE answer stands and the question is a miss, and that function's own
    # motivating example is an OVER-CONTEXT request with a 38,821-token prefill. So
    # `hybrid_arm.CONTEXT_LIMIT_TOKENS = 32768` is deliberately LEFT ALONE: it is a module constant
    # every arm reads, changing it would alter the frozen base for all of them, and the refusal
    # path already produces the right score. The refusals must be REPORTED SEPARATELY per cell.
    # CORRECTED 2026-11-23 AFTER A HARDWARE START FAILURE: 984 -> 985. vLLM RESERVES ONE
    # BLOCK. The relation is MEASURED, not assumed: at 1x vLLM logs "num_gpu_blocks=3935" and
    # reports a 62,944-token pool, and (3935 - 1) * 16 = 62,944 exactly, so usable =
    # (override - 1) * 16. With 984 the usable pool was 983 * 16 = 15,728, BELOW the 15,744
    # max_model_len, and vLLM refused to start: "To serve at least one request with the model's
    # max seq len (15744), 3.84 GiB KV cache is needed, which is larger than the available KV
    # cache memory". The H100's infrastructure guard stopped the driver cleanly: no skip, no
    # orphan, no cell.json, about 90 s of idle GPU.
    #
    # SUPERSEDED BY MEASUREMENT 2026-11-23: the text below predicted 984 * 16 = 15,744 usable
    # from a reserved block. THE ENGINE ACTUALLY REPORTS 15,760 = 985 * 16, so no block is
    # reserved on the override path and the pool check now expects 15,760. The prediction is left
    # here, marked, because it is what the 984 failure was diagnosed from and a reader comparing
    # the two should see both.
    # 985 GIVES 984 * 16 = 15,744 USABLE, EXACTLY EQUAL to max_model_len. That is a knife edge and
    # it is deliberate: the engine's test is STRICT ("is larger than"), so equal passes, and 985
    # is the only value that honours the user's 15,744 ruling without loosening it. IF 985 ALSO
    # FAILS AT START, the next value is 986 (985 * 16 = 15,760, one block of headroom); it is
    # pre-derived here so the diagnosis does not have to be repeated, and it is NOT allowlisted,
    # because an allowlist that already accepts the next guess stops being a check.
    #
    # THE ALTERNATIVE WAS DECLINED: 984 with --max-model-len 15728 would start, but it moves the
    # CONTEXT LIMIT away from the user's 15,744 ruling, which is a methodological change and not
    # a launcher fix.
    _REAL_KV025 = ["--num-gpu-blocks-override", "985", "--max-model-len", "15744"]
    # REAL-ENGINE 0.5x, ADDED 2026-11-23 for the D212 evaluation matrix (tag _kv0.5r). DERIVED
    # FROM THE 0.25x EVIDENCE, NOT GUESSED, and the derivation is worth stating because two
    # plausible readings give different flags.
    #
    # TWO MEASURED FACTS from the 0.25x work above. (1) ON THE OVERRIDE PATH THE POOL IS
    # override * 16, not (override - 1) * 16: the engine reported 15,760 = 985 * 16, which
    # FALSIFIED the reserved-block prediction that the 1x log (num_gpu_blocks=3935, pool 62,944,
    # (3935 - 1) * 16) had suggested. (2) THE START CHECK NEEDS THE POOL STRICTLY GREATER THAN
    # max_model_len, not equal: 984 would have given exactly 15,744 = max_model_len and vLLM
    # REFUSED TO START, while 985 (15,760) started. The comment above calls the engine test
    # strict so that equal passes; that sentence belongs to the SUPERSEDED prediction and the
    # 984 failure is the evidence against it.
    #
    # SO THE RULE IS override = max_model_len / 16 + 1, which reproduces 985 at 0.25x.
    # At 0.5x the logical pool is 31,472 = 0.5 * 62,944 exactly (and 1967 * 16), which is what the
    # driver already passes as --gpu-kv-tokens, so it is the context limit by the same construction
    # that made 15,744 the 0.25x limit (the logical target taken up to a 16-token boundary; 31,472
    # is already on one). override = 31,472 / 16 + 1 = 1968, pool = 1968 * 16 = 31,488.
    #
    # THE EXPECTED POOL 31,488 IS A PREDICTION, NOT A MEASUREMENT. It is left to the pool check
    # below to confirm, exactly as at 0.25x, where that check is what caught the falsified
    # reserved-block inference instead of letting it reach a cell. If the engine reports anything
    # else the launcher STOPS and the number here must be corrected from the engine, never the
    # other way round. 1969 is NOT allowlisted: an allowlist that already accepts the next guess
    # stops being a check.
    _REAL_KV05 = ["--num-gpu-blocks-override", "1968", "--max-model-len", "31472"]
    if extra_flags:
        if list(extra_flags) not in (["--long-prefill-token-threshold", "1024"],
                                     ["--long-prefill-token-threshold", "2048"],
                                     _REAL_KV025,
                                     _REAL_KV05):
            raise SystemExit(f"unsupported extra server flags {extra_flags!r}: STOP")
        flags = flags + list(extra_flags)
    os.environ["PYTHONPATH"] = str(M.PLUGIN_DIR)
    os.environ["ENG1_STATLOG_PATH"] = str(WORK / f"statlog_{int(time.time())}.jsonl")
    t0 = time.time()
    srv = X.Server("32BI", flags)
    info = srv.start()
    os.environ.pop("PYTHONPATH", None)
    # The pool check stays a STOP, and its EXPECTATION is conditional only for the one allowlisted
    # real-0.25x entry: with --num-gpu-blocks-override 984 the engine reports 15,744 rather than
    # GPU_KV, so comparing against GPU_KV would STOP every such cell. Any other value still STOPS,
    # and the DEFAULT path is byte-for-byte the previous behaviour.
    # CORRECTED 2026-11-23, SECOND TIME, AND THIS ONE IS MEASURED. The engine STARTED with
    # override 985 and reported GPU KV = 15,760 tokens = 985 x 16, so ALL 985 BLOCKS ARE USABLE
    # on the override path and NO BLOCK IS RESERVED. The reserved-block reading was an INFERENCE
    # from the 1x relation (profiler 3,935 blocks against a reported 62,944 = 3,934 x 16) and it
    # does NOT transfer to the override path. 984 failed vLLM's admission check for a different
    # reason: it needed 3.84 GiB against 3.84 GiB available, an equality that rounding pushed
    # over, not a missing block.
    #
    # So the expectation is 15,760, not 15,744. --max-model-len stays 15,744 and the logical pool
    # stays 15,736 via the _kv0.25 tag, which leaves the engine holding one block (16 tokens) more
    # than a single max-length request: real headroom, and still 0.2504 x 62,944.
    #
    # THE CELL LINES DO NOT CHANGE, so KV025_CELLS (e6b19712) and KV025_RUNGS_CELLS (52ecf2ae)
    # keep their hashes and need only a re-gate.
    _ef = list(extra_flags or [])
    _expect_kv = 15760 if _ef == _REAL_KV025 else (31488 if _ef == _REAL_KV05 else GPU_KV)
    if info.get("kv_cache_tokens") != _expect_kv:
        srv.stop()
        raise SystemExit(f"GPU pool {info.get('kv_cache_tokens')} != expected {_expect_kv}: STOP")
    return srv, dict(command=info.get("server_cmd"), flag_diff=diff, restart_started=t0, up_at=time.time(),
                     startup_s=info.get("startup_s"), log=str(srv.logpath), host_gib=host_gib,
                     scheduling_policy=(scheduling_policy or "fcfs"),
                     extra_flags=list(extra_flags or []),
                     resolved=resolved_server_settings(info.get("server_cmd") or [], srv.logpath)), M


# flags the pinned round-1 list sets more than once (as itself or as its --no- negation); argparse keeps the LAST one
_TWICE_ALIASES = {"--no-enable-prefix-caching": "--enable-prefix-caching"}


def resolved_server_settings(cmd, logpath):
    """Record-only (user ruling 2026-11-20): what the engine actually RESOLVED for every flag the pinned list sets twice,
    plus the engine's own reported prefix-caching and mm-cache settings, read from the server log. Changes nothing that
    is sent to vLLM; the pinned flag list is not deduplicated."""
    import re
    cmd = [str(x) for x in cmd]
    seen = {}
    for i, a in enumerate(cmd):
        if a.startswith("--"):
            key = _TWICE_ALIASES.get(a, a)
            val = a if a in _TWICE_ALIASES or a == key and (i + 1 >= len(cmd) or cmd[i + 1].startswith("--")) else cmd[i + 1]
            seen.setdefault(key, []).append(dict(index=i, flag=a, value=val))
    twice = {k: dict(occurrences=v, argv_last_wins=v[-1]) for k, v in seen.items() if len(v) > 1}
    eng = {}
    try:
        txt = Path(logpath).read_text(errors="replace")
        m = re.search(r"Initializing a V1 LLM engine[^\n]*?enable_prefix_caching=(\w+)", txt)
        eng["enable_prefix_caching"] = m.group(1) if m else None
        m = re.search(r"non-default args: (\{[^\n]*\})", txt)
        if m:
            for k in ("enable_prefix_caching", "mm_processor_cache_gb", "limit_mm_per_prompt", "mm_processor_kwargs",
                      "kv_offloading_size", "kv_offloading_backend"):
                mm = re.search(r"'%s': ((?:\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})|[^,}]+)" % k, m.group(1))
                eng["non_default_" + k] = mm.group(1).strip() if mm else None
    except Exception as e:                                                      # noqa: BLE001
        eng["error"] = f"{type(e).__name__}: {e}"
    return dict(flags_set_twice=twice, engine_reported=eng,
                note="record-only; argparse keeps the last occurrence; the pinned flag list is unchanged (user ruling 2026-11-20)")


def run_cell(arm_name, n_dev, run_s, host_gib=HOST_TIGHT, tag="", drain_s=20.0):
    import arms as A
    import cachekeys as CK
    import calib as CALIB
    import cstate as CS
    import schema as SC
    import trace as TR
    import emulator as EM
    import run_live2_cell as RC
    from backend import Live2Backend
    from bridge import EmulatorBridge
    from coordinator import Live2Coordinator, Logs
    label = f"{arm_name}_n{n_dev}_{'roomy' if host_gib == HOST_ROOMY else 'tight'}{tag}"
    tdir, rdir = WORK / "traces" / f"n{n_dev}_{int(run_s)}s", OUT / "runs" / label
    if not (tdir / "trace.jsonl").exists():
        TR.write_trace(tdir, TR.generate_trace(SEED, n_dev, RATIO, run_s, MODE, frame_manifest=MANIFEST))
    rdir.mkdir(parents=True, exist_ok=True)
    sends = arm_name != "device-only"
    srv, sinfo, M = (start_server(host_gib) if sends else (None, None, None))
    kw = {}
    if arm_name == "policy-core":
        kw = dict(cost_model="pol4", h_s=0.5, mu_mode="ewma", mu_fixed=None, impl="fast", cap_k=None)
    arm = A.make_arm(arm_name, **kw)
    cal = CALIB.load_map(CAL)
    CALIB.require_runnable(cal, "vllm")
    knots = CALIB.write_knots(cal, rdir / "calibration_knots.json")
    htok = RC.host_tokens(host_gib)
    cfg = dict(gpu_kv_tokens=GPU_KV, host_tier_gib=host_gib, host_tier_tokens=htok, targets=CS.TARGETS)
    if arm_name == "policy-core":
        cfg["calibration_knots_path"] = knots
    arm.live2_configure(**cfg)
    logs = Logs(rdir).open()
    be = Live2Backend(f"http://127.0.0.1:{os.environ.get('F_PORT', 8031)}", workers=64, model="32BI", strip_hints=True) if sends else None
    co = Live2Coordinator(arm, be, [], gpu_kv_tokens=GPU_KV, host_tier_gib=host_gib, host_tier_tokens=htok,
                          upload_mode=MODE, window_s=run_s, drain_s=drain_s, decision_period_s=0.1,
                          gpu_budget_s=None, seed=SEED, logs=logs, run_tag=CK.run_tag(SEED, arm_name),
                          frames_root=FRAMES, dry_run=not sends, targets=CS.TARGETS)
    br = EmulatorBridge(co)
    br.kind = "vllm" if sends else "device-only-no-server"
    tr = json.loads((tdir / "trace_meta.json").read_text())
    header = dict(label=LABEL, git_commit=RC.git_commit(), arm=arm.name, arm_version=getattr(arm, "arm_version", None),
                  flags=(arm.flags.as_dict() if hasattr(arm, "flags") else {}), gpu_kv_tokens=GPU_KV,
                  host_tier_gib=host_gib, host_tier_tokens=htok, cost_model="pol4" if arm_name == "policy-core" else None,
                  calibration_file=str(CAL), calibration_label=cal["label"], fairness_digest=tr.get(f"fairness_digest_{MODE}"),
                  seed=SEED, targets=CS.TARGETS, upload_mode=MODE, mu_mode="ewma" if arm_name == "policy-core" else None,
                  H=0.5 if arm_name == "policy-core" else None, decision_period_s=0.1, ratio=RATIO, n_devices=n_dev,
                  run_s=run_s, memory_setting=RC.memory_setting(host_gib), server=sinfo, is_measurement=False)
    (rdir / "header.json").write_text(json.dumps(header, indent=1, default=str) + "\n")
    cpu0 = time.process_time()
    t0 = time.time()
    em = EM.FleetEmulator(tdir, br, MODE, realtime=True)
    err = None
    try:
        meta = em.run(rdir)
    except Exception as e:  # noqa: BLE001  (a digest mismatch raises after writing run_meta)
        err = f"{type(e).__name__}: {e}"
        meta = json.loads((rdir / "run_meta.json").read_text()) if (rdir / "run_meta.json").exists() else {}
    wall = time.time() - t0
    res = co._result(cpu0, wall)
    logs.close()
    sent = list(be.sent) if be is not None else []
    if be is not None:
        be.close()
    if srv is not None:
        srv.stop()
    rm = json.loads((rdir / "run_meta.json").read_text()) if (rdir / "run_meta.json").exists() else {}
    rm.update(memory_setting=RC.memory_setting(host_gib), pilot_label=LABEL)
    (rdir / "run_meta.json").write_text(json.dumps(rm, indent=2, sort_keys=True) + "\n")
    (rdir / "coordinator_result.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    (rdir / "sent_bodies_summary.json").write_text(json.dumps(dict(
        n=len(sent), all_have_salt=all((b.get("body") or b).get("cache_salt") for b in sent) if sent else None),
        default=str) + "\n")
    return dict(label=label, arm=arm_name, n=n_dev, run_s=run_s, host_gib=host_gib, rdir=str(rdir), tdir=str(tdir),
                err=err, run_meta=rm, coord=res, n_sent=len(sent), sent=sent, server=sinfo, wall_s=wall)


def score(cell):
    import score as SC
    try:
        s = SC.score_run(Path(cell["tdir"]), Path(cell["rdir"]), CAL, cell["arm"])
        return dict(ok=True, score=s)
    except Exception as e:  # noqa: BLE001
        return dict(ok=False, error=f"{type(e).__name__}: {e}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("prep", "step1", "cell"))
    ap.add_argument("--arm")
    ap.add_argument("--n", type=int)
    ap.add_argument("--run-s", type=float, default=600.0)
    ap.add_argument("--host-gib", type=float, default=HOST_TIGHT)
    a = ap.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    if a.what == "prep":
        prep()
    elif a.what == "cell":
        c = run_cell(a.arm, a.n, a.run_s, a.host_gib)
        s = score(c)
        out = dict(c, sent=None, score=s)
        with open(OUT / "pilot_runs.jsonl", "a") as f:
            f.write(json.dumps(out, default=str) + "\n")
        log(f"cell {c['label']}: err {c['err']} valid {c['run_meta'].get('run_valid')} lateness p99 "
            f"{(c['run_meta'].get('lateness') or {}).get('p99_ms')} digests_equal {c['run_meta'].get('digests_equal')} "
            f"requests {c['coord'].get('n_requests')} errors {c['coord'].get('n_errors')} scored {s.get('ok')} "
            f"{'' if s.get('ok') else s.get('error')}")


if __name__ == "__main__":
    main()
