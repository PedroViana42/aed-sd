"""Interface gráfica e CLI do receptor."""
import argparse, subprocess, sys, tkinter as tk
from tkinter import ttk, messagebox
from streaming import comando_receptor

def cli():
    ap=argparse.ArgumentParser(description="Receptor audiovisual UDP")
    ap.add_argument("--porta",default="5000"); ap.add_argument("--sem-video",action="store_true")
    a=ap.parse_args()
    try: subprocess.run(comando_receptor(a.porta,not a.sem_video),check=False)
    except (ValueError,RuntimeError) as e: ap.error(str(e))

class ReceptorApp:
    def __init__(self,root):
        self.root=root; self.proc=None; self.user_stopped=False; root.title("Receptor | Live Streaming"); root.resizable(False,False)
        f=ttk.Frame(root,padding=16); f.grid(); ttk.Label(f,text="Porta UDP").grid(row=0,column=0,sticky="w")
        self.porta=tk.StringVar(value="5000"); ttk.Entry(f,textvariable=self.porta,width=24).grid(row=0,column=1,padx=8)
        self.estado=tk.StringVar(value="Parado"); ttk.Label(f,textvariable=self.estado).grid(row=1,column=0,columnspan=2,pady=10)
        ttk.Button(f,text="Iniciar recepção",command=self.iniciar).grid(row=2,column=0,pady=5); ttk.Button(f,text="Interromper",command=self.parar).grid(row=2,column=1,pady=5)
        ttk.Label(f,text="A janela de vídeo e áudio é aberta pelo ffplay.").grid(row=3,column=0,columnspan=2,pady=6)
        self.log=tk.Text(f,width=48,height=6,state="disabled"); self.log.grid(row=4,column=0,columnspan=2,pady=8)
        root.protocol("WM_DELETE_WINDOW",self.fechar); self.monitor()
    def mensagem(self,s):
        self.log.configure(state="normal"); self.log.insert("end",s+"\n"); self.log.see("end"); self.log.configure(state="disabled")
    def iniciar(self):
        if self.proc and self.proc.poll() is None:return
        self.user_stopped=False
        try:cmd=comando_receptor(self.porta.get())
        except (ValueError,RuntimeError) as e:messagebox.showerror("Configuração inválida",str(e));return
        try:self.proc=subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,encoding="utf-8",errors="replace",creationflags=subprocess.CREATE_NO_WINDOW if sys.platform=="win32" else 0)
        except OSError as e:messagebox.showerror("Falha ao iniciar",str(e));return
        self.estado.set("Aguardando fluxo UDP"); self.mensagem("Recepção iniciada. Aguardando mídia UDP.")
        import threading
        threading.Thread(target=self.le_erros,daemon=True).start()
    def le_erros(self):
        proc=self.proc
        if proc and proc.stderr:
            for line in proc.stderr: self.root.after(0,self.mensagem,line.rstrip())
    def parar(self):
        self.user_stopped=True
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:self.proc.wait(timeout=3)
            except subprocess.TimeoutExpired:self.proc.kill();self.proc.wait(timeout=2)
        self.estado.set("Parado"); self.mensagem("Recepção encerrada.")
    def monitor(self):
        if self.proc and self.proc.poll() is not None:self.estado.set("Parado" if self.user_stopped else f"ffplay encerrou (código {self.proc.returncode})")
        self.root.after(500,self.monitor)
    def fechar(self):self.parar();self.root.destroy()

if __name__=="__main__":
    if len(sys.argv)>1:cli()
    else:root=tk.Tk();ReceptorApp(root);root.mainloop()
