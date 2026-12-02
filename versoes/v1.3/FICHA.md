# v1.3 — Nós soltos

**Série Testes & Fix.** Correção publicada. O vídeo curto que conta este caso
vem depois; esta ficha guarda o problema, o teste e o resultado que o
justificaram.

## O problema

No grafo do mês, **50 de 71 nós (70%) não tinham nenhuma aresta**. O resumo
dizia "71 nós, 16 arestas" — e nada sobre metade do grafo ser uma lista. A v1.0
não tinha como ver os soltos nem como corrigi-los.

Nó solto não é erro de escrita: é o estado natural de quem anota sem ligar.
Sem uma medida, o defeito passa despercebido.

## O teste que reproduz

`tests/test_v13_soltos.py` — 8 testes:

- `saude` conta nós soltos, arestas e grupos de duplicatas;
- ligar dois nós reduz os soltos;
- `consolidar` liga um nó que menciona a entidade pelo nome;
- não liga "IA" dentro de "PedagogIA" (palavra inteira);
- escolhe o nome mais específico ("Pedro Bender" em vez de "Pedro");
- não duplica o vínculo na segunda passada;
- respeita o `limite` de ligações;
- `resumo` passa a mostrar os soltos.

```bash
.venv/bin/pytest tests/test_v13_soltos.py -q
```

## A correção

- `saude()`: total, arestas, soltos e os grupos de duplicatas (por título
  normalizado).
- `consolidar(limite)`: para cada nó solto, procura uma entidade cujo título
  apareça como palavra ou frase no texto; liga com `sobre` e o porquê
  "menção explícita no texto". Não inventa vínculo.
- `memoria_saude` e `memoria_consolidar` no servidor MCP.
- `resumo` mostra `soltos` — o defeito deixa de ser invisível.

## Resultado medido

Grafo do mês, onde as notas **não** citavam entidade:

```text
antes:  71 nós · 16 arestas · 50 soltos (70%)
consolidar: 0 ligados · 50 restantes
```

Grafo com 60 notas "Reunião do PedagogIA com cliente":

```text
antes:  71 nós · 0 arestas · 71 soltos (100%)
consolidar: 60 ligados
depois: 71 nós · 60 arestas · 10 soltos (14%)
```

O primeiro resultado é o mais importante: a ferramenta não inventa vínculo. O
segundo mostra o ganho quando o próprio texto diz a quem a nota pertence.

## O que ainda não é

Não liga por semelhança: "a reunião do projeto" sem citar "PedagogIA" continua
solto. Isso é desambiguação — outro degrau, outro vídeo.