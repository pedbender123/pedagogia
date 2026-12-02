# v1.1 — Identidade canônica

**Série Testes & Fix.** Correção publicada. O vídeo curto que conta este caso
vem depois; esta ficha guarda o problema, o teste e o resultado que o
justificaram.

## O problema

O grafo não sabia que "Pedro", "pedro" e "PÉDRO" são a mesma pessoa. Cada
sessão criava um nó novo, e as arestas se dividiam entre eles.

Num mês simulado (69 nós, 16 arestas):

- **3 entidades** para o Pedro, com arestas divididas **2 / 1 / 1**;
- **2 entidades** para o PedagogIA, com **6 arestas em cada**;
- **3 nós** para "Pedro prefere site quadrado" (mais uma variante);
- a busca devolvia as versões separadas, e `ler` em cada Pedro mostrava só
  parte da história.

Não havia ferramenta de fusão. O defeito não dá erro: ele quebra a correlação
em silêncio.

## O teste que reproduz

`tests/test_v11_identidade.py` — 6 testes:

- `Pedro`, `  pedro ` e `PÉDRO` devolvem o mesmo id;
- nomes diferentes ("Pedro Bender") continuam nós diferentes;
- `fundir` move arestas, guarda o apelido no corpo e apaga o nó;
- aresta repetida não duplica: aproveita o `porque` que existia;
- fato duplicado continua permitido (a correção é de entidade, não de fato).

```bash
.venv/bin/pytest tests/test_v11_identidade.py -q
```

## A correção

- `_chave`: minúscula, sem acento e espaço colapsado definem a identidade.
- `anotar` de `entidade` devolve o nó existente em vez de criar outro; a
  resposta avisa "já existia".
- `fundir(fica, sai)`: move as arestas para o nó que fica, trata conflito de
  aresta repetida, evita laço e apaga o duplicado.
- `memoria_fundir` no servidor MCP, para limpar o grafo antigo.
- Escrita de entidade em transação `BEGIN IMMEDIATE`: dois processos não
  criam o mesmo Pedro ao mesmo tempo.

## Resultado medido

Mesmo roteiro do problema, agora com a v1.1:

```text
depois da escrita nova:
  nos: 67 | arestas: 16
  entidades chamadas Pedro: 2
  projeto PedagogIA: 1
  arestas entrando em Pedro: 3
  arestas entrando no projeto: 12

depois de fundir o apelido:
  fundir Pedro Bender: movidas 1, conflitos 0
  arestas entrando em Pedro: 4
  busca 'Bender': encontra o Pedro

depois do fundir manual dos fatos:
  nos: 63
  busca 'site quadrado': 1
```

- "Pedro" e "pedro" deixaram de duplicar na escrita.
- "PedagogIA" e "pedagogia" viraram **um** nó com as **12** arestas.
- "Pedro Bender" e os 3 fatos iguais foram fundidos com uma chamada cada.
- A busca por "Bender" continua achando, pelo apelido guardado no corpo.

## O que ainda não é

Fato duplicado não é unido sozinho: `fundir` é manual. Apelidos ("Pedro
Bender") também. Unir por semelhança é outro problema — e outro vídeo.