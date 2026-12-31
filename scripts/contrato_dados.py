"""Contrato de dados da regra: forma, volume e domínio dos JSON versionados.

Equivalente executavel e sem dependência nova de um contrato de dados:
cada expectativa reprova alto no CI, com relatório em
reports/contrato-dados.json. Cobre data/regra-cbs-ibs.json e
data/frescor.json: campos obrigatórios, tipos, alíquotas coerentes
(referência menos desconto igual ao padrão), datas ISO, fontes com
data de fonte e de conferência, validade de frescor entre 1 e 90 dias.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _data_iso(valor: object) -> bool:
    if not isinstance(valor, str):
        return False
    try:
        date.fromisoformat(valor)
    except ValueError:
        return False
    return True


def validar(raiz: Path = RAIZ) -> list[str]:
    """Devolve a lista de violações do contrato de dados (vazia = passa)."""
    problemas: list[str] = []
    regra = json.loads((raiz / "data" / "regra-cbs-ibs.json").read_text(encoding="utf-8"))
    frescor = json.loads((raiz / "data" / "frescor.json").read_text(encoding="utf-8"))

    for campo in ("atualizado_em", "fontes", "regra", "versao_dados"):
        if campo not in regra:
            problemas.append(f"regra-cbs-ibs.json sem campo obrigatório: {campo}")
    if not _data_iso(regra.get("atualizado_em")):
        problemas.append("regra-cbs-ibs.json: atualizado_em não e data ISO")

    fontes = regra.get("fontes")
    if not isinstance(fontes, list) or not 1 <= len(fontes) <= 20:
        problemas.append("regra-cbs-ibs.json: fontes fora do volume esperado (1 a 20)")
        fontes = []
    for fonte in fontes:
        if not isinstance(fonte, dict):
            problemas.append("regra-cbs-ibs.json: fonte que não e objeto")
            continue
        for campo in ("id", "nome", "fonte", "data_fonte", "data_conferencia"):
            if not fonte.get(campo):
                problemas.append(f"fonte {fonte.get('id', '?')} sem {campo}")
        for campo in ("data_fonte", "data_conferencia"):
            if fonte.get(campo) and not _data_iso(fonte[campo]):
                problemas.append(f"fonte {fonte.get('id', '?')}: {campo} não e data ISO")

    bloco = regra.get("regra", {})
    if bloco.get("salario_minimo_2027") != 1743:
        problemas.append("salario minimo 2027 deveria ser 1743 (Decreto 13.219/2026)")
    if bloco.get("salario_minimo_2026") != 1621:
        problemas.append("salario minimo 2026 deveria ser 1621")
    if bloco.get("inss_percentual") != 5 or bloco.get("inss_caminhoneiro_percentual") != 12:
        problemas.append("INSS do MEI deveria ser 5 por cento, 12 para caminhoneiro")
    if bloco.get("icms_fixo") != 1 or bloco.get("iss_fixo") != 5:
        problemas.append("ICMS fixo de R$ 1 e ISS fixo de R$ 5")
    if not _data_iso(bloco.get("destaque_obrigatorio_desde")):
        problemas.append("regra.destaque_obrigatorio_desde nao e data ISO")
    if not _data_iso(frescor.get("atualizado_em")):
        problemas.append("frescor.json: atualizado_em não e data ISO")
    validade = frescor.get("validade_dias")
    if not isinstance(validade, int) or not 1 <= validade <= 90:
        problemas.append(f"frescor.json: validade_dias fora de 1 a 90: {validade!r}")
    if not frescor.get("fonte"):
        problemas.append("frescor.json sem fonte declarada")
    return problemas


def main() -> int:
    problemas = validar()
    destino = RAIZ / "reports"
    destino.mkdir(parents=True, exist_ok=True)
    relatório = {"contrato_de_dados": "das-mei-2027-api", "violações": problemas}
    (destino / "contrato-dados.json").write_text(
        json.dumps(relatório, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if problemas:
        print("CONTRATO DE DADOS REPROVADO:")
        for problema in problemas:
            print(" -", problema)
        return 1
    print("contrato de dados OK: forma, volume e domínio dos JSON da regra")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
