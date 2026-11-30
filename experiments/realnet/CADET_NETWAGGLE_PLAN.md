# Shaping the live fleet with CADET NetWaggle (Mininet-WiFi): what fits, what is needed

Read 2026-11-30 from `nesl/cadet` at `9e1191a` (docs, `cadet/network/netwaggle/`, `docker/netwaggle.Dockerfile`).
Nothing was run. This is a plan for stage 3 (shaped cells); stages 1 and 2 use the raw lab LAN.

## What NetWaggle does and does not do
- It builds a Mininet-WiFi topology inside one privileged container on ONE machine. Every node that
  has a `link` or attaches to a `connector` becomes an emulated host (station or host) in its own
  namespace. A shaped link is a path between two emulated hosts, shaped by netem (wired) or by the
  propagation model and wmediumd (wifi cell). Traffic that is not on a link leaves by an unshaped
  bypass interface with NAT.
- A wireless topology needs the container to share the host's network namespace (`mac80211_hwsim`
  creates its radios there), the host's `/lib/modules`, Open vSwitch, and `/sys/kernel/debug`.
  `mac80211_hwsim` is a global kernel module: loading it loads it in the host kernel.
- The emulated network is between emulated hosts. The H100 is not one, and a real Jetson is not one.
- CADET refuses to attach a qdisc to a remote node; the Orin kernels have no netem, tbf, ifb or
  hwsim. So nothing can be shaped on a Jetson or on the H100.
- `Emulator` (`build`, `start`, `popen(host, argv)`, `stop`) and `Topology` can be used without a
  CADET application config, so our `device_agent.py` can be run inside station namespaces.

## Fit for our fleet
| Part | How |
|---|---|
| 13 virtual Jetsons (flash) | One wifi cell on flash: 13 stations on one access point plus one relay host. Each station runs one `device_agent.py` (not the one-process fleet client) pointed at the relay. The cell shares one medium, so uplink contention and queueing are real, not arithmetic. |
| Relay host | An emulated host on the cell running a TCP forwarder (socat or a small Python relay) from its listening port to the H100 server port over the unshaped bypass. The shaped leg is station to relay; the relay to H100 leg is the raw LAN (about 0.3 ms). Same shape as CADET's own sensors to gateway to cloud examples. |
| 3 real Jetsons | Cannot be stations. Options: (A) leave them on the raw LAN as real-hardware controls and shape only the 13; (B) a relay on flash per real Jetson, placed in the topology, so the Jetson connects to flash:port and the shaped leg is inside the container (needs a DNAT or host-side listener into the namespace; more plumbing; the Jetson to flash leg stays unshaped); (C) CADET `delay` mode on the server (message level, no TCP effects, no uplink queueing without the FIFO change in the earlier handoff). Recommendation: A for the first shaped cell, B only if the paper needs the real devices shaped. |

## State on flash (read only, 2026-11-30)
Ubuntu 22.04.4, kernel 6.8.0-138, Docker 28.5.1 (user `pragya` is in the docker group), images
`cadet-netwaggle:dev` (1.66 GB) and `cadet-netwaggle:av` already built, `openvswitch`, `sch_netem`,
`ifb` loaded, `mac80211_hwsim` available but not loaded, `~/cadet-demo` holds a CADET checkout.
No sudo without a password.

## To do before a shaped cell (none of it needed for stages 1 and 2)
1. flash: dry run of `examples/distributed_sensing/wifi_5.yaml` in the netwaggle container to prove
   hwsim, wmediumd and teardown work on this host (loads a kernel module and creates radios in the
   host namespace; needs the user's OK).
2. Write the 13-station topology (positions and propagation model are a choice to register before
   use), the relay, and a driver that calls `Emulator.build/start/popen/stop` and runs one
   `device_agent.py` per station. Per-station logs replace the one-process fleet client's.
3. Decide A, B or C above.
4. Check that a station's `uplink_mbps` and RTT as seen by the coordinator (`device_register`) are
   taken from the measured cell, not from the D75 default.
5. Stage 3 needs question-first on the live client (D-L6), or the shaped result is labelled FIFO.
