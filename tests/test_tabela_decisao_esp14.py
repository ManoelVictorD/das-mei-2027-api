from datetime import date

from das_mei_2027_api.core.aliquota import Entrada, consultar


def test_tabela_atividades_2027():
    esperado = {"comercio": 8815, "industria": 8815, "servicos": 9215, "comercio_servicos": 9315}
    for atividade, total in esperado.items():
        r = consultar(Entrada(atividade, "das_mensal", "sem_adicional", date(2027, 1, 15)))
        assert r["total_centavos"] == total


def test_caminhoneiro_2027():
    r = consultar(Entrada("caminhoneiro", "das_mensal", "sem_adicional", date(2027, 1, 15)))
    assert r["inss_centavos"] == 20916 and any("caminhoneiro" in a for a in r["avisos"])
