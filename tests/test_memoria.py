import time

import pytest

from pedagogia import memoria


@pytest.fixture(autouse=True)
def banco(tmp_path, monkeypatch):
    monkeypatch.setenv("PEDAGOGIA_DB", str(tmp_path / "memoria.db"))
    memoria._iniciados.clear()
    yield


def no(titulo, tipo="conhecimento", corpo="", quando=None):
    return memoria.anotar(tipo, titulo, corpo, quando=quando)


def test_uma_afirmacao_por_no_e_teto_estrito():
    with pytest.raises(memoria.NoGrande):
        memoria.anotar("conhecimento", "x" * (memoria.MAX_TITULO + 1))
    with pytest.raises(memoria.NoGrande):
        memoria.anotar("conhecimento", "ok", "y" * (memoria.MAX_CORPO + 1))
    with pytest.raises(ValueError):
        memoria.anotar("opiniao", "tipo inválido")


def test_busca_sem_acento_acha_com_acento():
    no("O código do projeto usa três camadas")
    assert memoria.buscar("codigo")


def test_busca_por_pergunta_acha_palavras():
    no("O deploy do Scaffl é feito pelo Petrus")
    no("A memória usa SQLite com trigrama")
    achados = memoria.buscar("quem faz o deploy do projeto")
    assert achados and "Scaffl" in achados[0]["titulo"]


def test_aresta_exige_nos_que_existem():
    a = no("Aconteceu algo")
    with pytest.raises(ValueError):
        memoria.ligar(a["id"], "naoexiste", "gerou")
    with pytest.raises(ValueError):
        memoria.ligar(a["id"], a["id"], "tipo_estranho")


def test_ler_traz_vizinhos_e_sustentacao():
    conhecimento = no("Memória usa aresta com proveniência")
    a1 = no("Episódio um", tipo="acontecimento")
    a2 = no("Episódio dois", tipo="acontecimento")
    memoria.ligar(a1["id"], conhecimento["id"], "gerou")
    memoria.ligar(a2["id"], conhecimento["id"], "complementa", porque="confirmou na prática")
    lido = memoria.ler(conhecimento["id"])
    assert lido["sustentado_por"] == 2
    assert {e["id"] for e in lido["entrando"]} == {a1["id"], a2["id"]}
    assert any(e["porque"] == "confirmou na prática" for e in lido["entrando"])


def test_esquecer_remove_arestas():
    a = no("Origem")
    b = no("Destino")
    memoria.ligar(a["id"], b["id"], "gerou")
    assert memoria.esquecer(a["id"])
    assert memoria.ler(b["id"])["entrando"] == []
    assert not memoria.esquecer(a["id"])


def test_linha_do_tempo_ordena_e_filtra():
    agora = time.time()
    no("Antigo", tipo="acontecimento", quando=agora - 100)
    no("Novo", tipo="acontecimento", quando=agora)
    no("Saber", tipo="conhecimento", quando=agora)
    linha = memoria.linha_do_tempo(tipo="acontecimento")
    assert [n["titulo"] for n in linha] == ["Novo", "Antigo"]


def test_resumo():
    no("Um")
    r = memoria.resumo()
    assert r["nos"] == 1
    assert r["teto_titulo"] == 90
    assert r["teto_corpo"] == 600