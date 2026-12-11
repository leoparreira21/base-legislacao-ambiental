"""Roda os testes da carga do D1 (testes/carga-d1.test.mjs) dentro do unittest.

Os testes são em Node (o script de carga é JavaScript); este arquivo os põe no mesmo
`python -m unittest discover -s testes` do testar-consulta.yml.
"""
import shutil
import subprocess
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CARGA = RAIZ / "cloudflare" / "biblioteca" / "carga"


@unittest.skipUnless(shutil.which("node") and shutil.which("npm"), "Node não instalado")
class TestCargaD1(unittest.TestCase):
    def test_carga_d1(self):
        if not (CARGA / "node_modules" / "cheerio").exists():
            subprocess.run(["npm", "ci", "--prefix", str(CARGA), "--no-audit", "--no-fund"],
                           check=True, capture_output=True, text=True)
        r = subprocess.run(["node", "--test", str(RAIZ / "testes" / "carga-d1.test.mjs")],
                           capture_output=True, text=True, cwd=RAIZ)
        self.assertEqual(r.returncode, 0, r.stdout[-4000:] + r.stderr[-2000:])


if __name__ == "__main__":
    unittest.main()
