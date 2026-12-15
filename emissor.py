"""Interface gráfica e CLI do emissor."""
import argparse
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from streaming import comando_emissor, listar_dispositivos


def cli():
    ap = argparse.ArgumentParser(description="Emissor audiovisual UDP")
    ap.add_argument("--destino"); ap.add_argument("--porta", default="5000")
    ap.add_argument("--fonte", choices=["sintetica", "real"], default="sintetica")
    ap.add_argument("--resolucao", choices=["480p", "720p", "1080p"], default="480p")
    ap.add_argument("--fps", type=int, default=15); ap.add_argument("--bitrate", type=int, default=1200)
    ap.add_argument("--listar-dispositivos", action="store_true")
    a = ap.parse_args()
    if a.listar_dispositivos:
        print(listar_dispositivos()); return
    if not a.destino:
        ap.error("informe --destino ou use --listar-dispositivos")
    try:
        subprocess.run(comando_emissor(a.destino, a.porta, a.fonte, a.resolucao, a.fps, a.bitrate), check=False)
    except (ValueError, RuntimeError) as e:
        ap.error(str(e))


class EmissorApp:
    def __init__(self, root):
        self.root = root; self.proc = None; self.user_stopped = False
        root.title("Emissor | Live Streaming"); root.resizable(False, False)
        f = ttk.Frame(root, padding=16); f.grid()
        self.ip = tk.StringVar(value="127.0.0.1"); self.porta = tk.StringVar(value="5000")
        self.fonte = tk.StringVar(value="sintetica"); self.res = tk.StringVar(value="480p")
        self.fps = tk.StringVar(value="15"); self.rate = tk.StringVar(value="1200")
        campos = [("IP do receptor", self.ip), ("Porta UDP", self.porta)]
        for row, (label, var) in enumerate(campos):
            ttk.Label(f, text=label).grid(row=row, column=0, sticky="w", pady=4)
            ttk.Entry(f, textvariable=var, width=24).grid(row=row, column=1, pady=4)
        for row, label, var, vals in [(2,"Fonte",self.fonte,["sintetica","real"]),(3,"Resolução",self.res,["480p","720p","1080p"]),(4,"FPS",self.fps,["15","24","30","60"]),(5,"Bitrate vídeo (kb/s)",self.rate,[])]:
            ttk.Label(f,text=label).grid(row=row,column=0,sticky="w",pady=4)
            (ttk.Combobox(f,textvariable=var,values=vals,state="readonly",width=21) if vals else ttk.Entry(f,textvariable=var,width=24)).grid(row=row,column=1,pady=4)
        self.estado = tk.StringVar(value="Parado")
        ttk.Label(f,textvariable=self.estado).grid(row=6,column=0,columnspan=2,pady=8)
        ttk.Button(f,text="Iniciar transmissão",command=self.iniciar).grid(row=7,column=0,pady=4)
        ttk.Button(f,text="Interromper",command=self.parar).grid(row=7,column=1,pady=4)
        self.log = tk.Text(f,width=50,height=7,state="disabled"); self.log.grid(row=8,column=0,columnspan=2,pady=8)
        root.protocol("WM_DELETE_WINDOW",self.fechar); self.monitor()

    def mensagem(self,s):
        self.log.configure(state="normal"); self.log.insert("end",s+"\n"); self.log.see("end"); self.log.configure(state="disabled")
    def iniciar(self):
        if self.proc and self.proc.poll() is None: return
        self.user_stopped = False
        try: cmd=comando_emissor(self.ip.get(),self.porta.get(),self.fonte.get(),self.res.get(),int(self.fps.get()),int(self.rate.get()))
        except (ValueError,RuntimeError) as e: messagebox.showerror("Configuração inválida",str(e)); return
        try:
            self.proc=subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,encoding="utf-8",errors="replace",creationflags=subprocess.CREATE_NO_WINDOW if sys.platform=="win32" else 0)
        except OSError as e: messagebox.showerror("Falha ao iniciar",str(e)); return
        self.estado.set("Transmitindo"); self.mensagem("Transmissão iniciada. Ctrl+C ou Interromper para encerrar.")
        threading.Thread(target=self.le_erros,daemon=True).start()
    def le_erros(self):
        proc=self.proc
        if proc and proc.stderr:
            for line in proc.stderr: self.root.after(0,self.mensagem,line.rstrip())
    def parar(self):
        self.user_stopped = True
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:self.proc.wait(timeout=3)
            except subprocess.TimeoutExpired:self.proc.kill(); self.proc.wait(timeout=2)
            self.mensagem("Transmissão encerrada.")
        self.estado.set("Parado")
    def monitor(self):
        if self.proc and self.proc.poll() is not None:
            self.estado.set("Parado" if self.user_stopped else f"FFmpeg encerrou (código {self.proc.returncode})")
        self.root.after(500,self.monitor)
    def fechar(self): self.parar(); self.root.destroy()


if __name__ == "__main__":
    if len(sys.argv)>1: cli()
    else: root=tk.Tk(); EmissorApp(root); root.mainloop()
