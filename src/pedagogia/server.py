"""Servidor MCP da memória do PedagogIA (v1.3).

Fala stdio. Encaixa em Claude Desktop, Cursor, Codex ou qualquer cliente MCP:
o agente ganha uma memória que guarda o porquê e recupera o que importa.
"""

from __future__ import annotations

from datetime import datetime

from mcp.server.mcpserver import MCPServer

from pedagogia import memoria

INSTRUCOES = """Esta é a memória de longo prazo do PedagogIA.

Ela guarda UMA afirmação por nó, liga os nós pelo porquê e trata o tamanho do nó
como decisão de arquitetura. Quatro tipos de nó: acontecimento, conhecimento,
habilidade e entidade.

Como usar:
1. Antes de dizer que não sabe, chame `memoria_buscar` — de preferência com a
   pergunta inteira, não com uma palavra-chave.
2. `memoria_ler` abre o nó com os vizinhos. A resposta de "por que decidimos
   isso" quase nunca está no nó: está na aresta que chega nele.
3. Ao aprender algo durável, `memoria_anotar` com uma afirmação curta. Depois
   `memoria_ligar`. Nó solto não vira memória, vira lista.
4. Se um acontecimento novo confirma algo que já existe, ligue com
   `complementa` em vez de criar outro nó parecido.
5. Uma afirmação por nó. Se a frase precisa de "e" para ser descrita, são dois.
   Título até 90 caracteres, corpo até 600: passou, a chamada é recusada.
6. `entidade` tem identidade canônica: "Pedro", "pedro" e "PÉDRO" são o mesmo
   nó. Duplicata antiga se resolve com `memoria_fundir`.
7. Nó solto não vira memória, vira lista. `memoria_saude` mostra os soltos;
   `memoria_consolidar` liga os que mencionam uma entidade pelo nome.
"""

mcp = MCPServer("PedagogIA Memory", instructions=INSTRUCOES,
                version=memoria.__version__)


def _data(ts: float | None) -> str:
    if not ts:
        return "—"
    return datetime.fromtimestamp(float(ts)).strftime("%d/%m/%Y %H:%M")


def _iso_para_ts(valor: str) -> float | None:
    if not valor:
        return None
    return datetime.fromisoformat(valor.replace("Z", "+00:00")).timestamp()


def _fmt(n: dict, com_corpo: bool = True) -> str:
    linha = f"- `{n['id']}` [{n['tipo']}] {n['titulo']} · {_data(n['quando'])}"
    if n.get("origem"):
        linha += f" · origem: {n['origem']}"
    if com_corpo and n.get("corpo"):
        linha += f"\n    {n['corpo']}"
    return linha


@mcp.tool()
def memoria_anotar(tipo: str, titulo: str, corpo: str = "",
                   origem: str = "", quando_iso: str = "") -> str:
    """Grava UMA afirmação na memória de longo prazo.

    `tipo`: `acontecimento` (o que houve, com data), `conhecimento` (o que ficou
    sabido), `habilidade` (como se faz) ou `entidade` (pessoa, projeto, máquina).

    Uma afirmação por chamada. Se a frase precisa de "e" para ser descrita, são
    dois nós — e é melhor assim: um acontecimento futuro vai poder se ligar ao
    conhecimento certo em vez de criar um bloco repetido. Título até 90
    caracteres, corpo até 600. Passou disso, a chamada é recusada.

    Depois de anotar, use `memoria_ligar` — nó solto não vira memória, vira
    lista. `origem` é de onde a afirmação saiu (a conversa, o comando, o
    arquivo). Sem ela não há como apagar folclore depois.
    """
    try:
        quando = _iso_para_ts(quando_iso)
    except ValueError:
        return f"[ERRO] Não entendi a data {quando_iso!r}. Use ISO (2026-09-22 ou 2026-09-22T14:30)."
    try:
        n = memoria.anotar(tipo, titulo, corpo, quando=quando, origem=origem)
    except memoria.NoGrande as e:
        return f"[RECUSADO] {e}"
    except ValueError as e:
        return f"[ERRO] {e}"
    if n.get("criado") is False:
        return (f"[OK] Já existia `{n['id']}` [{n['tipo']}] {n['titulo']} — usei esse nó.\n"
                "Ligue o que acabou de aprender a ele com `memoria_ligar`.")
    return (f"[OK] Anotado `{n['id']}` [{n['tipo']}] {n['titulo']}\n"
            "Agora ligue este nó ao que ele tem a ver, com `memoria_ligar`.")


@mcp.tool()
def memoria_ligar(de: str, para: str, tipo: str, porque: str = "") -> str:
    """Liga dois nós da memória. É esta chamada que faz a memória ser um grafo.

    `tipo`:
    - `gerou` — o acontecimento fez nascer aquele conhecimento
    - `complementa` — um acontecimento posterior reforça ou detalha um
      conhecimento que já existia. É a ligação mais importante: use-a em vez de
      criar um conhecimento parecido com outro que já está lá
    - `contradiz` — o que se sabia estava errado (o nó velho não some: ganha o
      vizinho que o corrige)
    - `sobre` — liga qualquer nó a uma entidade (projeto, pessoa, máquina)
    - `precisa` — este só funciona depois daquele; o `porque` é o CRITÉRIO
    - `alimenta` — o resultado deste serve de entrada para aquele
    """
    try:
        a = memoria.ligar(de, para, tipo, porque)
    except ValueError as e:
        return f"[ERRO] {e}"
    return f"[OK] {a['de']} --{a['tipo']}--> {a['para']}"


@mcp.tool()
def memoria_buscar(termo: str, limite: int = 20) -> str:
    """Consulta a memória. **Use antes de dizer que não sabe.**

    `termo` pode ser a pergunta inteira, em linguagem natural: a busca tenta a
    frase, depois cada palavra, e tolera acento e digitação torta. Se `termo`
    vier vazio, devolve a linha do tempo.

    Para o porquê, `memoria_ler` no id que interessar.
    """
    nos = memoria.buscar(termo, limite)
    if not nos:
        return f"[OK] Nada na memória para {termo!r}. (O grafo pode estar vazio ainda.)"
    corte = (f"\n\n[ATENÇÃO] Bateu no limite de {limite}: pode haver mais."
             if len(nos) >= limite else "")
    return f"[OK] {len(nos)} na memória:\n" + "\n".join(_fmt(n) for n in nos) + corte


@mcp.tool()
def memoria_ler(no_id: str) -> str:
    """Um nó com os vizinhos: é onde mora o porquê.

    A resposta para "por que decidimos isso" quase nunca está no nó — está na
    aresta que chega nele.
    """
    n = memoria.ler(no_id)
    if not n:
        return f"[ERRO] Não há nó `{no_id}` na memória."
    partes = [f"**{n['titulo']}** [{n['tipo']}] · {_data(n['quando'])}"]
    if n.get("corpo"):
        partes.append(n["corpo"])
    if n.get("origem"):
        partes.append(f"_origem:_ {n['origem']}")
    if n["sustentado_por"]:
        partes.append(f"_sustentado por {n['sustentado_por']} acontecimento(s)._")
    for rotulo, lista, seta in (("Daqui sai", n["saindo"], "→"),
                                ("Chega aqui", n["entrando"], "←")):
        if lista:
            partes.append(f"{rotulo}:\n" + "\n".join(
                f"  {seta} `{v['id']}` {v['tipo']}: {v['titulo']}"
                + (f" — porque: {v['porque']}" if v.get("porque") else "")
                for v in lista))
    return "[OK] " + "\n\n".join(partes)


@mcp.tool()
def memoria_linha_do_tempo(de_iso: str = "", ate_iso: str = "",
                           tipo: str = "", limite: int = 30) -> str:
    """O que aconteceu, do mais recente para o mais antigo.

    Sem `de_iso`/`ate_iso`, devolve tudo. `tipo` filtra por acontecimento,
    conhecimento, habilidade ou entidade.
    """
    try:
        nos = memoria.linha_do_tempo(_iso_para_ts(de_iso), _iso_para_ts(ate_iso),
                                     tipo, limite)
    except ValueError:
        return "[ERRO] Data inválida. Use ISO (2026-09-22)."
    if not nos:
        return "[OK] Nada no período."
    return f"[OK] {len(nos)} na linha do tempo:\n" + "\n".join(_fmt(n) for n in nos)


@mcp.tool()
def memoria_esquecer(no_id: str) -> str:
    """Apaga um nó e as ligações dele.

    Existe porque extração inventa. Sem um jeito de tirar, uma afirmação errada
    vira folclore com aparência de fato.
    """
    if memoria.esquecer(no_id):
        return f"[OK] Nó `{no_id}` esquecido."
    return f"[ERRO] Não há nó `{no_id}` na memória."


@mcp.tool()
def memoria_fundir(fica: str, sai: str) -> str:
    """Funde dois nós duplicados. As arestas do que sai passam para o que fica.

    Use quando o grafo já tem o mesmo Pedro, projeto ou fato em dois nós. O
    título do que saiu vira apelido no corpo, para a busca continuar achando.
    """
    try:
        r = memoria.fundir(fica, sai)
    except ValueError as e:
        return f"[ERRO] {e}"
    return (f"[OK] `{r['sai']}` fundido em `{r['fica']}`. "
            f"Arestas movidas: {r['movidas']}, conflitos: {r['conflitos']}, laços: {r['lacos']}.")


@mcp.tool()
def memoria_saude() -> str:
    """O grafo está saudável? Mostra nós soltos e duplicatas.

    "Nó solto" é o que não tem nenhuma aresta: foi anotado, mas não se liga a
    nada. Se a maior parte do grafo está solta, a memória é uma lista.
    """
    s = memoria.saude()
    pct = (100 * s["soltos"] // s["nos"]) if s["nos"] else 0
    linhas = [
        f"[OK] Saúde do grafo (v{memoria.__version__})",
        f"- nós: {s['nos']} · arestas: {s['arestas']}",
        f"- soltos: {s['soltos']} ({pct}%)",
    ]
    if s["duplicatas"]:
        linhas.append(f"- duplicatas: {len(s['duplicatas'])} grupo(s)")
        for g in s["duplicatas"][:10]:
            linhas.append(f"  - {g['tipo']} \"{g['chave']}\": {g['quantos']} nós")
    else:
        linhas.append("- duplicatas: nenhuma")
    if s["soltos"]:
        linhas.append("Use `memoria_consolidar` para ligar os que mencionam uma entidade.")
    return "\n".join(linhas)


@mcp.tool()
def memoria_consolidar(limite: int = 0) -> str:
    """Liga nós soltos a entidades que o texto menciona explicitamente.

    Não inventa vínculo: só liga quando o título da entidade aparece como
    palavra ou frase no texto do nó. Se dois nomes casam, vence o mais
    específico ("Pedro Bender" em vez de "Pedro"). `limite` = máximo de
    ligações; 0 = todas.
    """
    r = memoria.consolidar(limite)
    if not r["ligados"]:
        return f"[OK] Nenhum vínculo novo. Ainda há {r['restantes']} nó(s) solto(s)."
    linhas = [f"[OK] {r['ligados']} nó(s) ligado(s) por menção explícita:"]
    for d in r["detalhes"][:10]:
        linhas.append(f"- `{d['no']}` {d['titulo']} → {d['entidade_titulo']}")
    linhas.append(f"Ainda há {r['restantes']} nó(s) solto(s).")
    return "\n".join(linhas)


@mcp.tool()
def memoria_resumo() -> str:
    """O tamanho do grafo: nós por tipo, arestas, período e tetos."""
    r = memoria.resumo()
    tipos = ", ".join(f"{k}: {v}" for k, v in sorted(r["por_tipo"].items())) or "vazio"
    return (f"[OK] Memória PedagogIA v{memoria.__version__}\n"
            f"- nós: {r['nos']} ({tipos})\n"
            f"- arestas: {r['arestas']} · soltos: {r['soltos']}\n"
            f"- período: {_data(r['primeiro'])} a {_data(r['ultimo'])}\n"
            f"- tetos: título {r['teto_titulo']}, corpo {r['teto_corpo']}")


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()