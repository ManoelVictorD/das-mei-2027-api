import pytest

from das_mei_2027_api.core.aliquota import ErroDeEntrada, consultar, entrada_de_dict, mudancas_desde


def consulta(**kw):
    base = {
        "regime": "comercio",
        "documento": "das_mensal",
        "operacao": "sem_adicional",
        "data_emissao": "2027-01-15",
    }
    base.update(kw)
    return consultar(entrada_de_dict(base))


def test_janeiro_2027_comercio():
    r = consulta()
    assert r["total_centavos"] == 8815 and r["total"] == "R$ 88,15"
    assert r["inss_centavos"] == 8715 and r["icms_centavos"] == 100 and r["iss_centavos"] == 0
    assert r["vencimento"] == "2027-02-22" and r["diferenca_centavos"] == 610


def test_servicos_e_comercio_servicos():
    assert consulta(regime="servicos")["total_centavos"] == 9215
    assert consulta(regime="comercio_servicos")["total_centavos"] == 9315
    assert consulta(regime="industria")["total_centavos"] == 8815


def test_caminhoneiro_e_adicional():
    r = consulta(regime="caminhoneiro")
    assert r["inss_percentual"] == 12.0 and r["inss_centavos"] == 20916
    r2 = consulta(operacao="com_adicional_cbs_ibs", data_emissao="2027-03-15")
    assert r2["total_centavos"] == 8915 and any("pendente" in a for a in r2["avisos"])


def test_competencia_2026_valor_antigo():
    r = consulta(data_emissao="2026-12-15")
    assert r["total_centavos"] == 8205 and r["vencimento"] == "2027-01-20"


def test_entrada_invalida():
    with pytest.raises(ErroDeEntrada):
        entrada_de_dict(
            {
                "regime": "x",
                "documento": "das_mensal",
                "operacao": "sem_adicional",
                "data_emissao": "2027-01-15",
            }
        )
    with pytest.raises(ErroDeEntrada):
        consulta(data_emissao="2028-01-15")
    with pytest.raises(ErroDeEntrada):
        entrada_de_dict(
            {
                "regime": "comercio",
                "documento": "das_mensal",
                "operacao": "sem_adicional",
                "data_emissao": "2027-01-15",
                "extra": 1,
            }
        )
    with pytest.raises(ErroDeEntrada):
        consulta(valor_base=True)


def test_mudancas_desde():
    assert len(mudancas_desde(None)["mudancas"]) == 3
    assert mudancas_desde("2026.12.31")["mudancas"][0]["versao_dados"] == "2027.01.01"
    with pytest.raises(ErroDeEntrada):
        mudancas_desde("ontem")
