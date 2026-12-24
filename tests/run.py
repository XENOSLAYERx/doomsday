#!/usr/bin/env python3
"""Run harness suites on a real Bedrock Dedicated Server, one server per suite, in parallel.
usage: tests/run.py --bds <server dir with a base world> suite [suite...]     (add :2 to boot twice for persistence suites)"""
import argparse, json, os, re, shutil, struct, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FMT = {1: "<b", 2: "<h", 3: "<i", 4: "<q", 5: "<f", 6: "<d"}


def rd(b, i, t):
    if t in FMT: s = struct.calcsize(FMT[t]); return struct.unpack_from(FMT[t], b, i)[0], i + s
    if t == 8: n = struct.unpack_from("<H", b, i)[0]; return b[i + 2:i + 2 + n], i + 2 + n
    if t == 9:
        k, n = struct.unpack_from("<bi", b, i); i += 5; out = []
        for _ in range(n): v, i = rd(b, i, k); out.append(v)
        return (k, out), i
    if t == 10:
        d = {}
        while True:
            k = b[i]; i += 1
            if k == 0: return d, i
            n, i = rd(b, i, 8); v, i = rd(b, i, k); d[n] = (k, v)
    raise ValueError(t)


def wr(t, v):
    if t in FMT: return struct.pack(FMT[t], v)
    if t == 8: return struct.pack("<H", len(v)) + v
    if t == 9: return struct.pack("<bi", v[0], len(v[1])) + b"".join(wr(v[0], x) for x in v[1])
    return b"".join(bytes([k]) + wr(8, n) + wr(k, x) for n, (k, x) in v.items()) + b"\0"


def world(server, name, flat, seed):
    w = os.path.join(server, "worlds", name); os.makedirs(w)
    raw = open(os.path.join(server, "worlds/base/level.dat"), "rb").read(); d, _ = rd(raw, 11, 10)
    if flat: d[b"Generator"] = (3, 2)
    d[b"RandomSeed"] = (4, seed); d[b"experiments"] = (10, {b"experiments_ever_used": (1, 1), b"gametest": (1, 1), b"saved_with_toggled_experiments": (1, 1)})
    b = b"\x0a\0\0" + wr(10, d); open(os.path.join(w, "level.dat"), "wb").write(raw[:4] + struct.pack("<i", len(b)) + b)
    open(os.path.join(w, "levelname.txt"), "w").write(name)
    return w


def run(a, spec, i):
    suite, _, boots = spec.partition(":"); boots = int(boots or 1)
    d = tempfile.mkdtemp(prefix=f"doom_{suite}_", dir=a.work); s = os.path.join(d, "s")
    subprocess.run(["cp", "-al", a.bds, s], check=True)
    for f in ("server.properties",): p = os.path.join(s, f); t = open(p).read(); os.unlink(p); t = re.sub(r"^level-name=.*$", "level-name=t", t, flags=re.M); t = re.sub(r"^server-port=.*$", f"server-port={19200 + i * 2}", t, flags=re.M); t = re.sub(r"^server-portv6=.*$", f"server-portv6={19201 + i * 2}", t, flags=re.M); open(p, "w").write(t)
    w = world(s, "t", not suite.startswith("wild"), 616)
    packs = ["Ajar"] if suite.startswith("ajar") else ["Doomsday", "Ajar"] if suite.startswith("both") else ["Doomsday"]
    shutil.copytree(f"{ROOT}/tests/harness", f"{w}/behavior_packs/harness")
    for n in packs: shutil.copytree(f"{ROOT}/packs/{n}BP", f"{w}/behavior_packs/{n}"); shutil.copytree(f"{ROOT}/packs/{n}RP", f"{w}/resource_packs/{n}")
    open(f"{w}/behavior_packs/harness/scripts/suite.js", "w").write(f'export const SUITE = "{suite}";\n')
    man = lambda p: json.load(open(p + "/manifest.json"))["header"]
    ent = lambda p: {"pack_id": man(p)["uuid"], "version": man(p)["version"]}
    json.dump([ent(f"{w}/behavior_packs/{n}") for n in ["harness", *packs]], open(f"{w}/world_behavior_packs.json", "w")); json.dump([ent(f"{w}/resource_packs/{n}") for n in packs], open(f"{w}/world_resource_packs.json", "w"))
    out = []; t0 = time.time()
    for boot in range(boots):
        p = subprocess.Popen(["./bedrock_server"], cwd=s, env={**os.environ, "LD_LIBRARY_PATH": "."}, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        tm = threading.Timer(a.timeout, p.kill); tm.daemon = True; tm.start()
        for l in p.stdout:
            out.append(l.rstrip())
            if "ran with error" in l: p.kill()
            if "[T] DONE" in l: p.stdin.write("stop\n"); p.stdin.flush()
        p.wait(); tm.cancel()
    open(os.path.join(a.work, suite + ".log"), "w").write("\n".join(out)); shutil.rmtree(d, ignore_errors=True)
    return suite, out, time.time() - t0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("suites", nargs="+"); ap.add_argument("--bds", required=True); ap.add_argument("--work", default=os.path.join(ROOT, "build/tests")); ap.add_argument("--timeout", type=int, default=170); ap.add_argument("-v", action="store_true"); a = ap.parse_args()
    if a.suites == ["all"]: a.suites = "doom menus flight trio sentinel_raise sentinel_side heroes_a heroes_b heroes_c battle_scouts battle_xmen battle_family battle_doomsday battle_rush battle_defeat battle_natural multi perf persist:2 keep_found keep_siege wild_keep sky_hold sky_merge sky_laws form_tide form_ash form_loom heroes_d combos_b battle_keepers ajar_role ajar_doors ajar_guests ajar_moves ajar_watch ajar_defeat both_apart both_fight".split()
    for f in [os.path.join(r, x) for t in ("tests/harness/scripts", "packs/DoomsdayBP/scripts", "packs/AjarBP/scripts") for r, _, fs in os.walk(os.path.join(ROOT, t)) for x in fs]:
        c = subprocess.run(["node", "--input-type=module", "--check"], stdin=open(f), capture_output=True, text=True)
        if c.returncode: sys.exit(f + "\n" + c.stderr[:600])
    a.bds = os.path.abspath(a.bds); os.makedirs(a.work, exist_ok=True); bad = 0
    with ThreadPoolExecutor(6) as ex:
        for suite, out, dt in ex.map(lambda x: run(a, x[1], x[0]), enumerate(a.suites)):
            t = [re.sub(r"^.*?\[T\] ", "", l) for l in out if "[T] " in l]; other = [l for l in out if re.search(r"ERROR|WARN|\[Scripting\]|\[Json\]|\[Molang\]|\[doom\]|\[ajar\]", l) and "[T] " not in l and "experimental" not in l.lower()]
            f = [l for l in t if l.startswith("FAIL")]; ok = any(l.startswith("DONE") for l in t); bad += len(f) + (not ok) + len(other)
            print(f"=== {suite} {dt:.0f}s {t[-1] if ok else 'DID NOT FINISH'}")
            for l in (t if a.v else [x for x in t if not x.startswith("PASS")]): print("  " + l[:1500])
            for l in list(dict.fromkeys(re.sub(r"^\[[^\]]*\] ?", "", x) for x in other))[:40]: print("  LOG " + l[:600])
            if not ok: print("\n".join(out[-25:]))
    sys.exit(bool(bad))
