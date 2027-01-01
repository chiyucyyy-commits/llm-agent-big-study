"""QA 冒烟：启动 studio/app.py 于本机回环端口，检查首页、21 站页面、API 与路径穿越防护。"""
import json
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parents[1] / "raw" / "17_studio_smoke.json"


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def get(url, timeout=10):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:
        return -1, str(e).encode()


def main():
    sys.path.insert(0, str(ROOT / "studio"))
    import app as studio_app

    ids = sorted(studio_app.ARCHS)
    port = free_port()
    proc = subprocess.Popen(
        [sys.executable, "-X", "utf8", str(ROOT / "studio" / "app.py"), "--port", str(port)],
        cwd=str(ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(60):
            code, _ = get(base + "/", timeout=2)
            if code == 200:
                break
            time.sleep(0.25)
        result = {"ok": True, "port": port, "arch_count": len(ids), "checks": {}, "failures": []}

        code, body = get(base + "/")
        result["checks"]["hub"] = {"status": code, "bytes": len(body)}
        if code != 200 or b"<html" not in body.lower():
            result["failures"].append(f"hub status={code}")

        station_ok = 0
        for aid in ids:
            code, body = get(f"{base}/a/{aid}")
            if code == 200 and b"<html" in body.lower():
                station_ok += 1
            else:
                result["failures"].append(f"station {aid} status={code}")
        result["checks"]["stations_ok"] = station_ok

        graph_ok = 0
        api_err = []
        for aid in ids:
            code, body = get(f"{base}/api/{aid}/graph")
            try:
                data = json.loads(body)
                if code == 200 and isinstance(data, dict) and data.get("nodes"):
                    graph_ok += 1
                else:
                    api_err.append(f"graph {aid} code={code}")
                nodes = data.get("nodes") if isinstance(data, dict) else None
            except Exception as e:
                api_err.append(f"graph {aid} json error {e}")
                nodes = None
            code, body = get(f"{base}/api/{aid}/flow")
            if code != 200:
                api_err.append(f"flow {aid} code={code}")
            code, body = get(f"{base}/api/{aid}/paper")
            if code != 200:
                api_err.append(f"paper {aid} code={code}")
            code, body = get(f"{base}/api/{aid}/module/__no_such_module__")
            if code != 404:
                api_err.append(f"module404 {aid} code={code}")
        result["checks"]["graph_ok"] = graph_ok
        result["checks"]["api_errors"] = api_err[:20]

        module_ok = 0
        module_total = 0
        for aid in ids:
            mods = studio_app.ARCHS[aid].get("modules", {}) or {}
            for mid in mods:
                module_total += 1
                code, body = get(f"{base}/api/{aid}/module/{urllib.request.quote(str(mid), safe='')}")
                if code == 200:
                    module_ok += 1
        result["checks"]["modules_ok"] = module_ok
        result["checks"]["modules_total"] = module_total

        static_dir = ROOT / "studio" / "static"
        static_files = sorted(p.name for p in static_dir.glob("*") if p.is_file())
        static_res = {}
        for name in static_files[:8]:
            code, body = get(f"{base}/static/{name}")
            static_res[name] = {"status": code, "bytes": len(body)}
        result["checks"]["static"] = static_res

        code, _ = get(f"{base}/static/..%2Fapp.py")
        code2, _ = get(f"{base}/static/../app.py")
        code3, _ = get(f"{base}/a/__nope__")
        result["checks"]["traversal"] = {"encoded_%2F": code, "raw_dotdot": code2, "unknown_station": code3}
        if code == 200 or code2 == 200 or code3 != 404:
            result["failures"].append("path traversal or unknown station not rejected")

        if result["failures"]:
            result["ok"] = False
        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({k: result[k] for k in ("ok", "arch_count", "failures")}, ensure_ascii=False))
        print(json.dumps(result["checks"], ensure_ascii=False)[:600])
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    main()
