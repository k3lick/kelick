"""Honest system-metrics backend.

Every value is measured from the OS or reported as None (rendered
n/a). Nothing is fabricated: first CPU frame, counter resets,
missing /proc, permission errors and unsupported platforms all
yield None. Linux/Termux read /proc + /sys; battery falls back to
termux-battery-status; macOS/Windows have no stdlib source for
these, so they honestly report n/a (disk/uptime excepted, which
are portable via shutil/os).
"""
import os
import time

STATE = {}


def read_text(path):
    with open(path, encoding="utf-8", errors="ignore") as fh:
        return fh.read()


def cpu_percent(reader=read_text, state=STATE):
    """CPU utilisation from /proc/stat jiffy deltas (None = n/a)."""
    try:
        parts = [int(v) for v in reader("/proc/stat").splitlines()[0].split()[1:]]
        if len(parts) < 4:
            return None
        idle = parts[3] + (parts[4] if len(parts) > 4 else 0)
        total = sum(parts)
    except Exception:
        return None
    prev = state.get("cpu")
    state["cpu"] = (idle, total)
    if not prev or total <= prev[1] or idle < prev[0]:
        return None  # first frame / counter reset: honest n/a
    return min(1.0, max(0.0, 1 - (idle - prev[0]) / (total - prev[1])))


def mem_percent(reader=read_text):
    try:
        info = {}
        for line in reader("/proc/meminfo").splitlines():
            if ":" not in line:
                continue
            k, v = line.split(":", 1)
            fields = v.split()
            if fields:
                info[k] = float(fields[0])
        total = info.get("MemTotal", 0)
        avail = info.get("MemAvailable")
        if total > 0 and avail is not None and 0 <= avail <= total:
            return 1 - avail / total, f"{(total-avail)/1048576:.1f}/{total/1048576:.1f}G"
    except Exception:
        pass
    return None, None


def net_status(reader=read_text, state=STATE, glob_fn=None, now=None):
    """Interface state + throughput delta. Counter reset = n/a rate."""
    if glob_fn is None:
        import glob
        glob_fn = glob.glob
    up = []
    rx = tx = 0
    seen = False
    for path in sorted(glob_fn("/sys/class/net/*")):
        name = path.rsplit("/", 1)[-1]
        if name == "lo":
            continue
        try:
            state_name = reader(path + "/operstate").strip()
            rx += int(reader(path + "/statistics/rx_bytes"))
            tx += int(reader(path + "/statistics/tx_bytes"))
        except Exception:
            continue
        seen = True
        if state_name == "up":
            up.append(name)
    now = time.time() if now is None else now
    prev = state.get("net")
    state["net"] = (now, rx, tx)
    rate = None
    if seen and prev and now > prev[0] and rx >= prev[1] and tx >= prev[2]:
        rate = ((rx - prev[1]) + (tx - prev[2])) / (now - prev[0]) / 1024
    return up, rate


def battery_text(pct, status=""):
    return f"{pct}% {status[:4]}".strip()


def battery(reader=read_text, state=STATE, glob_fn=None, which=None,
            run=None, now=None):
    """Battery %: sysfs, else Termux API (15s cache), else n/a."""
    if glob_fn is None:
        import glob
        glob_fn = glob.glob
    for cap in sorted(glob_fn("/sys/class/power_supply/*/capacity")):
        try:
            pct = min(100, max(0, int(reader(cap))))
            status = ""
            try:
                status = reader(cap.replace("capacity", "status")).strip()
            except Exception:
                pass
            return pct / 100, battery_text(pct, status)
        except Exception:
            continue
    now = time.time() if now is None else now
    cached = state.get("batt")
    if cached and now - cached[0] < 15:
        return cached[1], cached[2]
    result = (None, None)
    if which is None:
        import shutil
        which = shutil.which
    exe = which("termux-battery-status")
    if exe:
        try:
            import json
            if run is None:
                import subprocess
                run = subprocess.run
            out = run([exe], capture_output=True, text=True, timeout=3)
            data = json.loads(out.stdout)
            pct = min(100, max(0, int(data["percentage"])))
            result = (pct / 100,
                      battery_text(pct, str(data.get("status", ""))))
        except Exception:
            pass
    state["batt"] = (now, result[0], result[1])
    return result


def disk_percent(path=None):
    """Used fraction + text for the home filesystem (portable)."""
    try:
        import shutil
        usage = shutil.disk_usage(path or os.path.expanduser("~"))
        if usage.total > 0:
            frac = usage.used / usage.total
            return frac, f"{usage.used/2**30:.0f}/{usage.total/2**30:.0f}G"
    except Exception:
        pass
    return None, None


def uptime_seconds(reader=read_text):
    """System uptime from /proc/uptime; None where unavailable."""
    try:
        return max(0.0, float(reader("/proc/uptime").split()[0]))
    except Exception:
        return None


def sysvals(reader=read_text, state=STATE, now=None):
    """All dashboard metrics, cached 1s (dashboard redraws ~5fps)."""
    now = time.time() if now is None else now
    cached = state.get("sysvals")
    if cached and now - cached[0] < 1.0:
        return cached[1]
    cpu = cpu_percent(reader, state)
    mem, mem_text = mem_percent(reader)
    up, rate = net_status(reader, state, now=now)
    batt, batt_text = battery(reader, state, now=now)
    disk, disk_text = disk_percent()
    vals = {"cpu": cpu, "mem": mem, "mem_text": mem_text,
            "net_up": up, "net_rate": rate,
            "batt": batt, "batt_text": batt_text,
            "disk": disk, "disk_text": disk_text,
            "uptime": uptime_seconds(reader)}
    state["sysvals"] = (now, vals)
    return vals
