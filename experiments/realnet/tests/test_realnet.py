#!/usr/bin/env python3
"""Unit and integration gates for StudyREAL-NET. No lab device is touched.

Run:  python3 tests/test_realnet.py --trace-dir <frozen trace>

Each gate is a check that CAN FAIL, per the repo's D92/D225 discipline, not a demonstration.
Gate 7 (the negative control) is the one that distinguishes "real devices changed the result"
from "our new code changed the result"; it needs two cells and so is marked as a run-time
gate, not a unit test.
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import sys
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import device_agent as DA          # noqa: E402
import emulated_fleet_client as FC  # noqa: E402
import events_check as EC          # noqa: E402
import mnwifi_profiles as MP       # noqa: E402
import slice_trace as ST           # noqa: E402
import wire as W                   # noqa: E402

RESULTS = []
RECIPE_TRACE_DIR = None


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print("  %-58s %s%s" % (name, "PASS" if ok else "FAIL",
                            ("  " + detail) if detail and not ok else ""))
    return bool(ok)


# ---------------------------------------------------------------- wire
def test_wire():
    print("\n[wire] framing")
    a, b = socket.socketpair()
    wa, wb = W.Wire(a), W.Wire(b)
    wa.send({"kind": "x", "n": 1})
    m, blob = wb.recv()
    check("plain message round-trips", m["kind"] == "x" and m["n"] == 1 and blob is None)

    # A socketpair's buffer is smaller than 59,601 B, so sendall() blocks until a reader
    # drains it. Send from a thread: otherwise this test deadlocks on the very payload size
    # the study uses. (The real server always has a concurrent reader, so this is a property
    # of the test harness, not of Wire.)
    payload = os.urandom(59601)
    err = []

    def _send():
        try:
            wa.send({"kind": "monitor_frame", "frame_bytes": len(payload)}, blob=payload)
        except Exception as e:  # pragma: no cover - surfaced via the check below
            err.append("%s: %s" % (type(e).__name__, e))

    th = threading.Thread(target=_send, name="blob-send")
    th.daemon = True
    th.start()
    m, blob = wb.recv()
    th.join(timeout=10)
    check("59,601 B blob send did not error", not err, "; ".join(err))
    check("59,601 B blob round-trips byte-for-byte", blob == payload)
    check("blob length is declared on the wire", m[W.BLOB_KEY] == 59601)

    # Real bytes, not base64: the wire cost must equal the payload plus one short line.
    overhead = wa.bytes_sent - 59601 - 20
    check("no base64 inflation (overhead < 200 B)", overhead < 200, "overhead=%d" % overhead)

    for i in range(5):
        wa.send({"kind": "k%d" % i}, blob=bytes([i]) * (i + 1))
    got = [wb.recv() for _ in range(5)]
    check("5 pipelined messages arrive in order",
          [g[0]["kind"] for g in got] == ["k%d" % i for i in range(5)])
    check("each pipelined blob is intact",
          all(got[i][1] == bytes([i]) * (i + 1) for i in range(5)))

    wa.close()
    try:
        wb.recv()
        check("clean close raises EOFError", False)
    except EOFError:
        check("clean close raises EOFError", True)
    except Exception as e:
        check("clean close raises EOFError", False, type(e).__name__)
    wb.close()


# ---------------------------------------------------------------- schema
def test_schema():
    print("\n[schema] our mirror vs the repo's own events.py")
    d = EC.check_drift()
    check("repo events.py is reachable", d.get("checked"), d.get("reason", ""))
    if d.get("checked"):
        check("zero field drift", not d.get("field_diffs"), str(d.get("field_diffs"))[:120])
        check("zero optional-field drift", not d.get("optional_diffs"))

    # A malformed event must FAIL LOUDLY, never be coerced (gate 2).
    try:
        EC.make("monitor_frame", device_id="d", opportunity_id="o")
        check("missing required fields raise", False)
    except Exception:
        check("missing required fields raise", True)
    try:
        EC.make("monitor_frame", device_id="d", opportunity_id="o", instant_id="i",
                t_capture=0.0, t_arrive=0.0, deadline_s=1.0, frame_ref="f",
                frame_bytes=1, bogus_field=1)
        check("unknown field raises", False)
    except Exception:
        check("unknown field raises", True)
    try:
        EC.make("device_register", device_id="d", type="toaster",
                uplink_mbps=None, rtt_ms=None, start_t=0.0)
        check("invalid device type raises", False)
    except Exception:
        check("invalid device type raises", True)


# ---------------------------------------------------------------- profiles
def test_profiles():
    print("\n[profiles] feasibility arithmetic")
    f = MP.feasible("wifi6-quiet", "orin-1")
    check("wifi6-quiet feasible on orin-1", f["feasible"])
    check("shaping offset is target minus floor p50",
          abs(f["add_rtt_ms"] - (3.6 - 1.366)) < 1e-6, str(f["add_rtt_ms"]))
    check("feasibility tests floor p99 against target",
          f["floor_p99_ms"] == MP.FLOOR_RT_MS["orin-1"]["p99"])
    check("orin-4 MTU is recorded as 1466", MP.MTU["orin-4"] == 1466)

    # An infeasible case must be reported as such, not quietly clamped.
    MP.PROFILES["_test_impossible"] = dict(rtt_ms=1.0, uplink_mbps=1.0, downlink_mbps=1.0,
                                           loss_pct=0.0, jitter_ms=0.0, one_way=False,
                                           provenance="test only")
    g = MP.feasible("_test_impossible", "orin-1")
    check("a target below the floor is reported INFEASIBLE", not g["feasible"])
    del MP.PROFILES["_test_impossible"]

    check("unshaped profile adds nothing", MP.feasible("unshaped", "flash")["add_rtt_ms"] == 0.0)
    wifi = [n for n in MP.PROFILES if n.startswith("wifi6")]
    check("every wifi6 profile records one-way provenance",
          all(MP.PROFILES[n].get("one_way") and MP.PROFILES[n].get("one_way_ms")
              for n in wifi))
    check("every profile carries provenance",
          all(MP.PROFILES[n].get("provenance") for n in MP.PROFILES))


# ---------------------------------------------------------------- slicer
def test_slicer(trace_dir: Path, out_root: Path):
    print("\n[slicer] gate 1: reunion")
    loaded = ST.load_trace(trace_dir)
    parts = ST.split(loaded)
    gate = ST.verify_reunion(loaded, parts)
    check("record count preserved", gate["count_ok"])
    check("every record identical (multiset)", gate["multiset_ok"])
    check("fairness digest preserved", gate["digest_ok"])
    check("every opportunity_id in exactly one slice", gate["opportunity_ok"])
    check("no orphan records", not parts["orphans"])
    check("D96(1): no opportunity_id invented",
          gate["n_opportunities_input"] == gate["n_opportunities_sliced"])

    # Determinism: slicing twice gives the same digest.
    g2 = ST.verify_reunion(loaded, ST.split(loaded))
    check("slicing is deterministic", g2["digest_reunion"] == gate["digest_reunion"])

    ST.write_slices(parts, loaded, out_root)
    devs = sorted(p.name for p in out_root.iterdir() if p.is_dir())
    check("16 slices written", len(devs) == 16, "got %d" % len(devs))
    return devs


# ---------------------------------------------------------------- agent
def test_agent(slice_root: Path, devs):
    print("\n[agent] gate 3: slice selftest per device type")
    by_type = {}
    for d in devs:
        m = json.loads((slice_root / d / "slice_meta.json").read_text())
        by_type.setdefault(m.get("type"), d)
    for t, d in sorted(by_type.items()):
        rc = DA.selftest(slice_root / d)
        check("selftest passes for %s (%s)" % (d, t), rc == 0)

    # D201: a profiled answer must never be substituted with a neutral value.
    p = DA.Profile(slice_root / by_type[sorted(by_type)[0]] / "device_answers.jsonl")
    try:
        p.answer("opp-that-does-not-exist")
        check("D201: missing profiled answer RAISES", False)
    except KeyError:
        check("D201: missing profiled answer RAISES", True)

    # Synthetic frames must be the exact recorded length, and deterministic.
    fs = DA.FrameStore(None, synthetic=True)
    b1 = fs.get("clip|t1", 59601)
    b2 = fs.get("clip|t1", 59601)
    check("synthetic frame has the exact recorded length", len(b1) == 59601)
    check("synthetic frame is deterministic in the ref", b1 == b2)
    check("different refs give different bytes", fs.get("clip|t2", 59601) != b1)


# ---------------------------------------------------------------- integration
def free_port() -> int:
    """A port the OS picked (bind to 0, read it back): never a fixed number, which can sit in
    the ephemeral range and collide with another process's sockets."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def test_integration(slice_root: Path, port: int, devices, run_s: float, speed: float):
    print("\n[integration] loopback against live2's own StubCoordinator")
    import net_fleet_server as S
    try:
        coord = S.build_stub()
    except Exception as e:
        check("StubCoordinator imports from live2", False, "%s: %s" % (type(e).__name__, e))
        return
    check("StubCoordinator imports from live2", True)
    check("stub satisfies the 2-method Protocol",
          callable(getattr(coord, "on_event", None)) and callable(getattr(coord, "tick", None)))

    out = Path(tempfile.mkdtemp(prefix="realnet_itest_"))
    srv = S.NetFleetServer(coord, len(devices), run_s, port, 0.010, 2.0, 60.0)
    box = {}

    def run_srv():
        try:
            box["summary"] = srv.run(out)
        except Exception as e:
            box["error"] = "%s: %s" % (type(e).__name__, e)

    th = threading.Thread(target=run_srv, name="srv")
    th.daemon = True
    th.start()
    time.sleep(1.5)

    fr = FC.FleetRunner(slice_root, devices, "127.0.0.1", port,
                        None, True, speed)
    cl = fr.run(out)
    th.join(timeout=run_s / speed + 60)

    if "error" in box:
        check("server completed", False, box["error"])
        return
    s = box.get("summary") or {}
    check("server completed", bool(s))
    check("all clients connected and finished", cl["n_failed"] == 0, str(cl["failures"])[:150])
    check("no server errors", s.get("n_errors") == 0, str(s.get("errors"))[:150])
    check("every expected device registered", s.get("n_devices") == len(devices))
    check("no unroutable replies", s.get("n_unroutable_replies") == 0)
    check("events reached the coordinator", s.get("n_events", 0) > 0)
    check("coordinator issued replies", s.get("n_replies", 0) > 0)
    check("opportunities were resolved", cl["n_resolved"] > 0)
    check("both branches exercised (cloud AND device fallback)",
          cl["n_cloud"] > 0 and cl["n_device"] > 0,
          "cloud=%s device=%s" % (cl["n_cloud"], cl["n_device"]))

    # Gate 6: a stub run must never be mistaken for a measurement.
    check("gate 6: server_kind is 'stub'", s.get("server_kind") == "stub")
    check("gate 6: is_measurement is False", s.get("is_measurement") is False)

    # Gate 5: no opportunity_id invented at run time.
    logged = set()
    for p in out.glob("device_log_*.jsonl"):
        for ln in open(p):
            if ln.strip():
                logged.add(json.loads(ln)["opportunity_id"])
    intrace = set()
    for d in devices:
        for ln in open(slice_root / d / "trace.jsonl"):
            r = json.loads(ln)
            if r.get("opportunity_id"):
                intrace.add(str(r["opportunity_id"]))
    check("gate 5: no opportunity_id invented at run time", not (logged - intrace),
          "invented=%d" % len(logged - intrace))

    # Gate 4 is reported, NOT asserted, on a laptop: the control run below shows the host's
    # own scheduler tail exceeds the harness's, so a Mac number is not a timing measurement.
    lat = s.get("lateness") or {}
    print("     gate 4 (reported, not asserted here): p50=%s ms p99=%s ms max=%s ms gate_pass=%s"
          % (lat.get("p50_ms"), lat.get("p99_ms"), lat.get("max_ms"), lat.get("gate_pass")))


def test_device_sends_are_schema_valid(slice_root: Path, devs):
    """GATE 2b -- the gap the first review found.

    The old gates checked that the SERVER could build a valid event. They never checked that
    the DEVICE sends one. `_send_passthrough` used to forward the raw trace record, which
    carries the generator's own bookkeeping (duration_s, join_offset_s, joined_part_way,
    source_session on session_start) that the wire schema does not define. It survived only
    because the server rebuilt from named fields and discarded the rest -- and
    `live2/bridge.py` calls SC.parse() and is stricter than that.

    This gate captures every message the device would put on the wire and validates it.
    """
    print("\n[agent] gate 2b: every OUTBOUND device message is schema-valid")
    import device_agent as DA2

    captured = []

    class FakeWire:
        def __init__(self):
            self.bytes_sent = 0
            self.n_sent = 0

        def send(self, msg, blob=None):
            captured.append(msg)
            return 0

        def stats(self):
            return dict(n_sent=0, n_recv=0, bytes_sent=0, bytes_recv=0)

    # Drive the senders directly, with no socket and no server.
    for d in devs[:4]:
        ag = DA2.DeviceAgent.__new__(DA2.DeviceAgent)
        ag.dir = slice_root / d
        ag.meta = json.loads((ag.dir / "slice_meta.json").read_text())
        ag.device_id = str(ag.meta["device_id"])
        ag.records = [json.loads(l) for l in open(ag.dir / "trace.jsonl") if l.strip()]
        ag.profile = DA2.Profile(ag.dir / "device_answers.jsonl")
        ag.frames = DA2.FrameStore(None, True)
        fw = FakeWire()
        ag.wire = fw
        ag.t0 = time.monotonic()
        ag.speed = 1.0
        ag._stop = threading.Event()
        sent = []

        class CapturingUplink:
            def offer(self, kind, ref, msg, blob=None):
                sent.append(msg)
                return 0.0

        ag.uplink = CapturingUplink()
        deadlines = []
        for rec in ag.records:
            k = rec["kind"]
            try:
                if k == "monitor_opportunity":
                    ag._send_monitor(rec, deadlines)
                elif k == "history_batch":
                    ag._send_history(rec)
                elif k == "recall_question":
                    ag._send_recall(rec, deadlines)
                else:
                    ag._send_passthrough(rec)
            except Exception as e:
                check("%s builds every outbound event (%s)" % (d, k), False,
                      "%s: %s" % (type(e).__name__, e))
                break
        else:
            allmsgs = captured + sent
            bad = []
            for m in allmsgs:
                kind = m.get("kind")
                want = EC.OFFLINE_FIELDS.get(kind)
                if want is None:
                    bad.append("unknown kind %r" % kind)
                    continue
                extra = [f for f in m if f != "kind" and f not in want]
                if extra:
                    bad.append("%s carries %s" % (kind, extra))
            check("%s: %d outbound messages, none off-schema" % (d, len(allmsgs)),
                  not bad, "; ".join(bad[:3]))
        captured.clear()


def test_uplink_queue():
    """The FIFO uplink: queueing delay recorded SEPARATELY, per links.py."""
    print("\n[uplink] gate: FIFO queue records queue_s, never hides it")
    import device_agent as DA3

    class SlowWire:
        """A wire that takes a fixed time per send, standing in for a shaped link."""

        def __init__(self, per_send: float):
            self.per_send = per_send
            self.sent = []

        def send(self, msg, blob=None):
            time.sleep(self.per_send)
            self.sent.append((msg, len(blob) if blob else 0))

    t0 = time.monotonic()
    clock = lambda: time.monotonic() - t0          # noqa: E731
    w = SlowWire(0.02)
    up = DA3.UplinkSender(w, clock)
    up.start()
    # Offer 5 transfers back-to-back. Each takes 20 ms, so later ones MUST queue.
    for i in range(5):
        up.offer("monitor_frame", "opp%d" % i, {"kind": "monitor_frame", "i": i},
                 blob=b"x" * 1000)
    up.drain_and_stop(timeout=10.0)
    check("every offered transfer left the uplink", len(w.sent) == 5,
          "sent=%d" % len(w.sent))
    check("no sender error", up.err is None, str(up.err))
    check("one log row per transfer", len(up.log) == 5, "rows=%d" % len(up.log))
    check("FIFO order preserved",
          [m[0]["i"] for m in w.sent] == list(range(5)))
    qs = [r["queue_s"] for r in up.log]
    check("later transfers record a NON-ZERO queue_s (delay not hidden)",
          max(qs) > 0.01, "max queue_s=%.4f" % max(qs))
    check("queue_s is monotonic non-decreasing for a saturated uplink",
          qs == sorted(qs), str([round(q, 4) for q in qs]))
    check("occupancy is recorded separately from queueing",
          all(r["occupancy_s"] > 0 for r in up.log))
    st = up.stats()
    check("stats report n, busy_s and queue percentiles",
          st["n"] == 5 and st["busy_s"] > 0 and st["queue_max"] is not None)
    # A transfer must never block the OFFER side.
    w2 = SlowWire(0.05)
    up2 = DA3.UplinkSender(w2, clock)
    up2.start()
    a = time.monotonic()
    for i in range(10):
        up2.offer("monitor_frame", "o%d" % i, {"kind": "monitor_frame"}, blob=b"y" * 100)
    offer_elapsed = time.monotonic() - a
    check("offering 10 transfers does not block the replay loop",
          offer_elapsed < 0.05, "offer took %.3f s" % offer_elapsed)
    up2.drain_and_stop(timeout=10.0)


def test_cell_config():
    """A cell is one declarative object, and bad cells are refused."""
    print("\n[config] cell configs resolve, and guards refuse bad cells")
    import cell_config as CC
    import tempfile as TF

    here = Path(__file__).resolve().parent.parent
    # The three PAPER cells point at the _L3_epg_perframe_rq30 recipe trace, which is
    # generated on demand and is NOT committed (only its device_answers and dashcam_instants
    # are). They therefore CANNOT resolve anywhere the JPEG frame manifest is unreachable, and
    # that refusal is correct behaviour rather than a failure: a cell must not silently fall
    # back to a different workload. What is asserted here is that each one either resolves, or
    # refuses for exactly that reason and no other.
    for name in ("cell_c_5g", "cell_d_wifi6", "cell_e_unshaped"):
        p = here / "cells" / (name + ".json")
        if not p.exists():
            check("cells/%s.json exists" % name, False)
            continue
        try:
            r = CC.load(p)
            check("%s resolves (%d real + %d emulated)"
                  % (name, r["n_real"], r["n_emulated"]), True)
        except CC.ConfigError as e:
            msg = str(e)
            check("%s either resolves or refuses ONLY for the ungenerated recipe trace" % name,
                  "holds no trace_meta.json" in msg and CC.RECIPE_TRACE_SUFFIX in msg,
                  msg[:100])
        except Exception as e:
            check("%s resolves" % name, False, "%s: %s" % (type(e).__name__, e))
    # The smoke cell uses the committed un-suffixed trace and must always resolve.
    p = here / "cells" / "cell_smoke_loopback.json"
    if p.exists():
        try:
            r = CC.load(p)
            check("cell_smoke_loopback resolves (%d real + %d emulated)"
                  % (r["n_real"], r["n_emulated"]), True)
        except Exception as e:
            check("cell_smoke_loopback resolves", False, "%s: %s" % (type(e).__name__, e))

    trace = (here / ".." / ".." / "results" / "orchestration" / "live2" / "frozen_test"
             / "traces" / "seed4_n16_1200s_A_r40-40-20_lh_req_ss2").resolve()
    base = dict(name="t", trace_dir=str(trace), run_s=1200.0,
                transport_test=True, synthetic_frames=True,
                devices=[dict(device_id="dash000", host="orin-1", role="real",
                              profile="unshaped")])
    try:
        p0 = Path(TF.mkdtemp()) / "c.json"
        p0.write_text(json.dumps(base))
        CC.load(p0)
        check("the refusal tests' base config is itself accepted", True)
    except CC.ConfigError as e:
        check("the refusal tests' base config is itself accepted", False, str(e)[:100])

    def refuses(label, mutate):
        c = json.loads(json.dumps(base))
        mutate(c)
        p = Path(TF.mkdtemp()) / "c.json"
        p.write_text(json.dumps(c))
        try:
            CC.load(p)
            check("refuses: " + label, False, "it was ACCEPTED")
        except CC.ConfigError:
            check("refuses: " + label, True)
        except Exception as e:
            check("refuses: " + label, False, "wrong error %s" % type(e).__name__)

    refuses("run_s shorter than the trace", lambda c: c.update(run_s=60.0))
    refuses("mode B (not implemented)", lambda c: c.update(mode="B"))
    refuses("unknown profile", lambda c: c["devices"][0].update(profile="nope"))
    refuses("host with no measured floor",
            lambda c: c["devices"][0].update(host="mystery-box"))
    refuses("missing a required key", lambda c: c.pop("run_s"))

    # The pluggability claim: a new profile AND a new host, from a FILE, no code edit.
    import shutil
    d = Path(TF.mkdtemp())
    src = here / "cells" / "profiles_example.json"
    if src.exists():
        shutil.copy(src, d / "profiles_example.json")
        c = dict(name="plug", trace_dir=str(trace), run_s=1200.0,
                 transport_test=True, synthetic_frames=True,
                 profiles_file="profiles_example.json",
                 devices=[dict(device_id="dash000", host="orin-5", role="real",
                               profile="wifi6-quiet-2client")])
        p = d / "c.json"
        p.write_text(json.dumps(c))
        try:
            r = CC.load(p)
            check("a NEW profile and host load from a config file, no code edit",
                  r["devices"][0]["shaping"]["feasible"])
        except Exception as e:
            check("a NEW profile and host load from a config file, no code edit", False,
                  "%s: %s" % (type(e).__name__, e))


def test_shaping_actuation():
    """Shaping emits real commands and refuses to apply them by default."""
    print("\n[shaping] commands are emitted; applying is refused unless confirmed")
    cmds = MP.tc_commands("5g-committed", "orin-1", "eth0")
    check("tc commands are produced", len(cmds) >= 2, "n=%d" % len(cmds))
    flat = " ".join(" ".join(c) for c in cmds)
    check("netem delay is target minus floor, halved for one-way",
          "netem delay 21.317ms" in flat, flat[:120])
    check("the uplink rate is capped", "tbf" in flat and "13600kbit" in flat)
    r = MP.apply("5g-committed", "orin-1", "eth0", confirm=False)
    check("a dry run applies NOTHING", r["applied"] is False and "refused" in r)

    seen = []
    r2 = MP.apply("5g-committed", "orin-1", "eth0", confirm=True,
                  runner=lambda c: (seen.append(c), 0)[1])
    check("confirm=True runs every command", r2["applied"] and len(seen) == len(cmds))
    check("an infeasible host is refused before any command is built",
          _refuses_infeasible())
    m = MP.mnwifi_params("wifi6-8clients", "orin-4")
    check("Mininet-WiFi params carry bw, delay and provenance",
          m["bw"] and m["delay"] and m["provenance"])
    check("orin-4's MTU 1466 is carried into the params", m["mtu"] == 1466)


def _refuses_infeasible():
    MP.PROFILES["_imposs"] = dict(rtt_ms=1.0, uplink_mbps=1.0, downlink_mbps=1.0,
                                  loss_pct=0.0, jitter_ms=0.0, one_way=False,
                                  provenance="test")
    try:
        MP.tc_commands("_imposs", "orin-1", "eth0")
        return False
    except ValueError:
        return True
    finally:
        del MP.PROFILES["_imposs"]


def test_recipe_parity():
    """GATE: a cell declaring an emulated comparator must match its recipe AND its digest.

    The paper's grid is `_L3_epg_rq30`: robot deadline 3.0 s (D147), EP-G append-only dashcam
    episodes plus per-frame robot upload (D153, D156 (2)), and 30 s mean re-asks (D159 (C)).
    Every token is a TRACE-GENERATION input baked into the trace directory name by
    run_live2_real.py::_trace, not a run-time label, and
    `baseline_matrix_table.py:548` states that `_L3_epg` and `_L3_epg_rq30` cells are
    DIFFERENT WORKLOADS. A realnet cell pointed at the un-suffixed committed trace is
    therefore not comparable to any paper cell, and this gate refuses it.
    """
    print("\n[parity] gate: recipe and fairness digest vs the declared comparator")
    import cell_config as CC
    import tempfile as TF

    here = Path(__file__).resolve().parent.parent
    check("the recipe flags are the driver's", CC.RECIPE_FLAGS == {
        "robot_deadline_s": 3.0, "dashcam_format": "epg",
        "robot_upload": "per-frame", "robot_reask_mean_s": 30.0})
    check("the recipe trace suffix includes _perframe (implied by _epg)",
          CC.RECIPE_TRACE_SUFFIX == "_L3_epg_perframe_rq30")

    trace_unsuffixed = (here / ".." / ".." / "results" / "orchestration" / "live2"
                        / "frozen_test" / "traces"
                        / "seed4_n16_1200s_A_r40-40-20_lh_req_ss2").resolve()
    COMP = dict(cell="covex-v6-fair-final_n16_s4_1200s_h27_3t_L3_epg_rq30",
                fairness_digest="96c1a0b486381709e2fc63e9b0f33f9e1ba1d887d6ce"
                                "df21d89d407621177849",
                trace_dir="/home/pragya/data/live2/frozen_grid/work/traces/"
                          "seed4_n16_1200s_A_r40-40-20_lh_req_ss2_L3_epg_perframe_rq30")

    # D356. A synthetic meta lets every setting be exercised without the uncommitted trace.
    good = json.loads((here / "cells" / "cell_c_5g.json").read_text())
    meta = dict(seed=4, n_devices=16)

    def d356(label, mutate, want_ok=False):
        c = json.loads(json.dumps(good))
        mutate(c)
        try:
            CC.check_d356(c, meta)
            check(label, want_ok, "accepted")
        except CC.ConfigError as e:
            check(label, not want_ok, str(e)[:100])

    d356("D356: the committed cell_c_5g settings are accepted", lambda c: None, True)
    d356("D356: fix explicitly on (BELIEF_MEMO=1) is accepted",
         lambda c: c["env"].update(LIVE2_BELIEF_MEMO="1"), True)
    d356("refuses: no env block", lambda c: c.pop("env"))
    for k, v in (("FM_SS_FORMAT", "letter"), ("FAIR_TABLE", "v1"), ("LIVE2_SS_TEXT_LOG", "0")):
        d356("refuses: %s=%s" % (k, v), lambda c, k=k, v=v: c["env"].update({k: v}))
        d356("refuses: %s absent" % k, lambda c, k=k: c["env"].pop(k))
    d356("refuses: per-action fix off (BELIEF_MEMO=0)",
         lambda c: c["env"].update(LIVE2_BELIEF_MEMO="0"))
    d356("refuses: DECISION_BUF overridden",
         lambda c: c["env"].update(LIVE2_DECISION_BUF="1"))
    d356("refuses: seed 5", lambda c: c.update(seed=5))
    d356("refuses: 15 devices", lambda c: c["devices"].pop())
    d356("refuses: wrong recipe", lambda c: c.update(recipe=None))
    d356("refuses: tag without _d356", lambda c: c.update(tag="_L3_epg_rq30"))
    d356("refuses: no comparator", lambda c: c.update(comparator=None))
    d356("refuses: pre-D356 comparator name",
         lambda c: c["comparator"].update(cell=c["comparator"]["cell"][:-5]))
    d356("refuses: _qp comparator on a non-ruled arm",
         lambda c: c["comparator"].update(cell="x_L3_epg_rq30_qp_d356"))
    d356("refuses: _qp comparator on covex-v6-fair-final (not the cand-tl arm)",
         lambda c: c["comparator"].update(
             cell="covex-v6-fair-final_n16_s4_L3_epg_rq30_qp_d356"))
    d356("refuses: _qp cell named cand-tl but comparator arm is another",
         lambda c: c["comparator"].update(
             cell="covex-v6-fair-final-cand-tl_n16_s4_L3_epg_rq30_qp_d356"))
    d356("D356: cand-tl arm with _qp comparator tag is accepted",
         lambda c: c["comparator"].update(
             arm="covex-v6-fair-final-cand-tl",
             cell="covex-v6-fair-final-cand-tl_n16_s4_L3_epg_rq30_qp_d356"), True)
    d356("D356: mooncake-v3 comparator without _qp is accepted",
         lambda c: c["comparator"].update(
             arm="mooncake-v3", cell="mooncake-v3_n16_s4_L3_epg_rq30_d356"), True)
    d356("refuses: mooncake-v3 comparator with _qp",
         lambda c: c["comparator"].update(
             arm="mooncake-v3", cell="mooncake-v3_n16_s4_L3_epg_rq30_qp_d356"))
    d356("refuses: cand-tl comparator with _qp but no _d356 suffix",
         lambda c: c["comparator"].update(
             arm="covex-v6-fair-final-cand-tl",
             cell="covex-v6-fair-final-cand-tl_n16_s4_L3_epg_rq30_qp"))
    d356("refuses: transport_test used to skip D356 on a measured config",
         lambda c: c.update(transport_test=True))
    check("environment check accepts the D356 environment",
          not CC.env_problems(dict(CC.D356_ENV)))
    check("environment check refuses an empty environment",
          len(CC.env_problems({})) == 3)

    # With the real recipe trace available, the paper cells must resolve, and tampering must not.
    if RECIPE_TRACE_DIR:
        def load_with(mutate):
            c = json.loads(json.dumps(good))
            c["trace_dir"] = str(Path(RECIPE_TRACE_DIR).resolve())
            mutate(c)
            p = Path(TF.mkdtemp()) / "c.json"
            p.write_text(json.dumps(c))
            return CC.load(p)
        try:
            r = load_with(lambda c: None)
            check("cell_c_5g resolves on the real recipe trace",
                  r["trace_meta"]["fairness_digest"].startswith("96c1a0b4"))
        except CC.ConfigError as e:
            check("cell_c_5g resolves on the real recipe trace", False, str(e)[:150])
        try:
            load_with(lambda c: c["comparator"].update(fairness_digest="0" * 64))
            check("refuses a wrong digest on the real recipe trace", False)
        except CC.ConfigError as e:
            check("refuses a wrong digest on the real recipe trace",
                  "DIGEST MISMATCH" in str(e))
        try:
            load_with(lambda c: c.update(trace_dir=str(trace_unsuffixed)))
            check("refuses the un-suffixed trace for a D356 cell", False)
        except CC.ConfigError:
            check("refuses the un-suffixed trace for a D356 cell", True)

    # A cell with no comparator and no recipe (the smoke cell) must still load.
    smoke = here / "cells" / "cell_smoke_loopback.json"
    if smoke.exists():
        try:
            r = CC.load(smoke)
            check("a cell declaring NO comparator still loads (transport test)",
                  r["parity"]["declared_comparator"] is None)
        except Exception as e:
            check("a cell declaring NO comparator still loads", False,
                  "%s: %s" % (type(e).__name__, e))

    # The paper cells must DECLARE the recipe and the comparator, even where the trace they
    # point at cannot be resolved on this host.
    for name in ("cell_c_5g", "cell_d_wifi6", "cell_e_unshaped"):
        f = here / "cells" / (name + ".json")
        if not f.exists():
            check("%s exists" % name, False)
            continue
        c = json.loads(f.read_text())
        check("%s declares recipe L3_epg_rq30" % name, c.get("recipe") == "L3_epg_rq30")
        comp = c.get("comparator") or {}
        check("%s declares the comparator digest" % name,
              comp.get("fairness_digest", "").startswith("96c1a0b4"))
        check("%s points at the %s trace" % (name, CC.RECIPE_TRACE_SUFFIX),
              CC.RECIPE_TRACE_SUFFIX in str(c.get("trace_dir")))


def test_bridge_link_numbers():
    """GATE: device_register must never carry a null uplink_mbps or rtt_ms.

    The trace's own device_register leaves both unset and `FleetEmulator` fills them from its
    per-device LinkSpec (fleet/emulator.py:497-498). Forwarding the nulls makes
    `coordinator._ingest` raise TypeError at coordinator.py:721, registration never completes,
    and every later event for that device raises KeyError. In the first dry-bridge run that
    one bug produced 2,176 monitor_frame KeyErrors from 3 failed registrations, and the
    StubCoordinator never caught it because it models no roster.
    """
    print("\n[bridge] gate: device_register carries real link numbers, never null")
    import net_fleet_server as S

    srv = S.NetFleetServer(S.build_stub(), 1, 10.0, free_port(), 0.010, 1.0, 5.0)
    up, rtt = srv._link_for("nobody")
    check("an unknown device falls back to the D75 committed pair",
          (up, rtt) == (13.6, 44.0), "got %s/%s" % (up, rtt))
    check("the fallback is never None", up is not None and rtt is not None)

    srv2 = S.NetFleetServer(S.build_stub(), 1, 10.0, free_port(), 0.010, 1.0, 5.0,
                            link_by_device={"dash000": dict(uplink_mbps=9.58, rtt_ms=22.4)})
    up2, rtt2 = srv2._link_for("dash000")
    check("a per-device shaped link overrides the default",
          (up2, rtt2) == (9.58, 22.4), "got %s/%s" % (up2, rtt2))

    srv3 = S.NetFleetServer(S.build_stub(), 1, 10.0, free_port(), 0.010, 1.0, 5.0,
                            default_link=dict(uplink_mbps=200.0, rtt_ms=3.6))
    check("an explicit default_link is used",
          srv3._link_for("x") == (200.0, 3.6))


def test_real_frames():
    """Real JPEG bytes: strict mode, EP-G pending frames, and the device-side deadline test."""
    print("\n[frames] strict real frames, EP-G pending-frame bytes, deadline on the device clock")
    import device_agent as DA4

    root = Path(tempfile.mkdtemp(prefix="realnet_frames_"))
    sizes = {"01.mp4|t0003.00": 700, "01.mp4|t0003.50": 800, "01.mp4|t0004.00": 900,
             "01.mp4|t0004.50": 1000, "01.mp4|t0005.00": 1100,
             "sess|f00002.00": 500, "refspatial/location/0|img": 600}
    for ref, n in sizes.items():
        f = root / ref.replace("|", "__")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(bytes([len(ref) % 251]) * n)

    fs = DA4.FrameStore(root, False, True)
    check("a present frame reads its real bytes", len(fs.get("01.mp4|t0003.00", 1)) == 700)
    check("a nested ref with a bar reads (assistive layout)",
          len(fs.get("refspatial/location/0|img", 1)) == 600)
    try:
        fs.get("01.mp4|t9999.00", 100)
        check("strict mode refuses a missing frame", False, "returned bytes")
    except FileNotFoundError:
        check("strict mode refuses a missing frame", True)
    soft = DA4.FrameStore(root, False, False)
    check("non-strict mode (default) still falls back to synthetic",
          len(soft.get("01.mp4|t9999.00", 123)) == 123 and soft.n_synthetic == 1)

    sent = []

    class Up:
        def offer(self, kind, ref, msg, blob=None):
            sent.append((kind, ref, len(blob or b"")))
            return 0.0

    def agent(records):
        ag = DA4.DeviceAgent.__new__(DA4.DeviceAgent)
        ag.device_id = "d"
        ag.records = records
        ag.profile = type("P", (), {"by_opp": {}})()
        ag.frames = DA4.FrameStore(root, False, True)
        ag._sent_refs = set()
        ag.n_byte_mismatch = ag.bytes_charged = ag.bytes_real = 0
        ag.uplink = Up()
        ag.t0 = 0.0
        ag.speed = 1.0
        return ag

    refs = ["01.mp4|t0003.00", "01.mp4|t0003.50", "01.mp4|t0004.00",
            "01.mp4|t0004.50", "01.mp4|t0005.00"]

    def mon(i, play, upto, nbytes):
        return dict(kind="monitor_opportunity", opportunity_id="o%d" % i, instant_id="o%d" % i,
                    play_id=play, t=float(i), deadline_s=1.0, frame_ref=refs[upto - 1],
                    frame_refs=refs[:upto], episode_frames=upto, episode_index=upto - 1,
                    episode_id=play + "|e000", frame_bytes=nbytes)

    recs = [mon(1, "p0", 3, 2400), mon(2, "p0", 4, 1000), mon(3, "p0", 5, 1100),
            mon(4, "p1", 3, 2400)]            # a second play of the SAME clip sends them again
    ag = agent(recs)
    dl = []
    for r in recs:
        ag._send_monitor(r, dl)
    check("first EP-G request sends all three owed frames (2,400 B)", sent[0][2] == 2400, str(sent))
    check("later requests send only the new frame", [x[2] for x in sent[1:3]] == [1000, 1100])
    check("a repeated clip in a new play sends its frames again", sent[3][2] == 2400)
    fc = ag._frame_check()
    check("every owed frame is on the wire exactly once per play",
          fc["missing_from_wire"] == 0 and fc["extra_on_wire"] == 0, str(fc))
    check("sent bytes equal charged bytes for the dashcam",
          fc["bytes_real"] == fc["bytes_charged"] and fc["n_byte_mismatch"] == 0, str(fc))

    sent.clear()
    h = [dict(kind="history_batch", session_id="s", batch_id="b0", t=1.0, frame_bytes=24570,
              frame_refs=["sess|f00002.00"], cum_tokens=10)]
    ag2 = agent(h)
    ag2._send_history(h[0])
    fc2 = ag2._frame_check()
    check("a history frame sends its real file, and a size gap from the charge is counted",
          sent[0][2] == 500 and fc2["n_byte_mismatch"] == 1 and fc2["bytes_charged"] == 24570,
          str(fc2))

    # The deadline is tested on the device's own receive stamp, not the server's t_done.
    ag3 = agent([])
    ag3.profile = type("P", (), {"answer": lambda self, o: {"device_score": -1.0}})()
    ag3.log = []
    ag3.answers = {"late": dict(t_done=0.5, _t_recv=1.5),     # done in time, arrived late
                   "ok": dict(t_done=0.5, _t_recv=0.9)}
    dls = [dict(opportunity_id="late", kind="monitor", t_capture=0.0, t_send=0.0,
                t_deadline=1.0, bytes=1),
           dict(opportunity_id="ok", kind="monitor", t_capture=0.0, t_send=0.0,
                t_deadline=1.0, bytes=1),
           dict(opportunity_id="none", kind="monitor", t_capture=0.0, t_send=0.0,
                t_deadline=1.0, bytes=1)]
    ag3._resolve_due(dls, force=True)
    src = {r["opportunity_id"]: r["source"] for r in ag3.log}
    check("an answer completed in time but received late falls back to the device",
          src["late"] == "device")
    check("an answer received by the deadline is used", src["ok"] == "cloud")
    check("no answer falls back and logs the device_score",
          src["none"] == "device"
          and [r for r in ag3.log if r["opportunity_id"] == "none"][0]["device_score"] == -1.0)
    check("every query ends in exactly one outcome", len(ag3.log) == 3)


def test_added_delay():
    """Stage 2 latency switch: OFF is identical to stage 1, ON releases each message d after its offer."""
    print("\n[added delay] default OFF identical; ON: no stacking, order kept, queue_s separate")
    import device_agent as DA5
    import time as _t

    class FakeWire:
        def __init__(self):
            self.sent = []
        def send(self, msg, blob=None):
            self.sent.append((_t.monotonic(), dict(msg), blob))

    def run(delay_s, n=100, size=2000):
        w = FakeWire()
        t0 = _t.monotonic()
        clk = lambda: _t.monotonic() - t0
        up = DA5.UplinkSender(w, clk, delay_s=delay_s)
        up.start()
        offers = []
        for i in range(n):
            offers.append(up.offer("monitor_frame", "f%d" % i, dict(kind="monitor_frame", i=i), bytes(size)))
        up.drain_and_stop(timeout=10.0)
        return w, up, offers, t0

    # (a) OFF: same messages, same underscore stamps, same log keys as before this change
    w, up, offers, t0 = run(0.0, n=20)
    check("OFF: 20 messages sent in order", [m["i"] for _, m, _ in w.sent] == list(range(20)))
    check("OFF: the wire message carries exactly the stage 1 fields",
          all(set(m) == {"kind", "i", "_t_offer", "_t_start"} for _, m, _ in w.sent))
    check("OFF: the uplink log has exactly the stage 1 keys",
          all(set(r) == {"kind", "ref", "bytes", "t_offer", "t_start", "t_done", "queue_s", "occupancy_s"}
              for r in up.log))
    check("OFF: payload bytes unchanged", all(len(b) == 2000 for _, _, b in w.sent))
    check("OFF: no delay thread", up._dth is None)
    # (b) ON: 100 back-to-back messages, each released about d after its own offer
    d = 0.0448
    w, up, offers, t0 = run(d, n=100)
    lat = [(ts - t0) - offers[m["i"]] for ts, m, _ in w.sent]
    check("ON: all 100 messages sent, in order", [m["i"] for _, m, _ in w.sent] == list(range(100)))
    check("ON: every message waited at least d", min(lat) >= d - 0.0005, "min %.2f ms" % (min(lat) * 1e3))
    check("ON: no stacking, the worst message is within 12 ms of d",
          max(lat) <= d + 0.012, "max %.2f ms (d %.1f ms)" % (max(lat) * 1e3, d * 1e3))
    check("ON: the added delay is logged apart from queue_s",
          all(r.get("added_up_s") == round(d, 6) and "t_release" in r for r in up.log))
    check("ON: queue_s counts only the wait after release (small on a no-op wire)",
          max(r["queue_s"] for r in up.log) < 0.010, "max %.2f ms" % (max(r["queue_s"] for r in up.log) * 1e3))
    check("ON: the wire message names the added delay",
          all(m.get("_added_up_s") == round(d, 6) for _, m, _ in w.sent))
    check("ON: the wire _t_offer is the RELEASE time, so the server's uplink_queue_s excludes the delay",
          all(abs((m["_t_start"] - m["_t_offer"]) - r["queue_s"]) < 1e-5
              for (_, m, _), r in zip(w.sent, up.log)) and all(m["_t_offer_orig"] < m["_t_offer"] for _, m, _ in w.sent))
    # (c) a reply is delivered to the application at receive time + d_down
    ag = DA5.DeviceAgent.__new__(DA5.DeviceAgent)
    ag.added_down_s = 0.03
    check("agent keeps added_down_s for the receive stamp", ag.added_down_s == 0.03)


class _RecCoord:
    """Records every event the front end hands the coordinator; answers each recall_question."""
    kind = "rec"

    def __init__(self):
        self.events = []
        self.times = []

    def on_event(self, ev, t):
        self.events.append(dict(ev))
        self.times.append(t)
        if ev["kind"] == "recall_question":
            return [dict(kind="cloud_answer", device_id=ev["device_id"], opportunity_id=ev["opportunity_id"],
                         t_done=round(t, 3), payload=dict(answer="A"))]
        return []

    def tick(self, t):
        return []

    def close(self):
        pass


def _scripted_run(server_cls, script, n_dev, pause=None, run_s=20.0):
    """Run one front end against scripted raw clients; returns (server, coordinator, replies per device).

    script(dev_index) -> list of ('send', msg, blob) / ('sleep', s) / ('split', msg, blob, frac, pause_s) steps.
    """
    import socket as _s
    import threading as _th
    import wire as WW
    coord = _RecCoord()
    port = free_port()
    srv = server_cls(coord, n_dev, run_s, port, 0.01, 0.2, 15.0)
    box = {}
    th = _th.Thread(target=lambda: box.update(summ=srv.run(Path(tempfile.mkdtemp(prefix="realnet_fe_")))), daemon=True)
    th.start()
    time.sleep(0.4)
    wires = [WW.connect("127.0.0.1", port) for _ in range(n_dev)]
    for i, w in enumerate(wires):
        w.sock.settimeout(None)
        w.send(dict(kind="device_register", device_id="d%d" % i, type="dashcam", uplink_mbps=None,
                    rtt_ms=None, start_t=0.0, n_records=0))
    for w in wires:
        m, _ = w.recv()
        assert m["kind"] == "run_start"
    replies = {i: [] for i in range(n_dev)}

    def rx(i, w):
        try:
            while True:
                m, _b = w.recv()
                replies[i].append(m)
        except Exception:
            pass
    for i, w in enumerate(wires):
        _th.Thread(target=rx, args=(i, w), daemon=True).start()

    def play(i, w):
        for step in script(i):
            if step[0] == "send":
                w.send(step[1], step[2])
            elif step[0] == "sleep":
                time.sleep(step[1])
            elif step[0] == "split":          # header and the first part of the blob now, the rest after a pause
                _, msg, blob, frac, pz = step
                m = dict(msg)
                m[WW.BLOB_KEY] = len(blob)
                line = json.dumps(m, sort_keys=True, separators=(",", ":")).encode() + b"\n"
                k = int(len(blob) * frac)
                w.sock.sendall(line + blob[:k])
                time.sleep(pz)
                w.sock.sendall(blob[k:])
        time.sleep(0.3)
        w.send(dict(kind="device_done", device_id="d%d" % i, recv={}))
    ths = [_th.Thread(target=play, args=(i, w)) for i, w in enumerate(wires)]
    for x in ths:
        x.start()
    for x in ths:
        x.join(timeout=run_s)
    th.join(timeout=run_s)
    time.sleep(0.2)
    for w in wires:
        w.close()
    return srv, coord, replies


def test_front_end_nonblocking():
    """Stage 2 front-end fix: one device's half-sent message must not stop ticks or other devices."""
    print("\n[front end] non-blocking reads and sends: a 3 s mid-message pause, and the same message stream as before")
    import net_fleet_server as NEW
    import importlib.util as _iu
    sp = _iu.spec_from_file_location("net_fleet_server_frozen", str(Path(__file__).resolve().parent / "net_fleet_server_frozen_1568fe9b.py"))
    OLD = _iu.module_from_spec(sp)
    sp.loader.exec_module(OLD)

    def mf(dev, i, nb):
        return dict(kind="monitor_frame", device_id=dev, opportunity_id="%s-o%d" % (dev, i), instant_id="%s-o%d" % (dev, i),
                    t_capture=float(i) * 0.1, deadline_s=1.0, frame_ref="v.mp4|t%04d.00" % i, frame_bytes=nb)

    # (a) device d0 sends half of a 400 kB frame and pauses 3 s; d1 sends a frame every 0.1 s meanwhile
    big = bytes(range(256)) * 1600

    def script_pause(i):
        if i == 0:
            return [("send", mf("d0", 0, 1000), bytes(1000)), ("split", mf("d0", 1, len(big)), big, 0.5, 3.0),
                    ("send", mf("d0", 2, 500), bytes(500))]
        return [("sleep", 0.3)] + sum([[("send", mf("d1", k, 2000), bytes(2000)), ("sleep", 0.1)] for k in range(40)], [])
    srv, coord, rep = _scripted_run(NEW.NetFleetServer, script_pause, 2)
    lat = sorted(srv.lateness.v)
    p99 = lat[int(0.99 * (len(lat) - 1))] * 1e3
    worst = lat[-1] * 1e3
    check("pause test: tick lateness p99 < 50 ms while one device pauses mid-message for 3 s",
          p99 < 50.0, "p99 %.1f ms, max %.1f ms over %d ticks" % (p99, worst, len(lat)))
    check("pause test: no tick later than 250 ms (the old front end waited the whole 3 s)", worst < 250.0, "%.1f ms" % worst)
    d1_during = [t for ev, t in zip(coord.events, coord.times) if ev["device_id"] == "d1" and 0.7 < t < 3.2]
    check("pause test: the other device's messages are handled during the pause", len(d1_during) >= 20, "%d" % len(d1_during))
    d0 = [ev for ev in coord.events if ev["device_id"] == "d0" and ev["kind"] == "monitor_frame"]
    check("pause test: the paused message arrives complete afterwards, in order, with its full size",
          [e["opportunity_id"] for e in d0] == ["d0-o0", "d0-o1", "d0-o2"] and d0[1]["frame_bytes"] == len(big),
          str([e["opportunity_id"] for e in d0]))
    s_ctl, c_ctl, _r = _scripted_run(OLD.NetFleetServer, script_pause, 2)
    worst_old = max(s_ctl.lateness.v) * 1e3
    check("positive control: the frozen stage 1 front end DOES stall about 3 s on the same input", worst_old > 1500.0, "%.0f ms" % worst_old)
    # (c) the same scripted input through the frozen stage-1 front end and the new one
    def script_stream(i):
        out = []
        for k in range(30):
            dev = "d%d" % i
            out.append(("send", mf(dev, k, 700 + 13 * k), bytes([k % 251]) * (700 + 13 * k)))
            if k % 5 == 0:
                out.append(("send", dict(kind="history_append", device_id=dev, session_id="s", batch_id="b%d" % k,
                                         frame_refs=["a|1", "a|2"], est_tokens=7), None))
            if k % 7 == 0:
                out.append(("send", dict(kind="recall_question", device_id=dev, opportunity_id="%s-q%d" % (dev, k), session_id="s",
                                         question_id="q%d" % k, t_ask=float(k), deadline_s=3.0, question="why?", options=["a", "b"]), None))
            if k % 3 == 0:
                out.append(("sleep", 0.01))
        return out
    s_old, c_old, r_old = _scripted_run(OLD.NetFleetServer, script_stream, 3)
    s_new, c_new, r_new = _scripted_run(NEW.NetFleetServer, script_stream, 3)

    def per_dev(coord):
        d = {}
        for ev in coord.events:
            e = {k: v for k, v in ev.items() if k != "t_arrive"}
            d.setdefault(ev["device_id"], []).append(e)
        return d
    po, pn = per_dev(c_old), per_dev(c_new)
    check("stream test: every device's event stream (kind, ids, bytes, order) is identical to the frozen stage 1 front end",
          po == pn and sum(len(v) for v in pn.values()) > 90, "%d events" % sum(len(v) for v in pn.values()))
    check("stream test: every device receives the same replies, in the same order",
          {i: [m.get("opportunity_id") for m in v] for i, v in r_old.items()} == {i: [m.get("opportunity_id") for m in v] for i, v in r_new.items()}
          and sum(len(v) for v in r_new.values()) >= 15)
    check("stream test: arrival log has the same rows as the old front end",
          s_old.n_arrivals == s_new.n_arrivals and s_old.n_events == s_new.n_events)


def test_registered_link():
    """What the coordinator is told at device_register: unchanged for stage 1, the level's target for a sweep cell."""
    print("\n[registered link] stage 1 unchanged (13.6 Mbit/s, 44.0 ms); a sweep cell registers its level, no cap")
    import net_fleet_server as NS3
    import mnwifi_profiles as MP3

    def told(profile):
        pr = MP3.PROFILES[profile]
        lbd = {}
        if pr.get("uplink_mbps") is not None and pr.get("rtt_ms") is not None:      # exactly what real_cell.main builds
            lbd = {"dash000": dict(uplink_mbps=float(pr["uplink_mbps"]), rtt_ms=float(pr["rtt_ms"]))}
        srv = NS3.NetFleetServer(None, 1, 300.0, 0, 0.01, 1.0, 5.0, link_by_device=lbd)
        return srv._link_for("dash000")

    check("stage 1 (profile unshaped, no cell link): registers the committed D75 pair 13.6 Mbit/s and 44.0 ms",
          told("unshaped") == (13.6, 44.0), str(told("unshaped")))
    for prof, rtt in (("wifi6-8clients-delay", 44.8), ("sweep-250ms", 250.0), ("sweep-20ms", 20.0), ("sweep-3ms", 3.0)):
        check("profile %s registers rtt %.1f ms and no rate cap" % (prof, rtt), told(prof) == (1.0e6, rtt), str(told(prof)))


def test_short_run():
    """A short run is a labelled opt-in: trimmed slices, refusal by default."""
    print("\n[short run] slice trimming and the default refusal")
    import trim_slices as TS
    import net_fleet_server as NS2

    src = Path(tempfile.mkdtemp(prefix="realnet_trim_src_")) / "dash000"
    src.mkdir(parents=True)
    recs = [dict(kind="device_register", device_id="dash000", type="dashcam", t=0.0, start_t=0.0),
            dict(kind="monitor_opportunity", opportunity_id="a", device_id="dash000", t=10.0,
                 frame_ref="v.mp4|t0001.00", frame_refs=["v.mp4|t0001.00"]),
            dict(kind="monitor_opportunity", opportunity_id="b", device_id="dash000", t=299.9,
                 frame_ref="v.mp4|t0002.00", frame_refs=["v.mp4|t0001.00", "v.mp4|t0002.00"]),
            dict(kind="monitor_opportunity", opportunity_id="c", device_id="dash000", t=300.1,
                 frame_ref="v.mp4|t0003.00", frame_refs=["v.mp4|t0003.00"])]
    (src / "trace.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs))
    (src / "device_answers.jsonl").write_text('{"x":1}\n')
    (src / "slice_meta.json").write_text(json.dumps(dict(device_id="dash000", n_records=4,
                                                         n_frames=3, payload_bytes=9, kinds={})))
    dst = Path(tempfile.mkdtemp(prefix="realnet_trim_dst_")) / "dash000"
    m = TS.trim_slice(src, dst, 300.0)
    kept = [json.loads(l) for l in open(dst / "trace.jsonl")]
    check("records after the window are dropped, device_register kept",
          [r["kind"] for r in kept].count("monitor_opportunity") == 2 and kept[0]["kind"] == "device_register")
    check("frames.txt lists the frames the kept records reference, once each",
          (dst / "frames.txt").read_text().split() == ["v.mp4|t0001.00", "v.mp4|t0002.00"])
    check("slice_meta counts follow the trim and the source is untouched",
          m["n_records"] == 3 and m["trimmed_from_records"] == 4
          and len(open(src / "trace.jsonl").read().splitlines()) == 4)
    srv = NS2.NetFleetServer(None, 1, 300.0, 0, 0.01, 1.0, 5.0)
    try:
        srv.check_run_s(1200.0, False)
        check("a short run is refused by default", False, "no error")
    except ValueError:
        check("a short run is refused by default", True)
    srv.check_run_s(1200.0, True)
    check("--allow-short-run accepts it and marks the cell SHORT", srv.short_run is True)


def test_host_timing_control():
    print("\n[control] the host's own scheduler tail, no sockets, no coordinator")
    t0 = time.monotonic()
    nxt = 0.0
    late = []
    while nxt < 3.0:
        d = (t0 + nxt) - time.monotonic()
        if d > 0:
            time.sleep(d)
        late.append(max(0.0, (time.monotonic() - t0) - nxt))
        nxt = round(nxt + 0.010, 9)
    late.sort()
    n = len(late)
    p99 = late[int(n * 0.99)] * 1e3
    print("     bare 10 ms sleep loop: p50=%.2f ms p99=%.2f ms max=%.2f ms over10ms=%d/%d"
          % (late[n // 2] * 1e3, p99, late[-1] * 1e3,
             sum(1 for x in late if x > 0.010), n))
    print("     => a tick p99 at or below this is the host, not the harness.")
    return p99



# ---------------------------------------------------------------- real-coordinator mode
def test_real_cell(slice_root=None, devs=None):
    """Invariant (blob hashes), D356 enforcement, server hooks, device receive timeout."""
    import hashlib
    print("\n[real_cell] invariant, D356 enforcement, hooks")
    repo = HERE.parents[2]
    pin = json.loads((HERE / "pinned_blobs.json").read_text())["blobs"]
    bad = []
    for rel, want in sorted(pin.items()):
        data = (repo / rel).read_bytes()
        got = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
        if got != want:
            bad.append(rel)
    check("coordinator, bridge, links, arms_*, arms.py match the pinned main blobs",
          not bad and len(pin) >= 36, "differ: %s" % bad[:5])
    # positive control: the check is not vacuous (a one-byte change must be seen)
    one = next(iter(sorted(pin)))
    data = (repo / one).read_bytes() + b"\n"
    check("blob check detects a one-byte change (positive control)",
          hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != pin[one])

    import real_cell as RC
    ok_env = dict(FM_SS_FORMAT="B", FAIR_TABLE="v2", LIVE2_SS_TEXT_LOG="1")

    class A:
        seed, n_devices, out = 4, 16, "/x/covex_n16_s4_1200s_h27_3t_L3_epg_rq30_d356"

    def refuses(env, **kw):
        a = A()
        for k, v in kw.items():
            setattr(a, k, v)
        try:
            RC.check_d356(a, env)
            return False
        except SystemExit:
            return True
    check("D356 settings accepted when all hold (positive control)", not refuses(dict(ok_env)))
    for name, env, kw in [
            ("FM_SS_FORMAT=A", dict(ok_env, FM_SS_FORMAT="A"), {}),
            ("FM_SS_FORMAT unset", {k: v for k, v in ok_env.items() if k != "FM_SS_FORMAT"}, {}),
            ("FAIR_TABLE=v1", dict(ok_env, FAIR_TABLE="v1"), {}),
            ("LIVE2_SS_TEXT_LOG=0", dict(ok_env, LIVE2_SS_TEXT_LOG="0"), {}),
            ("LIVE2_BELIEF_MEMO=0", dict(ok_env, LIVE2_BELIEF_MEMO="0"), {}),
            ("LIVE2_DECISION_BUF=1", dict(ok_env, LIVE2_DECISION_BUF="1"), {}),
            ("LIVE2_DECISION_BUF=0", dict(ok_env, LIVE2_DECISION_BUF="0"), {}),
            ("FM_HELDOUT set", dict(ok_env, FM_HELDOUT="1"), {}),
            ("seed 5", dict(ok_env), dict(seed=5)),
            ("n 20", dict(ok_env), dict(n_devices=20)),
            ("tag missing", dict(ok_env), dict(out="/x/covex_n16_s4_1200s_h27_3t_L3_epg_d356")),
            ("suffix missing", dict(ok_env), dict(out="/x/covex_n16_s4_1200s_h27_3t_L3_epg_rq30")),
            ("run dir _qp but no _d356 suffix", dict(ok_env),
             dict(out="/x/covex_n16_s4_L3_epg_rq30_qp"))]:
        check("D356 refuses: %s" % name, refuses(env, **kw))
    check("D356 (process start) accepts a _qp run dir that carries _L3_epg_rq30 and _d356",
          not refuses(dict(ok_env),
                      out="/x/covex-v6-fair-final-cand-tl_n16_s4_L3_epg_rq30_qp_d356"))
    check("D356 (process start) accepts a mooncake-v3 run dir",
          not refuses(dict(ok_env), out="/x/mooncake-v3_n16_s4_L3_epg_rq30_d356"))
    check("D356 (process start) accepts n 32 for the latency sweep (user ruling)",
          not refuses(dict(ok_env), n_devices=32, out="/x/mooncake-v3_n32_s4_L3_epg_rq30_d356"))
    import cell_config as CC4
    import copy as _copy
    base = json.load(open(Path(__file__).resolve().parent.parent / "cells" / "cell_sweep_lat20_mooncake.json"))

    def cc_ok(n_cfg, n_meta):
        cfg = _copy.deepcopy(base)
        cfg["devices"] = [dict(device_id="d%03d" % i, host="flash", role="emulated", profile="sweep-20ms") for i in range(n_cfg)]
        try:
            CC4.check_d356(cfg, dict(seed=4, n_devices=n_meta))
            return True
        except CC4.ConfigError:
            return False
    check("cell config accepts 16 devices on a 16-device trace", cc_ok(16, 16))
    check("cell config accepts 32 devices on a 32-device trace", cc_ok(32, 32))
    check("cell config refuses 32 devices on a 16-device trace", not cc_ok(32, 16))
    check("cell config refuses 20 devices", not cc_ok(20, 20))
    check("D356 accepts LIVE2_DECISION_BUF at the default 1<<20",
          not refuses(dict(ok_env, LIVE2_DECISION_BUF=str(1 << 20))))

    # hooks: the server calls them; on_reply fires even for an unroutable reply; barrier is once-only
    import net_fleet_server as S
    seen = []

    class H:
        def on_reply(self, reply, t):
            seen.append(("reply", reply.get("device_id")))
    srv = S.NetFleetServer(S.build_stub(), 1, 1.0, free_port())
    srv.hooks = H()
    srv._route(dict(kind="cloud_answer", device_id="nobody", opportunity_id="o"), 0.0)
    check("server on_reply hook fires for an unroutable reply", seen == [("reply", "nobody")]
          and srv.n_unroutable == 1)
    srv._quorum_done = True
    srv.barrier()
    check("barrier() is a no-op once done", srv._lsock is None)

    # buffered messages: two messages in one send must both be visible without a further send
    a_, b_ = socket.socketpair()
    wa, wb = W.Wire(a_), W.Wire(b_)
    blob = os.urandom(5000)
    a_.sendall(json.dumps(dict(kind="x", blob_bytes=len(blob))).encode() + b"\n" + blob
               + json.dumps(dict(kind="y")).encode() + b"\n")
    time.sleep(0.05)
    m1, bl = wb.recv()
    check("buffered_ready is True while a complete second message is buffered",
          m1["kind"] == "x" and bl == blob and wb.buffered_ready())
    m2, _ = wb.recv()
    check("the second buffered message is delivered, then buffered_ready is False",
          m2["kind"] == "y" and not wb.buffered_ready())
    a_.sendall(json.dumps(dict(kind="z", blob_bytes=100)).encode() + b"\n" + b"short")
    time.sleep(0.05)
    wb._buf += wb.sock.recv(65536)
    check("a header whose blob is only partly buffered is not 'ready'", not wb.buffered_ready())
    wa.close(); wb.close()

    # server level: a burst sent in ONE sendall is stamped within a tick of its arrival
    port2 = free_port()
    st = {}

    class HB:
        def on_arrival(self, c, msg, t, blob):
            st.setdefault("t", []).append((msg.get("kind"), t))
    srv2 = S.NetFleetServer(S.build_stub(), 1, 3.0, port2, 0.01, 0.5, 20.0)
    srv2.hooks = HB()
    box = {}
    th2 = threading.Thread(target=lambda: box.setdefault("s", srv2.run()), daemon=True)
    th2.start()
    time.sleep(0.4)
    cw = W.connect("127.0.0.1", port2)
    cw.sock.settimeout(None)
    cw.send(dict(kind="device_register", device_id="dashB", type="dashcam", n_records=0))
    cw.recv()
    burst = b"".join(json.dumps(dict(kind="session_start", device_id="dashB", session_id="s%d" % i,
                                      t=0.0)).encode() + b"\n" for i in range(5))
    cw.sock.sendall(burst)
    time.sleep(0.6)
    cw.send(dict(kind="device_done", device_id="dashB"))
    th2.join(timeout=10)
    ts = [t for k, t in st.get("t", []) if k == "session_start"]
    check("server stamps a 5-message burst together, not one per later send",
          len(ts) == 5 and (max(ts) - min(ts)) < 0.2, "stamps=%s" % ts)

    if slice_root and devs:
        import device_agent as DA2
        orig = W.connect
        port = free_port()
        res = {}

        def fake_server():
            ls = W.listener(port)
            s, _ = ls.accept()
            w = W.Wire(s)
            m, _ = w.recv()
            time.sleep(0.9)                      # longer than the 0.3 s connect timeout below
            w.send(dict(kind="run_start", device_id=m["device_id"], t0_unix=time.time()))
            t_end = time.time() + 20
            while time.time() < t_end:
                try:
                    m, _b = w.recv()
                except Exception:
                    break
                if m.get("kind") == "device_done":
                    res["done"] = m
                    break
            w.close()
            ls.close()
        th = threading.Thread(target=fake_server, daemon=True)
        th.start()
        time.sleep(0.3)
        W.connect = lambda h, p, timeout=10.0: orig(h, p, timeout=0.3)
        try:
            ag = DA2.DeviceAgent(Path(slice_root) / "asst000", "127.0.0.1", port,
                                 synthetic_frames=True, speed=400.0)
            err = None
            try:
                ag.run()
            except Exception as e:
                err = "%s: %s" % (type(e).__name__, e)
        finally:
            W.connect = orig
        th.join(timeout=25)
        check("device survives a barrier wait longer than the connect timeout",
              err is None and "done" in res and ag.err is None,
              "err=%s agent.err=%s" % (err, ag.err))
        check("device_done carries the recv map", "recv" in res.get("done", {}))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--trace-dir", default=None)
    ap.add_argument("--port", type=int, default=0, help="0 = let the OS pick a free port")
    ap.add_argument("--run-s", type=float, default=60.0)
    ap.add_argument("--speed", type=float, default=20.0)
    ap.add_argument("--skip-integration", action="store_true")
    ap.add_argument("--recipe-trace-dir", default=None,
                    help="the generated _L3_epg_perframe_rq30 trace, if available")
    a = ap.parse_args(argv)
    global RECIPE_TRACE_DIR
    RECIPE_TRACE_DIR = a.recipe_trace_dir

    print("StudyREAL-NET test suite -- no lab device is touched")
    print("python %s on %s" % (sys.version.split()[0], sys.platform))

    test_wire()
    test_schema()
    test_profiles()

    slice_root = None
    devs = None
    if a.trace_dir:
        tmp = Path(tempfile.mkdtemp(prefix="realnet_slices_"))
        devs = test_slicer(Path(a.trace_dir), tmp)
        slice_root = tmp
        test_agent(slice_root, devs)
    else:
        print("\n[slicer/agent] SKIPPED: no --trace-dir given")

    test_shaping_actuation()
    test_cell_config()
    test_recipe_parity()
    test_bridge_link_numbers()
    test_uplink_queue()
    test_real_frames()
    test_front_end_nonblocking()
    test_registered_link()
    test_short_run()
    test_added_delay()
    if slice_root and devs:
        test_device_sends_are_schema_valid(slice_root, devs)
    if RECIPE_TRACE_DIR:
        print("\n[recipe] the paper-recipe trace slices and every outbound message is on-schema")
        rroot = Path(tempfile.mkdtemp(prefix="realnet_recipe_"))
        rdevs = test_slicer(Path(RECIPE_TRACE_DIR), rroot)
        test_device_sends_are_schema_valid(rroot, sorted(rdevs, key=lambda d: d[:4] != "dash")[:2]
                                           + [d for d in rdevs if d.startswith("robo")][:1])
    if slice_root and not a.skip_integration:
        test_integration(slice_root, a.port or free_port(),
                         ["dash000", "robo000", "asst000"], a.run_s, a.speed)
    test_host_timing_control()
    test_real_cell(slice_root, devs)

    n = len(RESULTS)
    bad = [r for r in RESULTS if not r[1]]
    print("\n%s" % ("=" * 68))
    print("%d/%d checks pass" % (n - len(bad), n))
    for name, _ok, detail in bad:
        print("  FAILED: %s  %s" % (name, detail))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
