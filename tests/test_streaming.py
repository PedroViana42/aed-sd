import unittest
from unittest.mock import patch
import socket
import subprocess
import time
import streaming

class ValidacaoTests(unittest.TestCase):
    def test_portas(self):
        self.assertEqual(streaming.validar_porta("65535"), 65535)
        for v in ("0", "65536", "abc", ""):
            with self.subTest(v=v), self.assertRaises(ValueError): streaming.validar_porta(v)

    def test_ip(self):
        self.assertEqual(streaming.validar_ip("127.0.0.1"), "127.0.0.1")
        with self.assertRaises(ValueError): streaming.validar_ip("localhost")

    @patch("streaming.ffmpeg_bin", return_value="ffmpeg")
    def test_emissor_sintetico(self, _):
        cmd=streaming.comando_emissor("127.0.0.1","5000")
        self.assertIn("testsrc2=size=854x480:rate=15",cmd)
        self.assertIn("libx264",cmd); self.assertIn("aac",cmd)
        self.assertEqual(cmd.count("-re"),1,"Somente o vídeo sintético deve ser limitado em tempo real")
        self.assertIn("sine=frequency=440:sample_rate=48000,volume=0.8",cmd)

    @patch("streaming.shutil.which", return_value="ffplay")
    def test_receptor(self, _):
        cmd=streaming.comando_receptor("5000")
        self.assertIn("udp://0.0.0.0:5000?fifo_size=1000000&overrun_nonfatal=1",cmd)
        self.assertIn("-volume",cmd); self.assertIn("30",cmd)
        self.assertNotIn("-probesize",cmd); self.assertNotIn("-analyzeduration",cmd)

    def test_transporte_udp_sintetico_localhost(self):
        """Confirma datagramas TS reais; não prova reprodução nem sincronismo."""
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.bind(("127.0.0.1", 0)); sock.settimeout(.3)
            port=sock.getsockname()[1]
            cmd=streaming.comando_emissor("127.0.0.1",str(port),"sintetica","480p",15,500)
            output=cmd.index("-f",cmd.index("-c:a")); cmd[output:output]=["-t","1.5"]
            proc=subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True)
            packets=[]; deadline=time.monotonic()+4
            try:
                while time.monotonic()<deadline:
                    try: data,_=sock.recvfrom(65536); packets.append(data)
                    except socket.timeout:
                        if proc.poll() is not None: break
                _,err=proc.communicate(timeout=2)
            except Exception:
                proc.kill(); proc.communicate(); raise
            self.assertEqual(proc.returncode,0,err)
            self.assertTrue(packets,"Nenhum datagrama UDP foi recebido")
            self.assertEqual(packets[0][0],0x47,"Pacote não começa com sync byte MPEG-TS")

if __name__=="__main__": unittest.main()
