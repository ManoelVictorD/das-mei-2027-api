"""Nucleo do DAS do MEI 2027: parcelas, total, vencimento e fundamento.

Fatos conferidos em 31/12/2026: salario minimo de R$ 1.743 desde
01/01/2027 (Decreto 13.219/2026, de 23/12/2026), contra R$ 1.621 em
2026. INSS do MEI de 5 por cento do minimo (12 por cento para o MEI
caminhoneiro), ICMS fixo de R$ 1 e ISS fixo de R$ 5 conforme a
atividade. A guia da competencia de janeiro de 2027 vence em
22/02/2027 porque o dia 20 cai em sabado. Adicional fixo de R$ 1 de
CBS e IBS com inicio adiado para 01/03/2027 e pendente de
confirmacao: entra como cenario declarado, nunca como valor certo.
Nao emite guia nem substitui o PGMEI.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

VERSAO_DADOS = "2026.12.31"
SALARIO_MINIMO_2026 = Decimal("1621")
SALARIO_MINIMO_2027 = Decimal("1743")
INSS_PERCENTUAL = Decimal("5")
INSS_CAMINHONEIRO_PERCENTUAL = Decimal("12")
ICMS_FIXO = Decimal("1")
ISS_FIXO = Decimal("5")
ADICIONAL_CBS_IBS = Decimal("1")
VIGENCIA_DESDE = date(2027, 1, 1)
# Compatibilidade com o carregador de dados do modelo.
CBS_REFERENCIA_2027 = SALARIO_MINIMO_2027
CBS_PADRAO_2027 = SALARIO_MINIMO_2026
DESTAQUE_OBRIGATORIO_DESDE = VIGENCIA_DESDE

REGIMES = ("comercio", "industria", "servicos", "comercio_servicos", "caminhoneiro")
DOCUMENTOS = ("das_mensal",)
OPERACOES = ("sem_adicional", "com_adicional_cbs_ibs")
CAMPOS_ACEITOS = {"regime", "documento", "operacao", "data_emissao", "valor_base", "uf_destino"}
VALOR_BASE_MAXIMO = Decimal("999999999.99")
AVISO_FISCAL = (
    "Resposta de apoio a integracao, com recorte declarado e fonte citada. "
    "Nao substitui o PGMEI nem orientacao contabil: confira o valor final da guia antes de pagar."
)


class ErroDeEntrada(ValueError):
    """Entrada fora do contrato; a mensagem nunca ecoa o valor recebido."""


@dataclass(frozen=True)
class Entrada:
    regime: str
    documento: str
    operacao: str
    data_emissao: date
    valor_base: Decimal | None = None
    uf_destino: str | None = None


def _texto_opcao(dados, campo, opcoes):
    valor = dados.get(campo)
    if not isinstance(valor, str) or valor not in opcoes:
        raise ErroDeEntrada(f"{campo}: valor obrigatorio entre {', '.join(opcoes)}")
    return valor


def _data_emissao(dados):
    valor = dados.get("data_emissao")
    if not isinstance(valor, str):
        raise ErroDeEntrada("data_emissao: competencia ISO obrigatoria, por exemplo 2027-01-15")
    try:
        data = date.fromisoformat(valor.strip())
    except ValueError:
        raise ErroDeEntrada(
            "data_emissao: competencia ISO obrigatoria, por exemplo 2027-01-15"
        ) from None
    if not date(2026, 1, 1) <= data <= date(2027, 12, 31):
        raise ErroDeEntrada("data_emissao: competencia suportada de 2026-01 a 2027-12")
    return data


def para_decimal(valor, campo):
    if isinstance(valor, bool) or valor is None or isinstance(valor, (list, dict)):
        raise ErroDeEntrada(f"{campo}: numero obrigatorio, por exemplo 1000 ou 1000,50")
    texto = (
        str(valor).strip().replace(".", "").replace(",", ".") if isinstance(valor, str) else None
    )
    try:
        numero = Decimal(texto) if texto is not None else Decimal(str(valor))
    except Exception:
        raise ErroDeEntrada(f"{campo}: numero obrigatorio, por exemplo 1000 ou 1000,50") from None
    if not numero.is_finite() or numero <= 0 or numero > VALOR_BASE_MAXIMO:
        raise ErroDeEntrada(f"{campo}: valor positivo ate {VALOR_BASE_MAXIMO} obrigatorio")
    expoente = numero.as_tuple().exponent
    if isinstance(expoente, int) and -expoente > 2:
        raise ErroDeEntrada(f"{campo}: no maximo duas casas decimais")
    return numero


def entrada_de_dict(dados):
    if not isinstance(dados, dict):
        raise ErroDeEntrada("corpo: objeto JSON obrigatorio")
    desconhecidos = sorted(set(dados) - CAMPOS_ACEITOS)
    if desconhecidos:
        raise ErroDeEntrada(f"campos nao aceitos: {', '.join(desconhecidos)}")
    uf = dados.get("uf_destino")
    if uf is not None and (not isinstance(uf, str) or not re.fullmatch(r"[A-Z]{2}", uf)):
        raise ErroDeEntrada("uf_destino: sigla de UF com duas letras maiusculas")
    valor_base = dados.get("valor_base")
    return Entrada(
        regime=_texto_opcao(dados, "regime", REGIMES),
        documento=_texto_opcao(dados, "documento", DOCUMENTOS),
        operacao=_texto_opcao(dados, "operacao", OPERACOES),
        data_emissao=_data_emissao(dados),
        valor_base=para_decimal(valor_base, "valor_base") if valor_base is not None else None,
        uf_destino=uf,
    )


def formatar_reais(centavos):
    if centavos is None:
        return None
    sinal = "-" if centavos < 0 else ""
    inteiro, resto = divmod(abs(centavos), 100)
    return f"{sinal}R$ {inteiro:,}".replace(",", ".") + f",{resto:02d}"


def _centavos(valor: Decimal) -> int:
    return int((valor * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _vencimento(competencia: date) -> date:
    ano, mes = competencia.year, competencia.month + 1
    if mes == 13:
        ano, mes = ano + 1, 1
    dia = date(ano, mes, 20)
    while dia.weekday() >= 5:
        dia += timedelta(days=1)
    return dia


def consultar(entrada: Entrada) -> dict[str, Any]:
    comp = entrada.data_emissao
    minimo = SALARIO_MINIMO_2027 if comp >= VIGENCIA_DESDE else SALARIO_MINIMO_2026
    percentual = (
        INSS_CAMINHONEIRO_PERCENTUAL if entrada.regime == "caminhoneiro" else INSS_PERCENTUAL
    )
    inss = (minimo * percentual / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    icms = (
        ICMS_FIXO
        if entrada.regime in ("comercio", "industria", "comercio_servicos", "caminhoneiro")
        else Decimal("0")
    )
    iss = ISS_FIXO if entrada.regime in ("servicos", "comercio_servicos") else Decimal("0")
    adicional = ADICIONAL_CBS_IBS if entrada.operacao == "com_adicional_cbs_ibs" else Decimal("0")
    total = inss + icms + iss + adicional
    minimo_anterior = SALARIO_MINIMO_2026
    inss_anterior = (minimo_anterior * percentual / 100).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    total_anterior = inss_anterior + icms + iss
    venc = _vencimento(comp)
    avisos = []
    if comp < VIGENCIA_DESDE:
        avisos.append(
            (
                "Competencia de 2026: vale o salario minimo antigo de R$ 1.621. O valor novo "
                "aparece "
                "na guia de janeiro de 2027, com vencimento em fevereiro de 2027."
            )
        )
    if entrada.operacao == "com_adicional_cbs_ibs":
        avisos.append(
            (
                "Cenario com adicional fixo de R$ 1 de CBS e IBS: inicio adiado para 01/03/2027 e "
                "pendente "
                "de confirmacao definitiva. Nao pague esse adicional sem conferir no PGMEI."
            )
        )
    if entrada.regime == "caminhoneiro":
        avisos.append(
            (
                "MEI caminhoneiro: INSS de 12 por cento do salario minimo; ICMS e ISS "
                "conforme a atividade de transporte, confira no PGMEI."
            )
        )
    return {
        "atividade": entrada.regime,
        "documento": entrada.documento,
        "cenario": entrada.operacao,
        "competencia": f"{comp.year:04d}-{comp.month:02d}",
        "uf_destino": entrada.uf_destino,
        "salario_minimo_centavos": _centavos(minimo),
        "salario_minimo": formatar_reais(_centavos(minimo)),
        "inss_percentual": float(percentual),
        "inss_centavos": _centavos(inss),
        "inss": formatar_reais(_centavos(inss)),
        "icms_centavos": _centavos(icms),
        "icms": formatar_reais(_centavos(icms)),
        "iss_centavos": _centavos(iss),
        "iss": formatar_reais(_centavos(iss)),
        "adicional_cbs_ibs_centavos": _centavos(adicional),
        "adicional_cbs_ibs": formatar_reais(_centavos(adicional)),
        "total_centavos": _centavos(total),
        "total": formatar_reais(_centavos(total)),
        "total_2026_centavos": _centavos(total_anterior),
        "diferenca_centavos": _centavos(total - total_anterior),
        "vencimento": venc.isoformat(),
        "vigencia": (
            "Salario minimo de R$ 1.743 desde 01/01/2027 (Decreto 13.219/2026); competencia de "
            "janeiro de 2027 com vencimento em 22/02/2027 porque o dia 20 cai em sabado."
        ),
        "fundamento": (
            "Decreto 13.219/2026, de 23/12/2026 (salario minimo); INSS do MEI de 5 por cento do "
            "minimo, "
            "12 "
            "por "
            "cento para caminhoneiro; ICMS fixo de R$ 1 e ISS fixo de R$ 5 conforme a atividade."
        ),
        "fontes": ["decreto-13219-2026", "pgmei-simples-nacional"],
        "avisos": [*avisos, AVISO_FISCAL],
        "recorte": (
            "Atividade e cenario de adicional informados por quem chama; a API nao "
            "classifica CNAE, nao emite guia e nao acessa o PGMEI."
        ),
        "versao_dados": VERSAO_DADOS,
    }


MUDANCAS = (
    {
        "versao_dados": "2026.12.23",
        "data": "2026-12-23",
        "tipo": "salario_minimo",
        "resumo": "Decreto 13.219/2026 fixa o salario minimo de 2027 em R$ 1.743 desde 01/01/2027.",
        "fonte": "Decreto 13.219/2026, publicado em 23/12/2026",
    },
    {
        "versao_dados": "2027.01.01",
        "data": "2027-01-01",
        "tipo": "vigencia_das",
        "resumo": (
            "Competencia de janeiro de 2027 com DAS novo: comercio R$ 88,15, servicos R$ "
            "92,15, comercio e servicos R$ 93,15, sem o adicional de CBS e IBS."
        ),
        "fonte": "Decreto 13.219/2026 e regras do DAS-MEI conferidas em 31/12/2026",
    },
    {
        "versao_dados": "2027.03.01",
        "data": "2027-03-01",
        "tipo": "adicional_pendente",
        "resumo": (
            "Adicional fixo de R$ 1 de CBS e IBS com inicio adiado para "
            "01/03/2027, pendente de confirmacao definitiva."
        ),
        "fonte": "Acordo de adiamento noticiado em dezembro de 2026, conferido em 31/12/2026",
    },
)


def mudancas_desde(versao):
    if versao is not None and not re.fullmatch(r"\d{4}\.\d{2}\.\d{2}", versao):
        raise ErroDeEntrada("desde: versao no formato AAAA.MM.DD, por exemplo 2026.12.23")
    itens = [item for item in MUDANCAS if versao is None or item["versao_dados"] > versao]
    return {"desde": versao, "versao_dados_atual": VERSAO_DADOS, "mudancas": itens}
