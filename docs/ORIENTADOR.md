# PedagogIA! Memory — documento orientador

A pergunta do projeto é **como saber que um agente aprendeu**, e não apenas que
recuperou contexto. A v1.0 ainda não responde — ela é o chão. O que ela já tem é
um jeito próprio de guardar memória. Estas são as decisões que fazem essa memória
ser diferente de um banco de anotações.

| Peculiaridade | Por quê |
|---|---|
| Uma afirmação por nó | Se precisa de "e", são dois nós. |
| Teto verificado na escrita | Título 90, corpo 600; recusa, não corta. |
| Nó grande não encaixa | Episódio novo não tem onde se ligar. |
| Muitos nós convergem | Dois episódios desaguam no mesmo saber. |
| Data do fato | `quando` é quando aconteceu, não a gravação. |
| Aresta carrega o porquê | Proveniência mora na ligação, não no texto. |
| Complementa é a chave | Reforça o saber existente; evita duplicata. |
| Quatro tipos de nó | Acontecimento, conhecimento, habilidade, entidade. |
| Esquecer é função | Extração inventa; apagar evita folclore. |
| Busca dobra acento | "codigo" acha "código"; memória não parece vazia. |
| Pergunta inteira busca | Frase primeiro; depois, cada palavra conta ponto. |
| Ruído é medido | Palavra em 1/3 do grafo é ruído. |
| Ler abre vizinhos | O porquê está na aresta que chega. |
| Sustentação é visível | Quantos episódios sustentam este saber. |
| Grafo é do dono | Banco local; não pertence ao motor da vez. |

## O que a v1.0 deixa de fora — de propósito

- **Skills.** Conhecimento longo demais não cabe num nó, mas a v1.0 não oferece
  outro formato: ela recusa, e é isso. O degrau de skill vem depois.
- **Vetores e busca por sentido.** Uma versão futura soma o vetor ao trigrama. Sem ele,
  "aumentar verba" não acha "escalar a campanha".
- **Consolidação e esquecimento com meia-vida.** A v1.3 liga soltos por menção
  explícita; decaimento é uma versão futura. Hoje o grafo só cresce.
- **Injeção automática no começo da sessão.** No Petrus, o que a memória sabe
  entra no prompt sem o modelo pedir. Aqui o agente consulta por ferramenta.
- **Protocolo de avaliação.** "Aprendeu" exige medida, ablação e proveniência.
  Isso vem depois do núcleo — e é o assunto do paper.

## Como ler o código

1. `src/pedagogia/memoria.py` — o grafo inteiro; nenhuma dependência de MCP.
2. `src/pedagogia/server.py` — as sete ferramentas e as instruções ao agente.
3. `tests/test_memoria.py` — cada promessa da v1.0, testada.

O teto de tamanho é a decisão que manda em tudo. Se for mudar uma coisa só,
entenda essa primeiro: é ela que faz dois episódios diferentes caberem no mesmo
conhecimento.