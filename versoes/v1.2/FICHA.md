# v1.2 — Busca curta

**Série Testes & Fix.** Correção publicada. O vídeo curto que conta este caso
vem depois; esta ficha guarda o problema, o teste e o resultado que o
justificaram.

## O problema

`buscar("IA")` devolvia **62 dos 69 nós** de um grafo de um mês. O tokenizador
de trigrama do FTS5 não indexa menos de 3 letras; a busca caía no `LIKE '%IA%'`,
que casa "mem**ia**", "reun**ia**o", "Pedagog**IA**", "sess**ia**o". O usuário
pedia IA e recebia o grafo inteiro.

Era o primeiro comando de quem abria a memória: "IA" é o nome do assunto.

## O teste que reproduz

`tests/test_v12_busca.py` — 7 testes:

- "IA" não traz "memória", "reunião" nem "PedagogIA";
- "IA" acha o nó que fala de IA;
- "v1" e "pé" acham o token (e o acento é dobrado);
- duas letras inexistentes devolvem zero, não o grafo;
- 3+ letras continuam no trigrama ("codigo" acha "código");
- grafo antigo migra e preenche o índice de palavra sozinho.

```bash
.venv/bin/pytest tests/test_v12_busca.py -q
```

## A correção

- Índice `busca_palavra` (FTS5 `unicode61`) ao lado do índice de trigrama.
- Consulta de 1–2 letras vai no índice de palavra; 3+ continua no trigrama.
- Migração automática: se as contagens dos dois índices divergem, o de palavra
  é reconstruído a partir do trigrama.
- Zero do índice é zero: o `LIKE` só roda quando o SQLite não tem FTS5 — não
  quando a busca honestamente não achou nada.

## Resultado medido

Mesmo grafo de 69 nós, aberto na v1.2:

```text
busca 'IA'      : 62   (v1.0)
busca 'IA'      : 0    (v1.2 — não havia nada sobre IA)
busca 'reunião' : 60
com um nó sobre IA:
busca 'IA'      : 1
```

O 62 não era resultado: era substring. O zero da v1.2 é a resposta certa para
um grafo que ainda não falava de IA.

## O que ainda não é

Não é busca por sentido. "Aumentar verba" ainda não acha "escalar a campanha".
Isso é o vetor — outra versão, outro vídeo.