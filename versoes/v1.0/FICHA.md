# v1.0 — O grafo mínimo

**Vídeo 1.** Este é o vídeo que anuncia, em detalhes, a estrutura da memória
MCP: o que ela é, por que o grafo é assim e o que já dá para fazer com ela.

## O anúncio, em uma frase

Uma memória para agentes de IA em que **cada nó guarda uma afirmação** e **cada
aresta guarda o porquê** — aberta, local, com MCP e Docker.

## O que entra nesta versão

- Nós com quatro tipos: acontecimento, conhecimento, habilidade, entidade.
- Teto rígido: título 90 caracteres, corpo 600 — recusa, não corta.
- `quando` separado de "quando foi gravado".
- Arestas tipadas com `porque`: `gerou`, `complementa`, `contradiz`, `sobre`,
  `precisa`, `alimenta`.
- Busca por trigrama que dobra acento.
- Busca por pergunta em linguagem natural (frase → palavras → pontuação).
- Leitura do nó com vizinhos e contagem de sustentação.
- Linha do tempo por período e tipo.
- Esquecer: apaga o nó e as ligações.
- MCP por stdio; Docker; SQLite; sem serviço externo.

Código: `src/pedagogia/memoria.py` e `src/pedagogia/server.py`.
Testes: 8, cobrindo cada promessa acima.

## Gancho de abertura (sugestão)

> "Todo agente de IA diz que lembra. Quase nenhum consegue mostrar de onde veio
> o que lembra. Esta é a v1.0 de uma memória que guarda o porquê — e o primeiro
> degrau é de propósito o mais baixo."

## Roteiro em cenas

1. **O problema.** Skill gigante por contexto: muda o contexto, não encaixa.
   Nasce a segunda, a terceira. Conhecimento fragmentado.
2. **A decisão central.** Nó pequeno. Mostrar o teto de 90/600 e a recusa ao
   vivo — é a cena mais importante do vídeo.
3. **A aresta.** Dois acontecimentos, um conhecimento. `gerou` e `complementa`.
   Abrir o nó e mostrar "sustentado por 2".
4. **A busca.** Perguntar em português, sem acento, com erro de digitação.
   Mostrar que acha.
5. **Esquecer.** Apagar um nó errado e mostrar a aresta sumindo junto.
6. **Rodando de verdade.** Docker + MCP no cliente. Uma anotação, uma ligação,
   uma busca.
7. **O que ainda não é.** Sem vetores, sem decaimento, sem prova de
   aprendizagem. Cada um é o próximo vídeo.

## De onde veio

Do núcleo de memória do Petrus, o agente pessoal do Pedro. A decisão do nó
pequeno nasceu de uma correção dele: um bloco que juntava "aconteceu + decidiu +
pesquisou + aprendeu" não tinha onde receber o episódio seguinte. O grafo do
Petrus também mostrou dois defeitos medidos: `codigo` não achava `código`
(acento), e uma pergunta em linguagem natural devolvia zero (frase literal).

A v1.0 é a parte limpa e genérica desse núcleo; o que era específico do Petrus
(skills, moagem, anexos do Drive, Hermes) ficou de fora.

## Referências a conferir antes do vídeo

> Lista de leitura que sustenta as decisões — não é citação final. Conferir
> edição, página e atribuição antes de gravar.

- **Memória episódica × semântica** — Tulving (1972). Fundamento dos tipos
  acontecimento/conhecimento.
- **Memória como reconstrução** — Bartlett (1932). Por que a proveniência
  importa: lembrar é reconstruir, e reconstrução distorce.
- **Aprendizagem significativa** — Ausubel. Conhecimento novo precisa ancorar
  no que já existe: é a lógica de `complementa`.
- **Esquecimento e retenção** — Ebbinghaus; prática espaçada e recuperação —
  Bjork; Roediger & Karpicke. Base para uma versão futura (meia-vida).
- **Chunking e carga cognitiva** — Miller (1956); Sweller. Por que nó pequeno,
  e não bloco.
- **Perfil epistemológico e conceitual** — Bachelard; Mortimer. A ideia de que
  o mesmo sujeito tem várias formas de saber a mesma coisa.
- **Mediação** — Vygotsky. O agente não aprende sozinho: aprende na interação
  com quem ensina.
- **Ativação em grafos** — Collins & Loftus. Por que ligação, e não lista.
- **Agentes com memória** — Generative Agents (Park et al., 2023); MemGPT
  (Packer et al., 2023); GraphRAG (Edge et al., 2024); Zep/Graphiti.
- **Event sourcing** — Fowler (2005). Episódio imutável como fonte da verdade.
- **Avaliação** — AIAM/Scaffl: evidência → inferência → estado.

## O que medir (e o que ainda não dá)

A v1.0 **não afirma que o agente aprendeu**. Afirmar isso sem medida seria o
hype que o projeto quer evitar. O que já é medível nesta versão:

- acerto de recuperação: pergunta em linguagem natural contra busca literal
  (o defeito que o Petrus mediu: zero resultados);
- tolerância a acento e erro de digitação;
- custo em tokens de uma consulta de memória versus carregar contexto inteiro;
- tempo para responder "de onde veio esta afirmação".

O que fica para depois: retenção, transferência, adaptação e ablação — o
protocolo que separa aprendizagem de recuperação. Esse é o assunto do paper, e
não deste vídeo.

## Fechamento (sugestão)

> "Isto é o degrau 1 de 12. Ele não prova que a máquina aprende. Ele constrói o
> lugar onde a prova vai ser possível."

## Checklist de lançamento

- [ ] Repositório público com `LICENSE` (AGPL-3.0) e README.
- [ ] `pip install -e .` e `pedagogia-mcp` funcionando.
- [ ] `docker build` e `docker run -i` respondendo ao MCP.
- [ ] Site `pedagogia.site` no ar com link para o repositório.
- [ ] Vídeo gravado e publicado.
- [ ] Tag `v1.0.0` no GitHub junto com o vídeo.