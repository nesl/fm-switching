#!/usr/bin/env python3
"""The coordinator's HTTP on ONE async client, off the decision loop. CPU only.

StudyLIVE2-harness. `backend.Live2Backend` posts with `urllib` on a 64-thread pool: every
response-reading thread holds the GIL while it decodes, and the body is serialized by
`json.dumps` on that thread too. In StudyLIVE2-pilot that pipeline left the real-time fleet
emulator's clock p99 511.6 ms late at 8 devices while the coordinator itself was idle (decision
p99 0.70 ms, CPU 4.7 %).

Two committed precedents are followed here, both from StudyRH6's row:

  * "frames base64-encoded once per process before the first cell and the body assembled from
    PRE-SERIALISED IMAGE FRAGMENTS (a 300-frame D2 request is 54 MB; RH5 json-serialised it in
    the event loop)" - so this module never calls `json.dumps` on a body that carries image
    bytes. `wire_bytes` splices the already-encoded base64 in, and the fragments come from
    `framecache.FrameCache`.
  * "httpx connection limit 16,384 (RH5 1,024)" - the pool limit is a flag, defaulted high.

WHAT DOES NOT CHANGE. The bytes on the wire, the arms, the decisions, the schema, the digests
and the scoring. `test_live2_harness.py` asserts `json.loads(wire_bytes(body))` equals
`json.loads(json.dumps(strip_internal(materialized_body)))` on every body shape this harness
sends, so the fast path is a serialization change and nothing else.

NOTHING HERE MEASURES ANYTHING. Latency fields it returns are the harness's own timings, exactly
as `Live2Backend` returns them.
"""
from __future__ import annotations

import asyncio
import json
import os
import threading
import time
from concurrent.futures import Future
from typing import Any, Dict, List, Optional

import bodies as B
from backend import Live2Submission

_SEP = b","


def _frag(part: Dict[str, Any]) -> bytes:
    """One content part as JSON bytes, splicing base64 in rather than re-encoding it.

    The base64 alphabet and the `data:image/jpeg;base64,` prefix contain no character JSON has
    to escape, which is why the splice is exact; everything else goes through `json.dumps`.
    """
    if part.get("type") != "image_url":
        return json.dumps(part).encode()
    iu = part.get("image_url")
    if not isinstance(iu, dict) or "url" not in iu:
        return json.dumps(part).encode()
    url = iu["url"]
    if not isinstance(url, str) or '"' in url or "\\" in url:
        return json.dumps(part).encode()
    uuid = json.dumps(part.get("uuid"))
    return (b'{"type":"image_url","image_url":{"url":"' + url.encode()
            + b'"},"uuid":' + uuid.encode() + b'}')


def wire_bytes(body: Dict[str, Any]) -> bytes:
    """The request body as bytes, without serializing the image payloads twice."""
    rest = {k: v for k, v in body.items() if k != "messages"}
    msgs = body.get("messages") or []
    if len(msgs) != 1 or not isinstance(msgs[0], dict):
        return json.dumps(body).encode()
    msg = msgs[0]
    head = {k: v for k, v in msg.items() if k != "content"}
    out: List[bytes] = [b"{"]
    for k, v in rest.items():
        out += [json.dumps(k).encode(), b":", json.dumps(v).encode(), _SEP]
    out.append(b'"messages":[{')
    for k, v in head.items():
        out += [json.dumps(k).encode(), b":", json.dumps(v).encode(), _SEP]
    out.append(b'"content":[')
    parts = msg.get("content") or []
    for i, p in enumerate(parts):
        if i:
            out.append(_SEP)
        out.append(_frag(p))
    out.append(b"]}]}")
    return b"".join(out)


class AsyncLive2Backend:
    """One asyncio loop in one thread, one `httpx.AsyncClient`, bodies built on that loop."""

    def __init__(self, base_url: str, model: str = "32BI", strip_hints: bool = True,
                 cache: Any = None, limit: int = 16384, timeout_s: float = 600.0,
                 record_bodies: bool = True, time_scale: float = 1.0,
                 http_client: Optional[str] = None) -> None:
        import httpx
        # D347 per-device HTTP client. "perdevice" (default) = one httpx.AsyncClient per device_id,
        # created lazily on the loop thread; "single" = the one shared client of the D346 tree.
        # Same `limits` and timeout in every client; request order, bodies and headers unchanged.
        mode = str(http_client if http_client is not None
                   else (os.environ.get("FM_HTTP_CLIENT") or "perdevice")).strip().lower()
        if mode not in ("single", "perdevice"):
            raise ValueError(f"FM_HTTP_CLIENT must be single or perdevice, got {mode!r}")
        self.http_client_mode = mode
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.strip_hints = bool(strip_hints)
        self.cache = cache
        self.record_bodies = bool(record_bodies)
        self.time_scale = float(time_scale)
        self.sent: List[Dict[str, Any]] = []
        self._lock = threading.Lock()
        self._loop = asyncio.new_event_loop()
        self._ready = threading.Event()
        self._thread = threading.Thread(target=self._serve, name="live2-http", daemon=True)
        self._thread.start()
        self._ready.wait(10.0)
        limits = httpx.Limits(max_connections=int(limit),
                              max_keepalive_connections=int(limit))
        self._httpx = httpx
        self._limits = limits
        self._timeout = httpx.Timeout(timeout_s)
        self._clients: Dict[Any, Any] = {}
        self._closing = False
        self._client = (httpx.AsyncClient(timeout=self._timeout, limits=limits)
                        if mode == "single" else None)
        self.build_s = 0.0
        self.n_built = 0
        # D84 presence, counted on the WIRE body (after materialize resolves deferred parts and strip_internal):
        # image parts per traffic class, and how many carry a non-empty "uuid" (A6000 / D143 item 4). Output only.
        self.img_parts: Dict[str, int] = {}
        self.img_parts_with_uuid: Dict[str, int] = {}
        self.end_wall: Dict[str, float] = {}
        self.on_complete: Any = None
        self.on_first: Any = None
        self.run_clock: Any = None
        self.scheduling_policy: str = "fcfs"
        self.wire_extra_ms: List[float] = []
        self.submit_total_ms: List[float] = []
        self.first_gap_ms: List[float] = []      # first SSE line -> first content token
        self.callback_errors: List[str] = []

    # ---- the loop thread
    def _serve(self) -> None:
        asyncio.set_event_loop(self._loop)
        self._loop.call_soon(self._ready.set)
        self._loop.run_forever()

    # ---- the Live2Backend surface the coordinator uses
    def submit_live2(self, sub: Live2Submission) -> Future:
        return asyncio.run_coroutine_threadsafe(self._post(sub), self._loop)

    def _client_for(self, sub: Live2Submission) -> Any:
        """The client a request goes through. Runs on the loop thread only (`_post` is scheduled
        by `run_coroutine_threadsafe(..., self._loop)`), so the dict needs no lock."""
        if self._client is not None:                       # single mode, or an injected client
            return self._client
        if self._closing:
            raise RuntimeError("backend is closed")
        key = getattr(sub, "device_id", None)              # None key: requests with no device id
        c = self._clients.get(key)
        if c is None:
            c = self._httpx.AsyncClient(timeout=self._timeout, limits=self._limits)
            self._clients[key] = c
        return c

    async def _aclose_all(self) -> None:
        self._closing = True
        cs = list(self._clients.values())
        if self._client is not None:
            cs.append(self._client)
        await asyncio.gather(*[c.aclose() for c in cs], return_exceptions=True)

    def close(self) -> None:
        try:
            coro = (self._client.aclose() if self.http_client_mode == "single" and self._client is not None
                    else self._aclose_all())
            fut = asyncio.run_coroutine_threadsafe(coro, self._loop)
            fut.result(30.0)
        except Exception:                                             # noqa: BLE001
            pass
        self._loop.call_soon_threadsafe(self._loop.stop)
        self._thread.join(10.0)

    # ---- /metrics scrape (D213 item 2, escalation E1). DEFAULT OFF until its byte-identity
    # proof runs; D187 rules that held or unproved code defaults OFF.
    #
    # WHY THIS EXISTS AT ALL, because the obvious reading of hit 6 is wrong: `cloud.gpu_kv_fraction`
    # is 0.0 in EVERY reported live2 cell, and NOT because a fetch failed and NOT because a key was
    # renamed. `st.metrics` has exactly ONE writer, `coordinator.py:489`, which is skipped on dry
    # cells, and in every reported live2 cell `be` is THIS class, which is not an `HttpBackend`
    # subclass and never scraped /metrics at all. So the field was never populated by anything.
    # Correcting the key name alone would have left the gate at 0.0 for ever AND LOOKED LIKE A PASS.
    #
    # THE POLICY IS NOT REIMPLEMENTED HERE. It is `adapter.HttpBackend._fetch_metrics`, which
    # already carries the D209 (2) semantics: both key spellings accepted
    # (`vllm:kv_cache_usage_perc` on this vLLM 0.31.0 build, `vllm:gpu_cache_usage_perc` on the
    # older build and the fake server), republished under the older name so NO READER CHANGES, and
    # NEVER 0.0 by default - a failed fetch or an absent key is marked missing and served the last
    # good value at most LAST_GOOD_MAX_AGE_S old, else UNKNOWN AND CONSERVATIVE. Duplicating that
    # would give the two paths room to drift, and the whole defect class here is a second code path
    # quietly disagreeing with the first.
    METRICS_SCRAPE_DEFAULT = False

    # D216 (2) / D222 (1) g / D227: THE WIRING, AND THE ONE DESIGN DECISION IN IT.
    #
    # `metrics()` now MERGES the scrape, which is what turns this from a method nobody calls into
    # a live input: `coordinator.py:489` sets `st.metrics = be.metrics()` and `cstate.py:697`
    # reads `st.metrics["vllm:gpu_cache_usage_perc"]` into `cloud.gpu_kv_fraction`, which is the
    # field `arms_v6cf._pd_free_kv` prices the engine side of the KV pool from. Before this, the
    # chain was broken at exactly one link and the field was identically 0.0 in LIVE cells too.
    #
    # *** THE MERGE IS AN ALLOW-LIST AND THAT IS LOAD-BEARING, NOT TIDINESS. *** An unfiltered
    # merge would also publish `vllm:num_requests_waiting`, and `cstate.py:691` reads that key for
    # `queued_by_class["episodic"]` WITH THE COORDINATOR'S OWN IN-FLIGHT COUNT AS ITS FALLBACK. So
    # an unfiltered merge silently replaces a live, varying value with a different live, varying
    # value for EVERY arm that reads the queue, which (a) breaks the byte-identity D216 (2)
    # requires for every arm that does not read the KV gauge, and (b) publishes a key D218 (3)
    # rules UNPUBLISHED. The filter is therefore the thing that makes E1 safe to land, and the
    # proof runs the unfiltered variant as a POSITIVE CONTROL to show it does move decisions.
    #
    # THE SCRAPE IS POLLED IN THE BACKGROUND AND NEVER INLINE. `metrics()` is called on every
    # coordinator tick; a synchronous urllib fetch with a 5 s timeout there would put HTTP inside
    # the decision period. `adapter.HttpBackend.start_poller` already exists for this and already
    # carries the D209 (2) pre-first-poll value (UNKNOWN AND CONSERVATIVE, never `{}`), so it is
    # used rather than reimplemented.
    #
    # NO SECOND SCRAPER. `_metrics_scraper` below is the ONE scrape path, `adapter`'s, with its
    # D209 (2) missing-value policy and its KV key aliasing. `d213_patch_asyncbackend.py` carries
    # a refusal header recording that a duplicate implementation was added once and retracted.
    PUBLISHED_ENGINE_KEYS = (
        "vllm:gpu_cache_usage_perc",     # the CANONICAL name adapter republishes either spelling under
        "vllm:num_requests_running",
        "vllm:num_preemptions_total",
        "vllm:prefix_cache_queries_total",
        "vllm:prefix_cache_hits_total",
        "vllm:external_prefix_cache_queries_total",
        "vllm:external_prefix_cache_hits_total",
        "vllm:kv_offload_cpu_cache_usage_perc",
        "vllm:kv_offload_load_bytes_total",
        "vllm:kv_offload_load_time_total",
        "vllm:kv_offload_store_bytes_total",
        "vllm:kv_offload_store_time_total",
        "vllm:kv_offload_total_bytes_total",
        # the D209 (2) marking that travels beside the gauge, so a reader can tell an observed
        # value from a last-good one from the conservative placeholder
        "fm_kv_state", "fm_kv_source_key", "fm_kv_age_s", "fm_kv_missing",
        "fm_metrics_fetch_error", "fm_metrics_degraded",
    )
    # NOT PUBLISHED, by ruling, and named here so the omission is a decision and not an oversight.
    WITHHELD_ENGINE_KEYS = {"vllm:num_requests_waiting": "D218 (3): stays UNPUBLISHED; cstate.py:691 "
                                                         "reads it for queued_by_class['episodic'] "
                                                         "and the value it would replace is live "
                                                         "and varying"}
    METRICS_POLL_INTERVAL_S = 0.2

    def _metrics_scraper(self):
        """The v1 backend used ONLY as a /metrics scraper, so its KV policy is the one policy."""
        sc = getattr(self, "_mscraper", None)
        if sc is None:
            from adapter import HttpBackend                                   # noqa: PLC0415
            sc = HttpBackend.__new__(HttpBackend)
            sc.base_url = self.base_url
            sc._metrics_failures = {"n": 0, "last": None, "n_kv_key_missing": 0,
                                    "n_served_last_good": 0, "n_served_unknown": 0,
                                    # D227 (E3): the attempt count, the last success and the names
                                    # found. Declared here too because this constructor bypasses
                                    # `HttpBackend.__init__` and the property's lazy initialiser.
                                    "n_kv_key_aliased": 0, "kv_key_seen": None,
                                    "n_scrapes": 0, "last_success_t": None, "names_found": []}
            self._mscraper = sc
        return sc

    def _metrics_poller(self):
        """The scraper with its background poll running. Started once, lazily, never inline."""
        sc = self._metrics_scraper()
        if not getattr(self, "_mpoll_started", False):
            sc.start_poller(float(self.METRICS_POLL_INTERVAL_S))
            # ONE SYNCHRONOUS FETCH AT SETUP, AND IT CLOSES A HOLE THAT WOULD HAVE READ AS A
            # RESULT. `start_poller` seeds `_metrics` with the D209 (2) pre-first-poll placeholder,
            # whose KV value is the CONSERVATIVE 1.0 and whose `fm_metrics_degraded` is 0.0
            # because nothing has failed yet. Any decision taken in the first poll interval would
            # therefore price the pool as FULL - which makes `_pd_free_kv` return 0 and
            # `pd_kv_bound_by_engine_metric` increment - while `metrics_health` still said
            # `scraped_ok`. That is a non-zero engine-metric bind produced by a placeholder, i.e.
            # exactly the kind of number this item exists to stop reporting as a measurement. One
            # fetch here, outside any decision period, means the first value a decision can read
            # is an observation; and it makes `n_scrapes >= 1` before the cell starts, so `state`
            # is never `never_scraped` on a cell that did enable the scrape.
            sc._metrics = sc._fetch_metrics()
            self._mpoll_started = True
        return sc

    def scrape_metrics(self) -> Dict[str, Any]:
        """The engine's last polled /metrics under the v1 KV policy.

        Returns {} when the scrape is switched off, which is DISTINGUISHABLE from a failed scrape:
        a failure yields the conservative value and a counter.
        """
        if not getattr(self, "metrics_scrape", self.METRICS_SCRAPE_DEFAULT):
            return {}
        return self._metrics_poller().metrics()

    def published_engine_metrics(self) -> Dict[str, Any]:
        """The allow-listed subset of the scrape, which is what reaches a decision."""
        m = self.scrape_metrics()
        if not m:
            return {}
        return {k: m[k] for k in self.PUBLISHED_ENGINE_KEYS if k in m}

    def metrics_health(self) -> Dict[str, Any]:
        """The hit-6 flag for `cell.json`: absent counters mean the scrape never ran, which is NOT
        the same as a clean scrape and must not be reported as one (D227 / E3)."""
        enabled = bool(getattr(self, "metrics_scrape", self.METRICS_SCRAPE_DEFAULT))
        if not enabled:
            # GUARDED, because this is the OFF path and it runs in EVERY cell. `adapter` is NOT
            # already imported by a harness process (checked: `import arms` does not pull it), so
            # an unguarded import here would add a new hard dependency to `metrics()` on the path
            # that is supposed to change nothing. The list is not restated as a fallback: a second
            # copy is how one list becomes two that drift.
            try:
                from adapter import UNTRUSTED_WHEN_SCRAPE_NOT_OK              # noqa: PLC0415
            except Exception:                                                 # noqa: BLE001
                UNTRUSTED_WHEN_SCRAPE_NOT_OK = ()
            return {"state": "never_scraped", "scrape_enabled": False,
                    "engine_metrics_trusted": False, "n_scrapes": 0, "n_failures": 0,
                    "last_success_t": None, "metric_names_found": [],
                    "untrusted_quantities_when_not_ok": list(UNTRUSTED_WHEN_SCRAPE_NOT_OK),
                    "why": ("the /metrics scrape was switched off for this cell, so every "
                            "engine-metric quantity in it is an absence and not an observation")}
        h = self._metrics_poller().metrics_health()
        return dict(h, scrape_enabled=True,
                    poll_interval_s=float(self.METRICS_POLL_INTERVAL_S),
                    published_engine_keys=list(self.PUBLISHED_ENGINE_KEYS),
                    withheld_engine_keys=dict(self.WITHHELD_ENGINE_KEYS))

    def metrics(self) -> Dict[str, Any]:
        out = dict(self._wire_metrics())
        # D216 (2) / D222 (1) g: THE READ THAT MAKES THE SCRAPE LIVE. `metrics_health` is always
        # present (D227), so a cell can never be silent about which of the three states it is in;
        # the allow-listed engine keys are present only when the scrape is on, so a cell run with
        # it off is byte-identical in everything a decision reads.
        out["metrics_health"] = self.metrics_health()
        out.update(self.published_engine_metrics())
        return out


    def _ss_body_dump(self, sub, wire, data) -> None:
        """D345 wire check, OUTPUT ONLY, DEFAULT OFF (LIVE2_SS_BODY_DUMP=<file>): one JSON line per SS (assistance)
        recall request with the body exactly as it goes on the wire (the image data URL replaced by its length and
        sha256), so a short H100 run can be diffed against the profile runner's bodies (ss_format_wire_diff.py)."""
        import hashlib
        import share_admission as SA                                        # noqa: PLC0415
        if SA.type_of_device(sub.device_id) != "assistance":
            return
        b = json.loads(json.dumps(wire))
        for part in b["messages"][0]["content"]:
            u = (part.get("image_url") or {}).get("url") if part.get("type") == "image_url" else None
            if u:
                part["image_url"] = {"url": "<img>", "n_chars": len(u), "sha256_16": hashlib.sha256(u.encode()).hexdigest()[:16]}
        row = dict(request_id=sub.request_id, opportunity_id=sub.opportunity_id, device_id=sub.device_id,
                   frame_refs=list((sub.body.get("_live2") or {}).get("frame_refs") or ()),
                   wire_bytes=len(data), body=b)
        with self._lock:
            with open(os.environ["LIVE2_SS_BODY_DUMP"], "a") as fh:
                fh.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")

    def _wire_metrics(self) -> Dict[str, Any]:
        g = sorted(self.first_gap_ms)
        def _st(v):
            v = sorted(v)
            if not v:
                return dict(n=0)
            return dict(n=len(v), p50=round(v[len(v) // 2], 4), p90=round(v[int(0.9 * len(v))], 4),
                        p99=round(v[min(len(v) - 1, int(0.99 * len(v)))], 4), max=round(v[-1], 4))
        return dict(http_client_mode=self.http_client_mode, n_http_clients=(
                        len(self._clients) if self._client is None else 1),
                    n_built=self.n_built, callback_errors=self.callback_errors[:5],
                    wire_image_parts=dict(self.img_parts), wire_image_parts_with_uuid=dict(self.img_parts_with_uuid),
                    wire_extra_delay_ms=_st(self.wire_extra_ms),
                    submit_delay_total_ms=_st(self.submit_total_ms),
                    first_line_to_first_content_ms=(dict(
                        n=len(g), p50=round(g[len(g) // 2], 4),
                        p99=round(g[min(len(g) - 1, int(0.99 * len(g)))], 4),
                        max=round(g[-1], 4)) if g else dict(n=0)),
                    n_callback_errors=len(self.callback_errors),
                    build_ms_total=round(self.build_s * 1000.0, 3),
                    build_ms_mean=(round(self.build_s * 1000.0 / self.n_built, 4)
                                   if self.n_built else None),
                    cache=(self.cache.stats() if self.cache is not None else None))

    # ---- one request
    async def _post(self, sub: Live2Submission) -> Dict[str, Any]:
        t_build = time.perf_counter()
        body = B.materialize(sub.body, self.cache)
        wire = B.strip_internal(body, strip_hints=self.strip_hints)
        wire = dict(wire)
        wire["model"] = self.model
        try:
            cls = "assistive" if str(getattr(sub, "device_id", "") or "").startswith("asst") else str(sub.kind)
            for part in ((wire.get("messages") or [{}])[0].get("content") or []):
                if isinstance(part, dict) and part.get("type") == "image_url":
                    self.img_parts[cls] = self.img_parts.get(cls, 0) + 1
                    if part.get("uuid"):
                        self.img_parts_with_uuid[cls] = self.img_parts_with_uuid.get(cls, 0) + 1
        except Exception:                                                     # noqa: BLE001
            self.img_parts["_count_error"] = self.img_parts.get("_count_error", 0) + 1
        # vllm-priority (flash's wiring, steps 2 to 4): the arm's priority_ms, carried on the submission,
        # goes to the TOP LEVEL of the body; the assertion refuses a priority sent to a non-priority
        # server and a priority-mode server left without one.
        pri = (sub.meta or {}).get("priority_ms")
        if pri is not None and self.scheduling_policy == "priority":
            wire["priority"] = int(pri)
        assert (self.scheduling_policy == "priority") == ("priority" in wire), \
            "vllm-priority: a priority was sent to a server that is not in priority mode, or the mode is on and no priority was set"
        data = wire_bytes(wire)
        if os.environ.get("LIVE2_SS_BODY_DUMP") and sub.kind == "recall":
            self._ss_body_dump(sub, wire, data)
        self.build_s += time.perf_counter() - t_build
        self.n_built += 1
        if self.record_bodies:
            with self._lock:
                self.sent.append(dict(request_id=sub.request_id, kind=sub.kind,
                                      device_id=sub.device_id, session_id=sub.session_id,
                                      cache_salt=wire.get("cache_salt"),
                                      mm_uuids=list(sub.mm_uuids),
                                      wire_sha256_16=_sha16(data), bytes=len(data)))
        # THE WIRE-TIME STAMP (StudyLIVE2-harness addendum): the request's run time is the run
        # clock's reading NOW, as it goes on the wire, never earlier than the coordinator's own
        # stamp. The total from the epoch's nominal instant is the submit delay a slow decision
        # (or a queue behind one) causes.
        rc = self.run_clock() if self.run_clock is not None else None
        if rc is not None:
            extra = max(0.0, rc - sub.sent_s)
            sub.sent_s = sub.sent_s + extra
            self.wire_extra_ms.append(1000.0 * extra)
            nominal = (sub.meta or {}).get("nominal_t")
            if nominal is not None:
                self.submit_total_ms.append(1000.0 * (sub.sent_s - float(nominal)))
        t0 = time.time()
        ttft = None
        usage: Dict[str, Any] = {}
        status: Optional[int] = None
        err = None
        chunks: List[Dict[str, Any]] = []
        text_parts: List[str] = []
        finish_reason: Optional[str] = None
        first_wall: Optional[float] = None
        # D226 item 4 (logging only, no transport change): whether this request opened a NEW TCP
        # connection or was sent on one REUSED from the pool, from httpcore's own trace events. A
        # request that sees no connect_tcp event before its headers went out was sent on a reused
        # connection. None means no trace event arrived at all (e.g. a mock transport).
        conn = {"connect": False, "sent": False}

        async def _trace(name: str, info: Dict[str, Any]) -> None:
            if name.startswith("connection.connect_tcp"):
                conn["connect"] = True
            elif ".send_request_headers." in name:
                conn["sent"] = True
        exc_type = exc_repr = None
        try:
            async with self._client_for(sub).stream(
                    "POST", self.base_url + "/v1/chat/completions", content=data,
                    headers={"Content-Type": "application/json"},
                    extensions={"trace": _trace}) as r:
                status = r.status_code
                if status != 200:
                    err = f"HTTP {status}: {(await r.aread())[:300]!r}"
                else:
                    async for line in r.aiter_lines():
                        if not line.strip():
                            continue
                        if ttft is None:
                            ttft = time.time() - t0
                        d = _sse(line)
                        if not d:
                            continue
                        u = d.get("usage")
                        if isinstance(u, dict):
                            usage = u
                        for ch in d.get("choices") or ():
                            delta = ch.get("delta") or ch.get("message") or {}
                            piece = (delta.get("content")
                                     or delta.get("reasoning_content") or "")
                            if piece:
                                text_parts.append(piece)
                            if ch.get("logprobs"):
                                chunks.append(dict(logprobs=ch["logprobs"]))
                            if ch.get("finish_reason"):
                                finish_reason = ch["finish_reason"]
                        # StudyLIVE2-harness addendum, ruling Option 1: the answer leaves at its
                        # FIRST CONTENT TOKEN. `ttft_s` keeps its existing definition (the first
                        # SSE line), so the answer's t_done is unchanged; the first content
                        # token's own instant is recorded to show the two coincide.
                        if (first_wall is None and self.on_first is not None
                                and (text_parts or chunks)):
                            first_wall = time.time()
                            self.first_gap_ms.append(1000.0 * (first_wall - t0 - ttft))
                            try:
                                self.on_first(dict(
                                    request_id=sub.request_id, kind=sub.kind, sent_s=sub.sent_s,
                                    ttft_s=ttft, total_s=None, http_status=status, error=None,
                                    usage={}, text="".join(text_parts), chunks=list(chunks),
                                    sub=sub, t_first_content_wall=first_wall))
                            except Exception as e:                    # noqa: BLE001
                                self.callback_errors.append(f"{type(e).__name__}: {e}")
        except Exception as e:                                        # noqa: BLE001
            err = f"{type(e).__name__}: {e}"
            exc_type, exc_repr = type(e).__name__, repr(e)[:300]
        t_end = time.time()
        total = t_end - t0
        # StudyLIVE2-harness addendum (instrumentation): the wall instant the response stream
        # ENDED, so the coordinator process can report the completion-to-forward gap. Harness
        # timing only; nothing in the coordinator's decisions or records reads it.
        self.end_wall[sub.request_id] = t_end
        res = dict(request_id=sub.request_id, kind=sub.kind, sent_s=sub.sent_s,
                   ttft_s=ttft, total_s=total, http_status=status, error=err,
                   usage=usage, text="".join(text_parts), chunks=chunks, sub=sub,
                   t_end_wall=t_end,
                   # D226 item 4: wall seconds from submit to failure, only on an exception.
                   exc_type=exc_type, exc_repr=exc_repr,
                   exc_after_s=(round(total, 6) if exc_type is not None else None),
                   conn_reused=(None if not conn["sent"] else (not conn["connect"])),
                   # D345: only under LIVE2_SS_TEXT_LOG=1 (the SS text log reads it), so the off dict is the old dict
                   **({"finish_reason": finish_reason} if os.environ.get("LIVE2_SS_TEXT_LOG", "0") == "1" else {}))
        # StudyLIVE2-harness addendum: the completion callback runs HERE, on the I/O loop, the
        # moment the stream ends and BEFORE the future resolves, so the decision thread never
        # sees a finished request whose answer has not been forwarded yet.
        if self.on_complete is not None:
            try:
                self.on_complete(res)
            except Exception as e:                                    # noqa: BLE001
                self.callback_errors.append(f"{type(e).__name__}: {e}")
        return res


def _sha16(data: bytes) -> str:
    import hashlib
    return hashlib.sha256(data).hexdigest()[:16]


def _sse(line: str) -> Dict[str, Any]:
    s = line.strip()
    if s.startswith("data:"):
        s = s[5:].strip()
    if not s or s == "[DONE]" or not s.startswith("{"):
        return {}
    try:
        d = json.loads(s)
    except ValueError:
        return {}
    return d if isinstance(d, dict) else {}
