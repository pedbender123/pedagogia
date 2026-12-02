import sqlite3

from pedagogia import memoria


def test_busca_de_duas_letras_nao_devolve_substring():
    alvo = memoria.anotar("conhecimento", "A IA aprende com memória")
    memoria.anotar("conhecimento", "A memória guarda reuniões")
    memoria.anotar("conhecimento", "PedagogIA é o projeto")

    assert [n["id"] for n in memoria.buscar("IA")] == [alvo["id"]]
    assert [n["id"] for n in memoria.buscar("ia")] == [alvo["id"]]


def test_busca_de_duas_letras_acha_o_token():
    alvo = memoria.anotar("conhecimento", "Versão v1 do grafo")
    memoria.anotar("conhecimento", "Outra anotação")
    assert [n["id"] for n in memoria.buscar("v1")] == [alvo["id"]]


def test_busca_curta_dobra_acento():
    alvo = memoria.anotar("conhecimento", "Pé de meia")
    memoria.anotar("conhecimento", "Outra coisa")
    assert [n["id"] for n in memoria.buscar("pé")] == [alvo["id"]]


def test_busca_curta_inexistente_devolve_nada():
    memoria.anotar("conhecimento", "A memória guarda reuniões")
    assert memoria.buscar("zz") == []


def test_busca_longa_continua_por_trigrama():
    alvo = memoria.anotar("conhecimento", "O código usa três camadas")
    assert [n["id"] for n in memoria.buscar("codigo")] == [alvo["id"]]


def test_pergunta_com_palavra_curta():
    alvo = memoria.anotar("conhecimento", "IA no projeto PedagogIA")
    memoria.anotar("conhecimento", "O projeto usa memória")
    ids = [n["id"] for n in memoria.buscar("IA projeto")]
    assert alvo["id"] in ids


def test_migracao_preenche_indice_de_palavra():
    alvo = memoria.anotar("conhecimento", "A IA aprende")
    caminho = memoria._db_path()

    conn = sqlite3.connect(caminho)
    conn.execute("DROP TABLE busca_palavra")
    conn.commit()
    conn.close()
    memoria._iniciados.clear()

    assert [n["id"] for n in memoria.buscar("IA")] == [alvo["id"]]