"""Open an Atlas page, reusing the local server for subsequent launches."""
import json
from pathlib import Path
import subprocess
import sys
import time
from urllib.request import urlopen
import webbrowser

BASE="http://127.0.0.1:8800"
ROOT=Path(__file__).resolve().parent


def ready():
    try:
        with urlopen(BASE+"/api/projects",timeout=1) as response:
            entries=json.load(response)
            return len(entries)==33 and entries[0]["title"]=="Graph tracer"
    except (OSError,ValueError,KeyError,IndexError,TypeError):
        return False


def launch(project=0):
    url=BASE+(f"/lab/{project}/" if project else "/")
    server=None
    try:
        if not ready():
            print("Starting Atlas at",url,flush=True)
            server=subprocess.Popen([sys.executable,"-B","portal.py"],cwd=ROOT)
            while not ready():
                if server.poll() is not None:
                    raise SystemExit("Atlas failed to start. Check dependencies and port 8800.")
                time.sleep(.3)
        print("Open",url,flush=True)
        webbrowser.open(url)
        if server:
            server.wait()
    except KeyboardInterrupt:
        if server and server.poll() is None:
            server.terminate()


if __name__=="__main__":
    launch()
