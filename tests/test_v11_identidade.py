import pytest

from pedagogia import memoria


def test_entidade_mesmo_nome_nao_duplica():
    a = memoria.anotar("entidade", "Pedro", "pessoa")
    b = memoria.anotar("entidade", "  pedro ")
    c = memoria.anotar("entidade", "PÉDRO")
    assert a["criado"] is True
    assert a["id"] == b["id"] == c["id"]
    assert b["criado"] is False and c["criado"] is False
    assert memoria.resumo()["nos"] == 1


def test_entidade_de_nome_diferente_continua_diferente():
    memoria.anotar("entidade", "Pedro")
    memoria.anotar("entidade", "Pedro Bender")
    assert memoria.resumo()["nos"] == 2


def test_fato_igual_ainda_pode_ser_dois_nos():
    a = memoria.anotar("conhecimento", "Pedro prefere site quadrado")
    b = memoria.anotar("conhecimento", "Pedro prefere site quadrado")
    assert a["id"] != b["id"]


def test_fundir_move_arestas_e_guarda_apelido():
    pedro = memoria.anotar("entidade", "Pedro")
    bender = memoria.anotar("entidade", "Pedro Bender")
    n1 = memoria.anotar("conhecimento", "Gosta de site quadrado")
    n2 = memoria.anotar("conhecimento", "Trabalha no PedagogIA")
    memoria.ligar(n1["id"], pedro["id"], "sobre", "preferência")
    memoria.ligar(n2["id"], bender["id"], "sobre", "projeto")

    r = memoria.fundir(pedro["id"], bender["id"])

    assert r["movidas"] == 1
    assert r["conflitos"] == 0
    assert memoria.ler(pedro["id"]) and len(memoria.ler(pedro["id"])["entrando"]) == 2
    assert memoria.ler(bender["id"]) is None
    assert memoria.buscar("Bender")


def test_fundir_aproveita_porque_da_aresta_repetida():
    pedro = memoria.anotar("entidade", "Pedro")
    bender = memoria.anotar("entidade", "Pedro Bender")
    projeto = memoria.anotar("entidade", "PedagogIA")
    memoria.ligar(pedro["id"], projeto["id"], "sobre", "")
    memoria.ligar(bender["id"], projeto["id"], "sobre", "pessoa do projeto")

    r = memoria.fundir(pedro["id"], bender["id"])

    assert r["conflitos"] == 1
    entrando = memoria.ler(projeto["id"])["entrando"]
    assert len(entrando) == 1
    assert entrando[0]["porque"] == "pessoa do projeto"


def test_fundir_exige_nos_existentes_e_diferentes():
    pedro = memoria.anotar("entidade", "Pedro")
    with pytest.raises(ValueError):
        memoria.fundir(pedro["id"], "naoexiste")
    with pytest.raises(ValueError):
        memoria.fundir(pedro["id"], pedro["id"])