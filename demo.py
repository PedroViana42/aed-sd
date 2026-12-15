"""Abre as duas interfaces para uma demonstração sintética em localhost."""
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def main():
    missing=[name for name in ("ffmpeg","ffplay") if not shutil.which(name)]
    if missing:
        raise SystemExit("FFmpeg completo precisa estar no PATH; ausente: "+", ".join(missing))
    processes=[]
    flags=subprocess.CREATE_NO_WINDOW if sys.platform=="win32" else 0
    try:
        processes.append(subprocess.Popen([sys.executable,str(ROOT/"receptor.py")],cwd=ROOT,creationflags=flags))
        time.sleep(1.5)
        processes.append(subprocess.Popen([sys.executable,str(ROOT/"emissor.py")],cwd=ROOT,creationflags=flags))
        print("Interfaces abertas. Inicie primeiro a recepção e depois a transmissão (localhost, fonte sintética); feche as duas janelas para encerrar.")
        while any(p.poll() is None for p in processes): time.sleep(.25)
    except KeyboardInterrupt:
        pass
    finally:
        for p in processes:
            if p.poll() is None: p.terminate()
        for p in processes:
            try: p.wait(timeout=3)
            except subprocess.TimeoutExpired: p.kill(); p.wait()

if __name__=="__main__": main()
