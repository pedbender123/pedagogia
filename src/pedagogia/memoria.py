"""O núcleo da memória do PedagogIA.

Uma memória para agentes de IA que guarda **uma afirmação por nó**, liga os nós
pelo **porquê** e trata o tamanho do nó como decisão de arquitetura — não como
estilo de escrita. O resto (recuperação, inferência, consolidação) se constrói
em cima disso.

As quatro decisões que moldam este arquivo:

1. **Nó pequeno é requisito.** Um bloco que junta "aconteceu + decidiu +
   pesquisou + aprendeu" parece econômico até o dia em que outro episódio ensina
   mais sobre a mesma coisa. Aí não há onde encaixar: nasce um segundo bloco que
   repete metade do primeiro. Por isso o teto é verificado na escrita e recusa —
   não corta em silêncio, porque o corte perde justamente a conclusão.
2. **A aresta carrega o porquê.** A resposta a "por que decidimos isso" mora na
   ligação, não no nó. `complementa` é a aresta mais importante: é ela que faz
   dois acontecimentos desaguarem no mesmo conhecimento.
3. **`quando` é quando aconteceu**, não quando foi gravado. É o eixo da linha do
   tempo e o que responde "o que eu estava fazendo em setembro".
4. **Esquecer é função.** Extração inventa. Sem um jeito de apagar, uma
   afirmação errada vira folclore com aparência de fato.

A v1.0 é de propósito o degrau mais baixo: SQLite, trigrama, sem embeddings.
Cada peculiaridade que falta entra numa versão — e num vídeo.
"""

from __future__ import annotations

import os
import re
import sqlite3
import time
import unicodedata
import uuid
from pathlib import Path
from typing import Optional

__version__ = "1.3.0"

MAX_TITULO = 90
MAX_CORPO = 600

TIPOS_NO = ("acontecimento", "conhecimento", "habilidade", "entidade")

TIPOS_ARESTA = ("gerou", "complementa", "contradiz", "sobre", "precisa", "alimenta")

_ESQUEMA = """
CREATE TABLE IF NOT EXISTS no (
  id         TEXT PRIMARY KEY,
  tipo       TEXT NOT NULL,
  titulo     TEXT NOT NULL,
  corpo      TEXT NOT NULL DEFAULT '',
  quando     REAL NOT NULL,
  criado_em  REAL NOT NULL,
  origem     TEXT NOT NULL DEFAULT '',
  autor      TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS ix_no_quando ON no(quando DESC);
CREATE INDEX IF NOT EXISTS ix_no_tipo   ON no(tipo, quando DESC);

CREATE TABLE IF NOT EXISTS aresta (
  id     INTEGER PRIMARY KEY AUTOINCREMENT,
  de     TEXT NOT NULL,
  para   TEXT NOT NULL,
  tipo   TEXT NOT NULL,
  quando REAL NOT NULL,
  porque TEXT NOT NULL DEFAULT '',
  UNIQUE(de, para, tipo)
);
CREATE INDEX IF NOT EXISTS ix_aresta_de   ON aresta(de);
CREATE INDEX IF NOT EXISTS ix_aresta_para ON aresta(para);
"""

_ESQUEMA_BUSCA = """
CREATE VIRTUAL TABLE IF NOT EXISTS busca
  USING fts5(id UNINDEXED, texto, tokenize='trigram');
CREATE VIRTUAL TABLE IF NOT EXISTS busca_palavra
  USING fts5(id UNINDEXED, texto, tokenize='unicode61 remove_diacritics 2');
"""

_iniciados: set[str] = set()


class NoGrande(ValueError):
    """O nó não cabe no padrão compacto — e isso é resposta, não acidente."""


def _db_path() -> Path:
    escolhido = os.environ.get("PEDAGOGIA_DB", "").strip()
    p = Path(escolhido).expanduser() if escolhido else Path.home() / ".pedagogia" / "memoria.db"
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def conectar() -> sqlite3.Connection:
    p = _db_path()
    conn = sqlite3.connect(str(p), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    chave = str(p)
    if chave not in _iniciados:
        conn.executescript(_ESQUEMA)
        try:
            conn.executescript(_ESQUEMA_BUSCA)
            # Grafo antigo não tem o índice de palavra: reconstrói quando as
            # contagens divergem (a criação nova já escreve nos dois).
            n_busca = conn.execute("SELECT COUNT(*) FROM busca").fetchone()[0]
            n_palavra = conn.execute("SELECT COUNT(*) FROM busca_palavra").fetchone()[0]
            if n_busca != n_palavra:
                conn.execute("DELETE FROM busca_palavra")
                conn.execute("INSERT INTO busca_palavra (id, texto) "
                             "SELECT id, texto FROM busca")
        except sqlite3.OperationalError:
            pass  # SQLite sem FTS5: a busca cai para LIKE e continua funcionando
        conn.commit()
        _iniciados.add(chave)
    return conn


def _agora() -> float:
    return time.time()


def _cortar(texto: str, teto: int) -> str:
    return re.sub(r"\s+", " ", str(texto or "")).strip()[:teto]


def _dobrar(texto: str) -> str:
    """Minúsculas e sem acento.

    Medido no Petrus: "código" achava 4 nós; "codigo" achava zero. O tokenizador
    de trigrama ignora maiúscula, mas não dobra acento — e as pessoas escrevem
    sem acento o tempo todo. Memória que só responde a quem digita o til parece
    vazia.
    """
    return "".join(c for c in unicodedata.normalize("NFD", str(texto).lower())
                   if unicodedata.category(c) != "Mn")


def _indexar(conn: sqlite3.Connection, no_id: str, texto: str) -> None:
    dobrado = _dobrar(texto)
    for tabela in ("busca", "busca_palavra"):
        try:
            conn.execute(f"DELETE FROM {tabela} WHERE id=?", (no_id,))
            conn.execute(f"INSERT INTO {tabela} (id, texto) VALUES (?,?)",
                         (no_id, dobrado))
        except sqlite3.OperationalError:
            pass


def _esquecer_indice(conn: sqlite3.Connection, no_id: str) -> None:
    for tabela in ("busca", "busca_palavra"):
        try:
            conn.execute(f"DELETE FROM {tabela} WHERE id=?", (no_id,))
        except sqlite3.OperationalError:
            pass


def _chave(texto: str) -> str:
    """Identidade canônica: minúscula, sem acento, espaço colapsado.

    "Pedro", "pedro" e "PÉDRO" são a mesma entidade. O grafo não adivinha
    apelidos ("Pedro Bender") — para isso existe `fundir`.
    """
    return re.sub(r"\s+", " ", _dobrar(texto)).strip()


def _entidade_existente(conn: sqlite3.Connection, chave: str) -> Optional[dict]:
    for r in conn.execute("SELECT * FROM no WHERE tipo='entidade'"):
        if _chave(r["titulo"]) == chave:
            return dict(r)
    return None


# ── Escrita ──────────────────────────────────────────────────────────────────

def anotar(tipo: str, titulo: str, corpo: str = "", *, quando: Optional[float] = None,
           origem: str = "", autor: str = "agente", estrito: bool = True) -> dict:
    """Grava UM nó. Se a frase precisa de "e" para ser descrita, são dois nós."""
    tipo = str(tipo or "").strip().lower()
    if tipo not in TIPOS_NO:
        raise ValueError(f"tipo desconhecido: {tipo!r}. Use um de {', '.join(TIPOS_NO)}.")

    t = re.sub(r"\s+", " ", str(titulo or "")).strip()
    c = str(corpo or "").strip()
    if not t:
        raise ValueError("Todo nó precisa de título — é o que a busca lê.")
    if estrito and len(t) > MAX_TITULO:
        raise NoGrande(f"O título tem {len(t)} caracteres e o teto é {MAX_TITULO}. "
                       "Encurte, ou o resto vai no corpo.")
    if estrito and len(c) > MAX_CORPO:
        raise NoGrande(f"O corpo tem {len(c)} caracteres e o teto é {MAX_CORPO}. "
                       "Isto quase sempre quer dizer que são vários nós num só — divida.")

    conn = conectar()
    conn.execute("BEGIN IMMEDIATE")
    if tipo == "entidade":
        existente = _entidade_existente(conn, _chave(t))
        if existente:
            conn.close()
            existente["criado"] = False
            return existente

    no = {
        "id": uuid.uuid4().hex[:12],
        "tipo": tipo,
        "titulo": _cortar(t, MAX_TITULO),
        "corpo": c[:MAX_CORPO],
        "quando": float(quando if quando is not None else _agora()),
        "criado_em": _agora(),
        "origem": str(origem or "")[:300],
        "autor": str(autor or "")[:40],
    }
    conn.execute(
        "INSERT INTO no (id,tipo,titulo,corpo,quando,criado_em,origem,autor) "
        "VALUES (:id,:tipo,:titulo,:corpo,:quando,:criado_em,:origem,:autor)", no)
    _indexar(conn, no["id"], f"{no['titulo']} {no['corpo']}")
    conn.commit()
    conn.close()
    no["criado"] = True
    return no


def ligar(de: str, para: str, tipo: str, porque: str = "") -> dict:
    """Liga dois nós. É esta chamada que faz da memória um grafo."""
    tipo = str(tipo or "").strip().lower()
    if tipo not in TIPOS_ARESTA:
        raise ValueError(f"aresta desconhecida: {tipo!r}. Use {', '.join(TIPOS_ARESTA)}.")
    conn = conectar()
    for lado, quem in (("de", de), ("para", para)):
        if not conn.execute("SELECT 1 FROM no WHERE id=?", (quem,)).fetchone():
            conn.close()
            raise ValueError(f"o nó {lado}={quem!r} não existe no grafo")
    conn.execute(
        "INSERT INTO aresta (de,para,tipo,quando,porque) VALUES (?,?,?,?,?) "
        "ON CONFLICT(de,para,tipo) DO UPDATE SET porque=excluded.porque",
        (de, para, tipo, _agora(), str(porque or "")[:300]))
    conn.commit()
    conn.close()
    return {"de": de, "para": para, "tipo": tipo}


def esquecer(no_id: str) -> bool:
    """Apaga o nó e o que o prende. Extração inventa; poder tirar evita folclore."""
    conn = conectar()
    n = conn.execute("DELETE FROM no WHERE id=?", (no_id,)).rowcount
    conn.execute("DELETE FROM aresta WHERE de=? OR para=?", (no_id, no_id))
    _esquecer_indice(conn, no_id)
    conn.commit()
    conn.close()
    return n > 0


def _mover_aresta(conn: sqlite3.Connection, de: str, para: str, tipo: str,
                  quando: float, porque: str) -> str:
    if de == para:
        return "laco"
    existente = conn.execute(
        "SELECT porque FROM aresta WHERE de=? AND para=? AND tipo=?",
        (de, para, tipo)).fetchone()
    if existente:
        if not existente["porque"] and porque:
            conn.execute(
                "UPDATE aresta SET porque=? WHERE de=? AND para=? AND tipo=?",
                (porque, de, para, tipo))
        return "conflito"
    conn.execute(
        "INSERT INTO aresta (de,para,tipo,quando,porque) VALUES (?,?,?,?,?)",
        (de, para, tipo, quando, porque))
    return "movida"


def fundir(fica: str, sai: str) -> dict:
    """Funde dois nós: as arestas do que sai passam para o que fica.

    A escrita nova já não cria entidade repetida, mas o grafo antigo pode ter
    duplicatas. `fundir` move as ligações, guarda o título do que saiu como
    apelido no corpo (para a busca continuar achando) e apaga o nó.
    """
    if fica == sai:
        raise ValueError("fundir exige dois nós diferentes.")
    conn = conectar()
    for quem in (fica, sai):
        if not conn.execute("SELECT 1 FROM no WHERE id=?", (quem,)).fetchone():
            conn.close()
            raise ValueError(f"o nó {quem!r} não existe no grafo")

    contagem = {"movidas": 0, "conflitos": 0, "lacos": 0}
    for r in conn.execute(
        "SELECT de,para,tipo,quando,porque FROM aresta WHERE de=? OR para=?",
        (sai, sai)).fetchall():
        de = fica if r["de"] == sai else r["de"]
        para = fica if r["para"] == sai else r["para"]
        estado = _mover_aresta(conn, de, para, r["tipo"], r["quando"], r["porque"])
        contagem["movidas" if estado == "movida" else
                 "conflitos" if estado == "conflito" else "lacos"] += 1

    alvo = conn.execute("SELECT titulo, corpo FROM no WHERE id=?", (fica,)).fetchone()
    origem = conn.execute("SELECT titulo FROM no WHERE id=?", (sai,)).fetchone()
    if _chave(origem["titulo"]) not in _chave(f"{alvo['titulo']} {alvo['corpo']}"):
        corpo = (alvo["corpo"] + f" · também: {origem['titulo']}").strip(" ·")[:MAX_CORPO]
        conn.execute("UPDATE no SET corpo=? WHERE id=?", (corpo, fica))
        _indexar(conn, fica, f"{alvo['titulo']} {corpo}")

    conn.execute("DELETE FROM aresta WHERE de=? OR para=?", (sai, sai))
    conn.execute("DELETE FROM no WHERE id=?", (sai,))
    _esquecer_indice(conn, sai)
    conn.commit()
    conn.close()
    return {"fica": fica, "sai": sai, **contagem}


# ── Leitura ──────────────────────────────────────────────────────────────────

def _linhas(rows) -> list[dict]:
    return [dict(r) for r in rows]


def linha_do_tempo(de: Optional[float] = None, ate: Optional[float] = None,
                   tipo: str = "", limite: int = 100) -> list[dict]:
    """O que aconteceu, do mais recente para o mais antigo."""
    onde, args = ["1=1"], []
    if de:
        onde.append("quando >= ?"); args.append(float(de))
    if ate:
        onde.append("quando <= ?"); args.append(float(ate))
    if tipo:
        onde.append("tipo = ?"); args.append(tipo)
    conn = conectar()
    r = conn.execute(
        f"SELECT * FROM no WHERE {' AND '.join(onde)} ORDER BY quando DESC LIMIT ?",
        (*args, int(limite))).fetchall()
    conn.close()
    return _linhas(r)


def _match(conn: sqlite3.Connection, pedaco: str) -> list[str]:
    # Trigrama para 3+ letras (substring). Para 2 letras, o trigrama não indexa:
    # o índice de palavras casa o token, sem trazer "memória" para "IA".
    tabela = "busca" if len(pedaco) >= 3 else "busca_palavra"
    aspas = '"' + pedaco.replace('"', '""') + '"'
    return [r["id"] for r in conn.execute(
        f"SELECT id FROM {tabela} WHERE {tabela} MATCH ?", (aspas,))]


def buscar(termo: str, limite: int = 40) -> list[dict]:
    """Busca tolerante: sem acento acha com acento, e pergunta em linguagem
    natural acha — a frase inteira é tentada primeiro; não achando, cada palavra
    de 3 letras ou mais conta ponto, e nó que bate mais palavras sobe.
    """
    termo = str(termo or "").strip()
    if not termo:
        return []
    conn = conectar()
    achados: list[dict] = []
    usou_indice = False
    try:
        dobrado = _dobrar(termo)
        ids = _match(conn, dobrado)
        usou_indice = True
        pontos: dict[str, int] = {i: 99 for i in ids}  # frase inteira: o topo

        if len(pontos) < limite:
            total = conn.execute("SELECT COUNT(*) n FROM no").fetchone()["n"]
            # Palavra que aparece em boa parte do grafo não distingue nada — e
            # numa pergunta em português metade das palavras é assim ("dos",
            # "com", "que"). O próprio grafo decide: bateu em mais de 1/3, é ruído.
            ruido = max(3, total // 3)
            palavras = {p for p in re.split(r"[^0-9a-z._/-]+", dobrado) if len(p) >= 2}
            for p in palavras:
                achou = _match(conn, p)
                if len(achou) > ruido:
                    continue
                for i in achou:
                    pontos[i] = pontos.get(i, 0) + 1

        ordem = sorted(pontos, key=lambda i: -pontos[i])[:int(limite)]
        if ordem:
            marcas = {i: k for k, i in enumerate(ordem)}
            r = conn.execute(
                f"SELECT * FROM no WHERE id IN ({','.join('?' * len(ordem))})", ordem)
            achados = sorted(_linhas(r), key=lambda n: marcas[n["id"]])
    except sqlite3.OperationalError:
        pass
    if not achados and not usou_indice:
        alvo = f"%{termo}%"
        achados = _linhas(conn.execute(
            "SELECT * FROM no WHERE titulo LIKE ? OR corpo LIKE ? "
            "ORDER BY quando DESC LIMIT ?", (alvo, alvo, int(limite))).fetchall())
    conn.close()
    return achados


def ler(no_id: str) -> Optional[dict]:
    """O nó com os vizinhos. É o que responde "por que decidimos isso" — a
    resposta mora na aresta, não no nó."""
    conn = conectar()
    r = conn.execute("SELECT * FROM no WHERE id=?", (no_id,)).fetchone()
    if not r:
        conn.close()
        return None
    no = dict(r)
    saindo = conn.execute(
        "SELECT a.tipo, a.porque, n.id, n.titulo, n.tipo AS no_tipo, n.quando "
        "FROM aresta a JOIN no n ON n.id=a.para WHERE a.de=?", (no_id,)).fetchall()
    entrando = conn.execute(
        "SELECT a.tipo, a.porque, n.id, n.titulo, n.tipo AS no_tipo, n.quando "
        "FROM aresta a JOIN no n ON n.id=a.de WHERE a.para=?", (no_id,)).fetchall()
    conn.close()
    no["saindo"] = _linhas(saindo)
    no["entrando"] = _linhas(entrando)
    no["sustentado_por"] = sum(
        1 for e in no["entrando"] if e["tipo"] in ("gerou", "complementa"))
    return no


def _contar_soltos(conn: sqlite3.Connection) -> int:
    return conn.execute(
        "SELECT COUNT(*) n FROM no WHERE id NOT IN (SELECT de FROM aresta) "
        "AND id NOT IN (SELECT para FROM aresta)").fetchone()["n"]


def saude() -> dict:
    """O grafo está saudável? Nós soltos, duplicatas e tamanho.

    A v1.0 não mostrava isso: 70% do grafo podia estar solto e o resumo dizia
    apenas "69 nós, 16 arestas".
    """
    conn = conectar()
    total = conn.execute("SELECT COUNT(*) n FROM no").fetchone()["n"]
    arestas = conn.execute("SELECT COUNT(*) n FROM aresta").fetchone()["n"]
    soltos = _contar_soltos(conn)
    grupos: dict[tuple[str, str], list[dict]] = {}
    for r in conn.execute("SELECT id, tipo, titulo FROM no ORDER BY quando"):
        grupos.setdefault((r["tipo"], _chave(r["titulo"])), []).append(dict(r))
    conn.close()
    duplicatas = [
        {
            "tipo": tipo,
            "chave": chave,
            "quantos": len(itens),
            "ids": [i["id"] for i in itens],
            "titulos": [i["titulo"] for i in itens],
        }
        for (tipo, chave), itens in grupos.items() if len(itens) > 1
    ]
    duplicatas.sort(key=lambda g: -g["quantos"])
    return {"nos": total, "arestas": arestas, "soltos": soltos,
            "duplicatas": duplicatas}


def consolidar(limite: int = 0) -> dict:
    """Liga nós soltos a entidades que o texto menciona explicitamente.

    Não inventa vínculo: só liga quando o título da entidade aparece como
    palavra ou frase no nó. Se dois nomes casam, vence o mais específico
    ("Pedro Bender" em vez de "Pedro"). `limite` = máximo de ligações; 0 = todas.
    """
    conn = conectar()
    entidades = [
        (r["id"], _chave(r["titulo"]), r["titulo"])
        for r in conn.execute("SELECT id, titulo FROM no WHERE tipo='entidade'")
        if _chave(r["titulo"])
    ]
    soltos = conn.execute(
        "SELECT * FROM no WHERE id NOT IN (SELECT de FROM aresta) "
        "AND id NOT IN (SELECT para FROM aresta) ORDER BY quando").fetchall()
    ligados = []
    for n in soltos:
        if limite and len(ligados) >= int(limite):
            break
        if n["tipo"] == "entidade":
            continue
        texto = _chave(f"{n['titulo']} {n['corpo']}")
        melhor = None
        for eid, ek, etitulo in entidades:
            if len(ek) < 2:
                continue
            if re.search(r"(?<![0-9a-z])" + re.escape(ek) + r"(?![0-9a-z])", texto):
                if melhor is None or len(ek) > len(melhor[1]):
                    melhor = (eid, ek, etitulo)
        if not melhor:
            continue
        conn.execute(
            "INSERT INTO aresta (de,para,tipo,quando,porque) VALUES (?,?,?,?,?) "
            "ON CONFLICT(de,para,tipo) DO NOTHING",
            (n["id"], melhor[0], "sobre", _agora(), "menção explícita no texto"))
        ligados.append({"no": n["id"], "titulo": n["titulo"],
                        "entidade": melhor[0], "entidade_titulo": melhor[2]})
    conn.commit()
    restantes = _contar_soltos(conn)
    conn.close()
    return {"ligados": len(ligados), "restantes": restantes, "detalhes": ligados}


def resumo() -> dict:
    conn = conectar()
    por_tipo = {r["tipo"]: r["n"] for r in conn.execute(
        "SELECT tipo, COUNT(*) n FROM no GROUP BY tipo")}
    arestas = conn.execute("SELECT COUNT(*) n FROM aresta").fetchone()["n"]
    soltos = _contar_soltos(conn)
    extremos = conn.execute("SELECT MIN(quando) a, MAX(quando) b FROM no").fetchone()
    conn.close()
    return {
        "por_tipo": por_tipo,
        "nos": sum(por_tipo.values()),
        "arestas": arestas,
        "soltos": soltos,
        "primeiro": extremos["a"],
        "ultimo": extremos["b"],
        "teto_titulo": MAX_TITULO,
        "teto_corpo": MAX_CORPO,
    }