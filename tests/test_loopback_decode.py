import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).parent))
from loopback_harness import executar_ensaio


class DecodificacaoLoopbackTests(unittest.TestCase):
    def test_aac_h264_sao_decodificados_de_udp_localhost(self):
        r = executar_ensaio("480p", 15, duracao_s=1.5, bitrate_kbps=500)
        self.assertTrue(r["ok"], r["log_receptor"][-2000:])
        self.assertTrue(r["h264_identificado"])
        self.assertTrue(r["aac_identificado"])
        self.assertGreater(r["frames_video_decodificados"], 0)
        self.assertGreater(r["bytes_audio_pcm_decodificado"], 0)
        self.assertGreater(r["bytes_udp_recebidos"], 0)


if __name__ == "__main__":
    unittest.main()
