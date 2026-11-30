#!/usr/bin/env python3
"""StudyREAL-NET real-coordinator mode: the live2 coordinator, built by run_live2_real.run(), driven by
the network front end instead of FleetEmulator.

HOW THE "EXACTLY AS run()" REQUIREMENT IS MET. Nothing is re-implemented. This module calls
`live2/run_live2_real.run(a)` itself, so the arm (make_arm), the header, the cfg, the procsplit
child/parent split (PS.SplitRun), the budget / outage / ss-format wiring, the run_meta annotation,
the request-log reconcile, the ss_text rejoin, the scorer call and cell.json are the committed code
paths, unmodified. The ONE substitution is the module-level function `run_live2_real._emulator`,
which run() calls as `_emulator(EM, tdir, br, a)` to build the object it then calls `.run(rdir)` on.
Here that returns `NetEmulator`, whose `.run(rdir)` drives a `NetFleetServer` with the PARENT-side
Protocol object `br` (procsplit's RemoteCoordinator) and then writes the files FleetEmulator.run()
writes (outcomes.jsonl, run_meta.json) in the same schema, built from what the real network
delivered. Nothing under orchestration/ is touched.

WHAT IS MEASURED AND WHAT IS REPLAYED. Arrival times, the uplink queue wait (device-side stamp),
the delivery time of each cloud answer (device-side receive stamp), deadline misses and the
fallback are real. The device's own answer is the profiled StudyORIN1 value.

CLOCK NOTE. `t_frame_arrive` is stamped by the server on the run clock. `uplink_queue_s` and
`t_delivered` are device-clock values (run-relative: each device zeroes its clock at the moment it
receives `run_start`), so `t_delivered` is early by the server-to-device one-way delay of that
`run_start` message (about half the device's RTT). The bound is recorded in run_meta.realnet.

CLOSING. The coordinator is closed through `br.close()` (RemoteCoordinator: sends `finish`, waits
for the child's result, which has already flushed the decision log). Never SIGKILL: the
JsonlWriter buffers up to 1 MiB of decision rows and flushes only on close/atexit/SIGTERM.
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
LIVE2 = REPO / "experiments" / "orchestration" / "live2"
sys.path.insert(0, str(HERE))
for _p in (str(LIVE2), str(LIVE2 / "fleet"), str(LIVE2 / "scorer"), str(LIVE2 / "hybrid"),
           str(REPO / "experiments/orchestration/live"),
           str(REPO / "experiments/orchestration/baselines"),
           str(REPO / "experiments/orchestration/sim"), str(REPO / "experiments/lib")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import net_fleet_server as NS  # noqa: E402

D356_ENV = {"FM_SS_FORMAT": "B", "FAIR_TABLE": "v2", "LIVE2_SS_TEXT_LOG": "1"}
D356_TAG = "_L3_epg_rq30"
D356_SUFFIX = "_d356"
D356_SEED = 4
D356_N = 16
D356_N_ALLOWED = (16, 32)      # user ruling 2026-11-30: the latency sweep runs at n32 too
MIN_DECISION_BUF = 1 << 16


class D356Refusal(SystemExit):
    pass


def check_d356(a, env: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """Refuse to start unless the cell is a D356 cell. Returns what was verified (for harness.json)."""
    env = dict(os.environ if env is None else env)
    bad: List[str] = []
    for k, v in D356_ENV.items():
        if env.get(k) != v:
            bad.append("%s must be %r, is %r" % (k, v, env.get(k)))
    if env.get("LIVE2_BELIEF_MEMO", "1") == "0":
        bad.append("LIVE2_BELIEF_MEMO=0 turns the per-action fix off")
    buf = env.get("LIVE2_DECISION_BUF")
    if buf is not None:
        try:
            ok = int(buf) >= MIN_DECISION_BUF
        except ValueError:
            ok = False
        if not ok:
            bad.append("LIVE2_DECISION_BUF=%r is tiny/zero/invalid (default %d; need unset or >= %d)"
                       % (buf, 1 << 20, MIN_DECISION_BUF))
    if env.get("FM_HELDOUT", ""):
        bad.append("FM_HELDOUT must be unset, is %r" % env.get("FM_HELDOUT"))
    if int(a.seed) != D356_SEED:
        bad.append("seed must be %d, is %s" % (D356_SEED, a.seed))
    if int(a.n_devices) not in D356_N_ALLOWED:
        bad.append("n_devices must be one of %s, is %s" % (D356_N_ALLOWED, a.n_devices))
    name = Path(a.out).name
    if D356_TAG not in name:
        bad.append("run dir name %r must contain %r" % (name, D356_TAG))
    if not name.endswith(D356_SUFFIX):
        bad.append("run dir name %r must end with %r" % (name, D356_SUFFIX))
    if bad:
        raise D356Refusal("REFUSED (D356 settings):\n  " + "\n  ".join(bad))
    return dict(env={k: env.get(k) for k in D356_ENV},
                LIVE2_BELIEF_MEMO=env.get("LIVE2_BELIEF_MEMO", "unset (default ON)"),
                LIVE2_DECISION_BUF=env.get("LIVE2_DECISION_BUF", "unset (default ON)"),
                FM_HELDOUT="unset", seed=int(a.seed), n_devices=int(a.n_devices),
                tag_contains=D356_TAG, suffix=D356_SUFFIX, run_dir_name=name)


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True).stdout.strip()


def write_harness_json(rdir: Path, enforced: Dict[str, Any], extra: Dict[str, Any]) -> Path:
    """Same keys as the committed harness.json, plus a `realnet` block."""
    env = os.environ
    doc = dict(
        cell=Path(rdir).name,
        written_at=time.strftime("%Y-%m-%d %H:%M:%S"),
        harness_pid_env=dict(
            LIVE2_DECISION_BUF=env.get("LIVE2_DECISION_BUF", "unset (default ON)"),
            LIVE2_BELIEF_MEMO=env.get("LIVE2_BELIEF_MEMO", "unset (default ON)"),
            FM_SS_FORMAT=env.get("FM_SS_FORMAT", ""),
            LIVE2_SS_TEXT_LOG=env.get("LIVE2_SS_TEXT_LOG", ""),
            FAIR_TABLE=env.get("FAIR_TABLE", ""),
            FM_HELDOUT=env.get("FM_HELDOUT", ""),
            FM_QUEUE=env.get("FM_QUEUE", "unset")),
        trees=dict(orchestration=_git("rev-parse", "HEAD:experiments/orchestration"),
                   live2=_git("rev-parse", "HEAD:experiments/orchestration/live2"),
                   baselines=_git("rev-parse", "HEAD:experiments/orchestration/baselines"),
                   fixcheck=_git("rev-parse", "HEAD:experiments/analysis/fixcheck")),
        head_commit=_git("rev-parse", "HEAD"),
        realnet=dict(enforced=enforced, **extra))
    p = Path(rdir) / "harness.json"
    p.write_text(json.dumps(doc, indent=2) + "\n")
    return p


class NetLateness(NS.Lateness):
    """The server's tick lateness, with the per-action detail run_live2_real expects on `.detail`."""

    def __init__(self, clock) -> None:
        super().__init__()
        self.detail: Optional[List[Any]] = None
        self._clock = clock

    def add(self, dt: float, what: str = "?") -> None:
        super().add(dt, what)
        if self.detail is not None:
            self.detail.append((round(self._clock(), 6), what, round(dt * 1e3, 6)))

    def emu_stats(self) -> Dict[str, Any]:
        """The keys FleetEmulator's Lateness.stats() writes (n, p50, p90, p99, max, mean)."""
        s = sorted(self.v)
        if not s:
            return dict(n=0)

        def q(p: float) -> float:
            return round(1000 * s[min(len(s) - 1, int(p * len(s)))], 4)
        return dict(n=len(s), p50_ms=q(0.5), p90_ms=q(0.9), p99_ms=q(0.99),
                    max_ms=round(1000 * s[-1], 4), mean_ms=round(1000 * sum(s) / len(s), 4))


class Collector:
    """Server hooks: collect what the outcomes need from the real wire."""

    def __init__(self, outcomes: Dict[str, Any], index: Dict[str, Any]) -> None:
        self.outcomes = outcomes
        self.ix = index
        self.presented: Dict[str, Dict[str, Any]] = {}
        self.answers: List[Dict[str, Any]] = []
        self.recv: Dict[str, Dict[str, float]] = {}
        self.done_msgs = 0
        self.unmatched: List[str] = []
        self.up_stamps = 0
        self.q_by_dev: Dict[str, List[float]] = {}

    def _present(self, key: Any, tag: str) -> None:
        rec = self.ix.get(key)
        if rec is None:
            if len(self.unmatched) < 20:
                self.unmatched.append("%s:%r" % (tag, key))
            return
        self.presented[json.dumps(key, sort_keys=True, default=str)] = rec

    def on_arrival(self, c, msg: Dict[str, Any], t: float, blob) -> None:
        k = msg.get("kind")
        d = str(c.device_id)
        if msg.get("_t_start") is not None and msg.get("_t_offer") is not None:
            self.q_by_dev.setdefault(d, []).append(
                max(0.0, float(msg["_t_start"]) - float(msg["_t_offer"])))
        if k == "monitor_frame":
            opp = str(msg["opportunity_id"])
            o = self.outcomes.get(opp)
            self._present(("opp", opp), k)
            if o is not None:
                o.t_frame_arrive = t
                if msg.get("_t_start") is not None:
                    o.uplink_queue_s = max(0.0, float(msg["_t_start"]) - float(msg["_t_offer"]))
                    self.up_stamps += 1
        elif k == "recall_question":
            opp = str(msg["opportunity_id"])
            o = self.outcomes.get(opp)
            self._present(("opp", opp), k)
            if o is not None and msg.get("_t_start") is not None:
                o.uplink_queue_s = max(0.0, float(msg["_t_start"]) - float(msg["_t_offer"]))
                self.up_stamps += 1
        elif k == "history_append":
            self._present(("batch", str(msg["batch_id"])), k)
        elif k in ("session_start", "session_end"):
            self._present((k, d, str(msg["session_id"])), k)
        elif k == "history_preload":
            self._present((k, d, str(msg["session_id"])), k)

    def on_reply(self, reply: Dict[str, Any], t: float) -> None:
        if reply.get("kind") == "cloud_answer":
            self.answers.append(dict(reply))

    def on_done(self, c, msg: Dict[str, Any]) -> None:
        self.done_msgs += 1
        self.recv[str(c.device_id)] = dict(msg.get("recv") or {})


class NetEmulator:
    """Stands in for FleetEmulator in run_live2_real.run(): `.lateness` and `.run(out_dir)`."""

    def __init__(self, EM, tdir: Path, br, a, srv: "NS.NetFleetServer") -> None:
        self.EM = EM
        self.dir = Path(tdir)
        self.coord = br
        self.mode = a.mode
        self.srv = srv
        self.records = [json.loads(ln) for ln in open(self.dir / "trace.jsonl") if ln.strip()]
        self.meta = json.loads((self.dir / "trace_meta.json").read_text())
        # A run shorter than the trace is REFUSED unless --allow-short-run is given (default OFF).
        # When accepted, the cell is the first run_s seconds of the trace: records after run_s are
        # dropped from the opportunity list and from the digest comparison, and run_meta says so.
        srv.check_run_s(float(self.meta["run_s"]), bool(getattr(a, "_allow_short", False)))
        self.short_s = None
        if srv.short_run:
            self.short_s = float(a.run_s)
            self.records = [r for r in self.records
                            if r["kind"] == "device_register" or float(r.get("t", 0.0)) <= self.short_s]
        self.lateness = NetLateness(srv.now)
        srv.lateness = self.lateness
        self.drain_s = float(a.drain_s)

    def _build_outcomes(self) -> Dict[str, Any]:
        Outcome = self.EM.Outcome
        out: Dict[str, Any] = {}
        for r in self.records:
            if r["kind"] == "monitor_opportunity":
                o = Outcome(opportunity_id=r["opportunity_id"], device_id=r["device_id"],
                            kind="monitor", t_opportunity=r["t"], deadline_s=r["deadline_s"],
                            play_id=r["play_id"], clip=r["clip"], t_local=r["t_local"])
                if self.mode != "A":
                    raise SystemExit("real_cell supports upload mode A only (mode B pull is not "
                                     "implemented in net_fleet_server)")
                o.pulled = None
                out[r["opportunity_id"]] = o
            elif r["kind"] == "recall_question":
                out[r["opportunity_id"]] = Outcome(
                    opportunity_id=r["opportunity_id"], device_id=r["device_id"], kind="recall",
                    t_opportunity=r["t"], deadline_s=r["deadline_s"],
                    session_id=r["session_id"], question_id=r["question_id"])
        return out

    def _index(self) -> Dict[Any, Dict[str, Any]]:
        ix: Dict[Any, Dict[str, Any]] = {}
        for r in self.records:
            k = r["kind"]
            if k in ("monitor_opportunity", "recall_question"):
                ix[("opp", r["opportunity_id"])] = r
            elif k == "history_batch":
                ix[("batch", str(r["batch_id"]))] = r
            elif k in ("session_start", "session_end", "history_preload"):
                ix[(k, str(r["device_id"]), str(r["session_id"]))] = r
        return ix

    def run(self, out_dir: Path) -> Dict[str, Any]:
        EM, TR = self.EM, self.EM.TR
        out_dir = Path(out_dir)
        outcomes = self._build_outcomes()
        col = Collector(outcomes, self._index())
        self.srv.coord = self.coord
        self.srv.hooks = col
        t_wall0 = time.monotonic()
        self._ru0 = resource.getrusage(resource.RUSAGE_SELF)
        cpu0 = time.process_time()
        summ = self.srv.run(out_dir)            # barrier already done; closes the coordinator
        wall = time.monotonic() - t_wall0
        cpu = time.process_time() - cpu0

        # cloud answers: the emulator's `answer_delivered` handler, last answer per opportunity wins
        shim = type("S", (), {"outcomes": outcomes})()
        n_ack_missing = 0
        for ans in col.answers:
            opp = EM.FleetEmulator._resolve_opportunity(shim, ans)
            o = outcomes[opp]
            o.t_cloud_done = float(ans["t_done"])
            o.cloud_payload = ans["payload"]
            rv = (col.recv.get(str(ans["device_id"])) or {}).get(str(ans["opportunity_id"]))
            if rv is None:
                n_ack_missing += 1
                o.t_delivered = None
                continue
            o.t_delivered = float(rv)
            o.within_L = (o.t_delivered - o.t_opportunity) <= o.deadline_s + 1e-9

        # fairness digest over what the devices actually put on the wire (the emulator's `presented`)
        sent = [r for r in self.records if r["kind"] == "device_register"] + list(col.presented.values())
        sent_digest = TR.fairness_digest(sent, self.mode)
        trace_digest_full = self.meta[f"fairness_digest_{self.mode}"]
        trace_digest = (TR.fairness_digest(self.records, self.mode) if self.short_s is not None
                        else trace_digest_full)
        lat = self.lateness.emu_stats()
        invalid = bool(lat.get("n") and lat["p99_ms"] > EM.MAX_P99_LATENESS_MS)
        pdev = summ.get("per_device") or {}
        ru1 = resource.getrusage(resource.RUSAGE_SELF)
        uplink = {}
        for dv, qs in sorted(col.q_by_dev.items()):
            q = sorted(qs)
            uplink[dv] = dict(n=len(q), busy_s=None, queue_p50=round(q[len(q) // 2], 6),
                              queue_p99=round(q[min(len(q) - 1, int(0.99 * len(q)))], 6),
                              queue_max=round(q[-1], 6))
        qp99 = sorted(v["queue_p99"] for v in uplink.values())
        meta = dict(
            trace_dir=str(self.dir), out_dir=str(out_dir), mode=self.mode,
            t0_unix=round(float(self.srv.t0_unix), 6),
            run_s=float(self.meta["run_s"]), tick_s=self.srv.tick_s, realtime=True,
            n_devices=self.meta["n_devices"], ratio=self.meta["ratio"], seed=self.meta["seed"],
            server_kind=getattr(self.coord, "kind", type(self.coord).__name__),
            is_measurement=None,
            wall_s=round(wall, 6), cpu_s=round(cpu, 6),
            cpu_fraction=(round(cpu / wall, 4) if wall > 0 else None),
            lateness=lat, lateness_limit_p99_ms=EM.MAX_P99_LATENESS_MS, run_valid=(not invalid),
            validity_note=("HARNESS VALIDITY, not a result threshold: p99 scheduling lateness above "
                           "50 ms means the server could not keep run-clock time on this host."),
            fairness_digest=sent_digest, trace_fairness_digest=trace_digest,
            trace_fairness_digest_full=trace_digest_full,
            digest_scope=("first %g s of the trace (SHORT RUN, accepted)" % self.short_s
                          if self.short_s is not None else "whole trace"),
            fairness_digest_definition=self.meta.get("fairness_digest_definition"),
            digests_equal=(sent_digest == trace_digest),
            n_history_preload=sum(1 for r in self.records if r["kind"] == "history_preload"),
            history_preload_uplink_bytes_charged=0,
            n_opportunities=len(outcomes),
            n_served=sum(1 for o in outcomes.values() if o.t_delivered is not None),
            n_within_L=sum(1 for o in outcomes.values() if o.within_L),
            wire_events_to_coordinator=summ.get("n_events"),
            wire_events_from_coordinator=summ.get("n_replies"),
            uplink_queue_p99_s_median=(qp99[len(qp99) // 2] if qp99 else None),
            uplink=uplink,
            uplink_note=("device-side stamps (queue wait before the send started); busy_s is not "
                         "observable at the server and is None"),
            maxrss_kb=ru1.ru_maxrss, voluntary_ctx=ru1.ru_nvcsw - self._ru0.ru_nvcsw,
            history_preload_note=("D101: a history_preload charges NO uplink time and occupies no "
                                  "uplink slot, so it never queues ahead of a frame; the frames were "
                                  "on cloud-side disk before the run clock started."),
            caveats=[EM.DS.AP_CAVEAT, EM.DS.DEVICE_ANSWER_CAVEAT, EM.DS.SEMBER_JPEG_CAVEAT,
                     EM.DS.CACHE_PATH_CAVEAT],
            realnet=dict(
                coordinator_mode="real (run_live2_real.run, procsplit child/parent)",
                device_answers="REPLAYED from StudyORIN1; network, timing and fallback real",
                n_arrivals=summ.get("n_arrivals"), n_unroutable_replies=summ.get("n_unroutable_replies"),
                n_server_errors=summ.get("n_errors"), server_errors=summ.get("errors"),
                short_run=summ.get("short_run"), device_done_msgs=col.done_msgs,
                device_uplink_stamps=col.up_stamps, answers_without_device_ack=n_ack_missing,
                unmatched_wire_events=col.unmatched,
                clock_note=("t_delivered and uplink_queue_s are device-clock (zeroed at run_start "
                            "receipt): t_delivered is early by about the server-to-device one-way "
                            "delay of run_start"),
                per_device_wire={d: dict(n_events=v.get("n_events"), n_replies=v.get("n_replies"),
                                         bytes_recv_by_server=(v.get("wire") or {}).get("bytes_recv"))
                                 for d, v in sorted(pdev.items())},
                roster=summ.get("roster")))
        ss_join = getattr(EM, "SS_TEXT_LOG", False)
        if ss_join:
            EM.ss_text_join(outcomes, out_dir)
        with open(out_dir / "outcomes.jsonl", "w") as fh:
            for opp in sorted(outcomes):
                fh.write(json.dumps(outcomes[opp].as_dict(), sort_keys=True,
                                    separators=(",", ":")) + "\n")
        (out_dir / "run_meta.json").write_text(json.dumps(meta, indent=2, sort_keys=True,
                                                          default=str) + "\n")
        if sent_digest != trace_digest:
            raise RuntimeError("FAIRNESS DIGEST != TRACE DIGEST for this mode: the devices did not "
                               "present the trace's event stream (D96 (2)).\n  sent  %s\n  trace %s\n"
                               "  unmatched wire events: %s" % (sent_digest, trace_digest, col.unmatched))
        return meta


def net_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(add_help=False)
    g = ap.add_argument_group("real_cell (network side)")
    g.add_argument("--expect-devices", type=int, default=16)
    g.add_argument("--port", type=int, default=NS.DEFAULT_PORT)
    g.add_argument("--net-tick-s", type=float, default=NS.DEFAULT_TICK_S)
    g.add_argument("--barrier-timeout-s", type=float, default=300.0)
    g.add_argument("--cell", default=None,
                   help="a realnet cell JSON; its resolved per-device shaping becomes the link the "
                        "coordinator is told (D75 default 13.6 Mbit/s, 44 ms when absent)")
    g.add_argument("--allow-short-run", action="store_true",
                   help="accept --run-s below the trace's run_s: the cell is the first run_s seconds "
                        "(default OFF; a short run is refused otherwise)")
    g.add_argument("--check-only", action="store_true",
                   help="validate the D356 settings and exit")
    return ap


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    nap = net_parser()
    na, rest = nap.parse_known_args(argv)
    import run_live2_real as RLR
    ap = RLR.build_parser()
    ap.prog = "net_fleet_server.py --coordinator real"
    a = ap.parse_args(rest)
    enforced = check_d356(a)
    a._allow_short = bool(na.allow_short_run)
    if na.check_only:
        print(json.dumps(enforced, indent=1))
        return 0
    if a.server_kind == "fake" and a.server:
        raise SystemExit("--server-kind fake with --server is not a live cell")
    a._heldout = RLR.SSF.heldout_guard(a.seed)
    import data_sources as _DS
    _DS.ROBOT_DEADLINE_S = float(a.robot_deadline_s)
    import emulator as EM

    link_by_device = None
    if na.cell:
        import cell_config as CC
        import mnwifi_profiles as MP
        cfg = CC.load(Path(na.cell))
        link_by_device = {}
        for d in cfg["devices"]:
            pr = MP.PROFILES[d["profile"]]
            if pr.get("uplink_mbps") is not None and pr.get("rtt_ms") is not None:
                link_by_device[d["device_id"]] = dict(uplink_mbps=float(pr["uplink_mbps"]),
                                                      rtt_ms=float(pr["rtt_ms"]))
    srv = NS.NetFleetServer(None, na.expect_devices, float(a.run_s), na.port, na.net_tick_s,
                            float(a.drain_s), na.barrier_timeout_s, link_by_device=link_by_device)
    rdir = Path(a.out)
    rdir.mkdir(parents=True, exist_ok=True)
    write_harness_json(rdir, enforced, dict(expect_devices=na.expect_devices, port=na.port,
                                            net_tick_s=na.net_tick_s, cell=na.cell, pid=os.getpid()))
    # THE BARRIER COMES BEFORE THE COORDINATOR CHILD: see NetFleetServer.barrier().
    print("barrier: waiting for %d devices on port %d" % (na.expect_devices, na.port), flush=True)
    srv.barrier()
    print("barrier: %d devices registered; starting the coordinator" % len(srv.by_device), flush=True)

    def _emulator(EM_, tdir, br, a_):
        return NetEmulator(EM_, tdir, br, a_, srv)
    RLR._emulator = _emulator

    # SIGINT/SIGTERM: stop the loop at the next iteration and let run() close the coordinator.
    def _stop(signum, _frm):
        srv.errors.append("signal %d: stopping" % signum)
        srv.stop_requested = True
    signal.signal(signal.SIGINT, _stop)
    signal.signal(signal.SIGTERM, _stop)

    out = RLR.run(a)
    print(json.dumps(out, indent=1, default=str))
    return 0 if not out.get("err") else 1


if __name__ == "__main__":
    raise SystemExit(main())
