<p align="center">
  <a href="https://pedagogia.site">
    <img src="brand/banner.png" alt="PedagogIA! — Posso ensinar uma máquina?" width="720">
  </a>
</p>

<p align="center">
  <a href="https://pedagogia.site"><img alt="Site" src="https://img.shields.io/badge/site-pedagogia.site-E4572E?style=flat-square&labelColor=17141F"></a>
  <a href="https://www.youtube.com/@pedrorandon4355"><img alt="YouTube" src="https://img.shields.io/badge/YouTube-@pedrorandon4355-E4572E?style=flat-square&labelColor=17141F"></a>
  <a href="https://github.com/pedbender123/pedagogia"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-pedbender123%2Fpedagogia-E4572E?style=flat-square&labelColor=17141F"></a>
  <a href="LICENSE"><img alt="Licença" src="https://img.shields.io/badge/licen%C3%A7a-AGPL--3.0-E4572E?style=flat-square&labelColor=17141F"></a>
</p>

<p align="center"><strong>Memória de longo prazo para agentes de IA.</strong><br>
Uma afirmação por nó. O porquê na aresta.</p>

A pergunta que abre o projeto: **como saber que um agente aprendeu, e não apenas
que recuperou contexto?** A v1.0 não responde isso ainda. Ela é o chão: um grafo
de memória pequeno, simples e honesto, sobre o qual as outras peças serão
construídas — uma por versão, uma por vídeo.

**Site:** [pedagogia.site](https://pedagogia.site) ·
**YouTube:** [@pedrorandon4355](https://www.youtube.com/@pedrorandon4355) ·
**Código:** [pedbender123/pedagogia](https://github.com/pedbender123/pedagogia)

## O problema que ela ataca

O jeito comum de "ensinar" um agente é escrever uma skill gigante para cada
contexto. Quando o contexto muda um pouco, a skill não encaixa: nasce uma
segunda, uma terceira. O conhecimento fica fragmentado.

A memória aqui funciona diferente. Ela guarda **afirmações pequenas** e liga
umas às outras:

- um acontecimento **gera** um conhecimento;
- um acontecimento posterior **complementa** o mesmo conhecimento, em vez de
  criar outro parecido;
- uma afirmação nova **contradiz** a antiga — o nó velho não some, ganha o
  vizinho que o corrige;
- `precisa` e `alimenta` guardam a ordem, com o critério escrito no `porque`.

Nó solto não vira memória: vira lista. É a ligação que faz o grafo.

## A decisão que manda em tudo: o tamanho do nó

Um registro que junta *aconteceu + decidiu + pesquisou + aprendeu* parece
econômico. Mas quando, três semanas depois, outro episódio ensina mais sobre a
mesma coisa, **não há onde encaixar**: nasce um segundo bloco que repete metade
do primeiro.

Por isso o teto é verificado na escrita: **título até 90 caracteres, corpo até
600**. Passou, a chamada é recusada — não cortada em silêncio, porque o corte
perde justamente a conclusão.

## O que a v1.0 tem

| Peça | Estado |
|---|---|
| Nós com tipo, data do fato, origem e autor | ✅ |
| Arestas tipadas com `porque` | ✅ |
| Busca por trigrama, tolerante a acento | ✅ |
| Busca por pergunta em linguagem natural | ✅ |
| Ler o nó com os vizinhos e a sustentação | ✅ |
| Linha do tempo | ✅ |
| Esquecer (apagar nó e ligações) | ✅ |
| SQLite, sem serviço externo | ✅ |
| MCP por stdio | ✅ |
| Docker | ✅ |
| Busca por sentido (vetores) | ❌ depois |
| Consolidação e esquecimento com meia-vida | ❌ depois |
| Protocolo de avaliação (aprendeu?) | ❌ depois |

A lista acima é de propósito. O valor não está no degrau 1; está no que vem
depois — e cada degrau tem um vídeo explicando de onde veio.

## Correções — série Testes & Fix

Cada correção nasce de um teste que reproduz um defeito medido no grafo. O
vídeo curto vem depois; a ficha guarda o problema, o teste e o resultado.

| Correção | Estado |
|---|---|
| [v1.1 — Identidade canônica](versoes/v1.1/FICHA.md) | ✅ |
| [v1.2 — Busca curta](versoes/v1.2/FICHA.md) | ✅ |
| [v1.3 — Nós soltos](versoes/v1.3/FICHA.md) | ✅ |

## Instalar

Precisa de Python 3.10+.

```bash
git clone https://github.com/pedbender123/pedagogia.git
cd pedagogia
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

O banco fica em `~/.pedagogia/memoria.db`. Para escolher outro caminho:

```bash
export PEDAGOGIA_DB=/caminho/para/memoria.db
```

### Claude Desktop

Em `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "pedagogia": {
      "command": "pedagogia-mcp",
      "env": { "PEDAGOGIA_DB": "/home/voce/.pedagogia/memoria.db" }
    }
  }
}
```

### Cursor

Em `.cursor/mcp.json` (ou nas configurações de MCP), o mesmo bloco.

### Docker

```bash
docker build -t pedagogia-memory:1.0 .
```

No cliente MCP:

```json
{
  "mcpServers": {
    "pedagogia": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "-v", "pedagogia:/data", "pedagogia-memory:1.0"]
    }
  }
}
```

## As ferramentas

| Ferramenta | Para quê |
|---|---|
| `memoria_anotar` | grava uma afirmação |
| `memoria_ligar` | liga dois nós pelo porquê |
| `memoria_buscar` | consulta (aceita a pergunta inteira) |
| `memoria_ler` | abre o nó com os vizinhos |
| `memoria_linha_do_tempo` | o que aconteceu, por período e tipo |
| `memoria_esquecer` | apaga um nó e as ligações |
| `memoria_resumo` | tamanho e período do grafo |

## Um exemplo

```text
você: anota que o Pedro prefere site quadrado, não redondo.
agente: memoria_anotar(tipo="conhecimento", titulo="Pedro prefere site quadrado",
                       corpo="Reclamou de cantos arredondados em 27/11.",
                       origem="conversa de 27/11")

você: e liga isso ao projeto do site.
agente: memoria_ligar(de="<id do conhecimento>", para="<id do projeto>",
                      tipo="sobre", porque="preferência que vale para todo site dele")
```

Na próxima sessão, `memoria_buscar("como o Pedro gosta de site")` traz a
preferência — e `memoria_ler` mostra de onde ela veio.

## Estrutura

```text
src/pedagogia/memoria.py   # o grafo (sem dependência de MCP)
src/pedagogia/server.py    # as ferramentas MCP
tests/                     # o que a v1.0 promete, testado
docs/ORIENTADOR.md         # todas as peculiaridades, em uma página
versoes/v1.0/FICHA.md      # o que entra nesta versão e o roteiro do vídeo
brand/                     # símbolo, banner e paleta (identidade)
```

## Identidade

O símbolo é **uma rede que aprende**: nós e arestas, com um nó aceso no centro —
a memória em grafo, onde a ligação carrega o porquê. Arquivos, paleta e regra de
escrita em [`brand/`](brand/README.md).

- Tinta `#17141F` · Papel `#FAF6EF` · Acento coral `#E4572E`
- **PedagogIA!** sempre com o "IA" em maiúsculo e o coral só nele.

## Licença

[AGPL-3.0-or-later](LICENSE). Você pode usar, estudar, modificar e
auto-hospedar. Se distribuir uma versão modificada ou oferecer como serviço,
o código derivado precisa continuar aberto sob a mesma licença.

Para uso empresarial sem as obrigações da AGPL (multi-tenant, SSO, auditoria,
hospedagem gerenciada), existe licença comercial separada.

**Onde encontrar:** [site](https://pedagogia.site) ·
[YouTube](https://www.youtube.com/@pedrorandon4355) ·
[GitHub](https://github.com/pedbender123/pedagogia) ·
[WhatsApp](https://wa.me/5511914389212)