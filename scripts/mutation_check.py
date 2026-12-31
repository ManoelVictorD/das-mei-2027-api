"""Mutacao dirigida: cada mutante precisa quebrar a bateria de expectativas."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BATERIA = """
import sys
sys.path.insert(0, sys.argv[1])
from das_mei_2027_api.core.aliquota import consultar, entrada_de_dict
base = {"regime": "comercio", "documento": "das_mensal", "operacao": "sem_adicional",
        "data_emissao": "2027-01-15"}
r = consultar(entrada_de_dict(base))
assert r["total_centavos"] == 8815, r
assert r["inss_centavos"] == 8715, r
assert r["icms_centavos"] == 100, r
assert r["vencimento"] == "2027-02-22", r
serv = consultar(entrada_de_dict({**base, "regime": "servicos"}))
assert serv["total_centavos"] == 9215, serv
cam = consultar(entrada_de_dict({**base, "regime": "caminhoneiro"}))
assert cam["inss_centavos"] == 20916, cam
antigo = consultar(entrada_de_dict({**base, "data_emissao": "2026-12-15"}))
assert antigo["total_centavos"] == 8205, antigo
print("bateria OK")
"""


def rodar_bateria(src: Path) -> bool:
    processo = subprocess.run(
        [sys.executable, "-c", BATERIA, str(src)],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    return processo.returncode == 0


def main() -> int:
    config = json.loads((RAIZ / "mutation.config.json").read_text(encoding="utf-8"))
    if not rodar_bateria(RAIZ / "src"):
        print("bateria falha no código original: mutação sem sentido")
        return 1
    mortos = 0
    for mutante in config["mutantes"]:
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp)
            shutil.copytree(RAIZ / "src", destino / "src")
            shutil.copytree(RAIZ / "data", destino / "data")
            arquivo = destino / mutante["arquivo"]
            texto = arquivo.read_text(encoding="utf-8")
            if mutante["de"] not in texto:
                print(f"mutante {mutante['nome']}: alvo não encontrado")
                return 1
            arquivo.write_text(texto.replace(mutante["de"], mutante["para"], 1), encoding="utf-8")
            if rodar_bateria(destino / "src"):
                print(f"mutante SOBREVIVEU: {mutante['nome']}")
            else:
                mortos += 1
                print(f"mutante morto: {mutante['nome']}")
    total = len(config["mutantes"])
    placar = round(100 * mortos / total)
    print(f"mutação: {mortos}/{total} mortos, placar {placar}, break {config['break']}")
    return 0 if placar >= config["break"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
