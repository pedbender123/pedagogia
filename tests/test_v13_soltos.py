from pedagogia import memoria


def test_saude_conta_soltos_e_duplicatas():
    memoria.anotar("entidade", "PedagogIA")
    memoria.anotar("conhecimento", "Reunião com cliente")
    memoria.anotar("conhecimento", "Outra reunião")
    memoria.anotar("conhecimento", "Fato repetido")
    memoria.anotar("conhecimento", "Fato repetido")

    s = memoria.saude()

    assert s["nos"] == 5
    assert s["arestas"] == 0
    assert s["soltos"] == 5
    assert any(g["quantos"] == 2 for g in s["duplicatas"])


def test_saude_cai_quando_liga():
    a = memoria.anotar("conhecimento", "A")
    b = memoria.anotar("conhecimento", "B")
    assert memoria.saude()["soltos"] == 2
    memoria.ligar(a["id"], b["id"], "sobre")
    assert memoria.saude()["soltos"] == 0


def test_consolidar_liga_por_mencao():
    projeto = memoria.anotar("entidade", "PedagogIA")
    nota = memoria.anotar("acontecimento", "Reunião do PedagogIA com cliente")
    solta = memoria.anotar("acontecimento", "Almoço com cliente")

    r = memoria.consolidar()

    assert r["ligados"] == 1
    assert r["restantes"] == 1  # o almoço segue sem aresta
    saida = memoria.ler(nota["id"])["saindo"]
    assert len(saida) == 1 and saida[0]["id"] == projeto["id"]
    assert memoria.ler(solta["id"])["saindo"] == []


def test_consolidar_nao_liga_palavra_dentro_de_outra():
    memoria.anotar("entidade", "IA")
    memoria.anotar("acontecimento", "PedagogIA é o projeto")
    assert memoria.consolidar()["ligados"] == 0


def test_consolidar_escolhe_o_nome_mais_especifico():
    memoria.anotar("entidade", "Pedro")
    bender = memoria.anotar("entidade", "Pedro Bender")
    nota = memoria.anotar("acontecimento", "Pedro Bender revisou o texto")

    r = memoria.consolidar()

    assert r["ligados"] == 1
    saida = memoria.ler(nota["id"])["saindo"]
    assert len(saida) == 1 and saida[0]["id"] == bender["id"]


def test_consolidar_nao_duplica_na_segunda_vez():
    memoria.anotar("entidade", "PedagogIA")
    nota = memoria.anotar("acontecimento", "Reunião do PedagogIA")

    assert memoria.consolidar()["ligados"] == 1
    assert memoria.consolidar()["ligados"] == 0
    assert len(memoria.ler(nota["id"])["saindo"]) == 1


def test_consolidar_respeita_limite():
    memoria.anotar("entidade", "PedagogIA")
    for i in range(3):
        memoria.anotar("acontecimento", f"Reunião do PedagogIA {i}")

    r = memoria.consolidar(limite=2)

    assert r["ligados"] == 2
    assert r["restantes"] == 1  # a terceira nota segue solta


def test_resumo_mostra_soltos():
    memoria.anotar("conhecimento", "Solto")
    assert memoria.resumo()["soltos"] == 1