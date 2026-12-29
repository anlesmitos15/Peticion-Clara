"""Carga HTTP real contra Waitress en loopback, bases nuevas y 5.000 filas."""
import concurrent.futures
import json
import math
import os
import re
import secrets
import socket
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.request
import urllib.parse
from pathlib import Path

def server(version, port, database, n):
    from waitress import serve
    if version == "initial":
        from baseline.app import create_app
        app = create_app(database, n)
    else:
        from refined.app import create_app
        from werkzeug.security import generate_password_hash
        app = create_app({"DATABASE":database,"SEED_COUNT":n,"SECRET_KEY":secrets.token_hex(32),
                          "PASSWORD_HASH":generate_password_hash(os.environ["MEASURE_PASSWORD"])})
    serve(app, host="127.0.0.1", port=port, threads=8)

def measure(version, directory, n=5000, requests=300, concurrency=8):
    from http.cookiejar import CookieJar
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        port=sock.getsockname()[1]
    base=f"http://127.0.0.1:{port}"
    env={**os.environ,"MEASURE_PASSWORD":secrets.token_hex(16)}
    Path("evidence").mkdir(exist_ok=True)
    log_path=Path("evidence")/f"http_{version}.log"
    with log_path.open("w",encoding="utf-8") as log:
        proc=subprocess.Popen([sys.executable,"-m","tools.measure","serve",version,str(port),str(Path(directory)/f"{version}.sqlite"),str(n)],env=env,stdout=log,stderr=log)
        try:
            for _ in range(100):
                try:
                    with urllib.request.urlopen(base+("/health" if version=="refined" else "/api/peticiones"),timeout=1):
                        break
                except OSError:
                    time.sleep(.1)
            else:
                raise RuntimeError("Servidor no disponible")
            headers={}
            if version=="refined":
                jar=CookieJar()
                opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
                html=opener.open(base+"/login").read().decode()
                csrf=re.search(r'name="csrf" value="([^"]+)"',html).group(1)
                opener.open(base+"/login",urllib.parse.urlencode({"csrf":csrf,"password":env["MEASURE_PASSWORD"]}).encode()).read()
                headers={"Cookie":"; ".join(f"{c.name}={c.value}" for c in jar)}
            url=base+"/api/peticiones?q=ACA-00"
            def one(_):
                start=time.perf_counter()
                try:
                    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=10) as response:
                        items=json.load(response)
                        ok=response.status==200 and isinstance(items,list) and len(items)==25
                except (OSError,ValueError):
                    ok=False
                return (time.perf_counter()-start)*1000,ok
            for i in range(10):
                one(i)
            start=time.perf_counter()
            with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
                results=list(pool.map(one,range(requests)))
            elapsed=time.perf_counter()-start
            latencies=sorted(t for t,_ in results)
            errors=sum(not ok for _,ok in results)
            return {"version":version,"rows":n,"requests":requests,"concurrency":concurrency,
                    "p95_ms":round(latencies[math.ceil(.95*len(latencies))-1],3),
                    "median_ms":round(statistics.median(latencies),3),"rps":round(requests/elapsed,2),
                    "errors":errors,"error_pct":round(errors/requests*100,2),"elapsed_s":round(elapsed,3)}
        finally:
            proc.terminate()
            proc.wait(timeout=10)

if __name__ == "__main__":
    if len(sys.argv)>1 and sys.argv[1]=="serve":
        server(sys.argv[2],int(sys.argv[3]),sys.argv[4],int(sys.argv[5]))
    else:
        with tempfile.TemporaryDirectory() as directory:
            results=[measure(v,directory) for v in ("initial","refined")]
        output=json.dumps(results,indent=2)
        Path("evidence").mkdir(exist_ok=True)
        Path("evidence/load.json").write_text(output)
        print(output)
