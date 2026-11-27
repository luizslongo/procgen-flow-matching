# ChunkLink — relatório técnico final (DSM4)

**INE5628 Sistemas Multiagentes · UFSC 2026.2 · Luiz Gabriel Slongo**

Sistema multiagente que monta fases completas de *Super Mario Bros.* a partir de *chunks* de 28×14
tiles gerados pelo TCC do autor (Conditional Flow Matching, repositório `procgen-flow-matching`). Este
relatório consolida a arquitetura, as mudanças feitas em resposta ao parecer da DSM3, os experimentos
e as limitações. Os números citados vêm de `analise/saida/resultados.md`, `analise/saida/c2st.md` e
dos testes; o README explica como regenerar cada um.

---

## 1. Resumo

- **Problema.** Chunks gerados isoladamente não formam uma fase: costuras impossíveis (muro depois de
  saída baixa), buracos maiores que o salto, tetos baixos, estilo incoerente entre vizinhos.
- **Abordagem.** Sete agentes com papéis distintos negociam a montagem: o **LevelArchitect** (BDI)
  escolhe chunks slot a slot; dois **Playtesters** (Mario pequeno e grande, busca A\*) testam
  candidatos; o **Curator** (BDI) julga estilo e aprova reparos; três **Repairers** disputam reparos
  locais por **Contract Net**. O ambiente (`Nivel`) impõe normas: orçamento de edição, reservas de
  colunas, aprovação de uso único, nada de cópia dos originais.
- **Resultado principal (14 940 execuções, 30 sementes por condição).** Com o **mesmo** orçamento de
  edição para todas as estratégias, o ChunkLink (E2) monta a fase em **98,9%** das execuções, contra
  **90,0%** do centralizado guloso (E1), **49,3%** da concatenação aleatória (E0), **38,5%** da versão
  sem cognição (E2-a) e **81,1%** da versão sem renegociação (E2-r). A vantagem aparece onde o pool é
  escasso ou bruto; com pools fartos e reparados, todas as estratégias razoáveis montam.
- **Limite principal.** Fidelidade de estilo: um discriminador automático (C2ST) separa as janelas
  montadas das originais com 74–95% de acurácia em **todas** as estratégias. No teste cego, 7
  participantes apontaram o original em 75–77% das telas, também sem diferença entre estratégias. O SMA
  melhora a jogabilidade e pouco altera o estilo, que é limitado pelo conteúdo dos chunks.

## 2. Problema, objetivo e por que um SMA

O gerador do TCC produz chunks plausíveis, mas cada um é gerado sem conhecer os vizinhos. Montar uma
fase exige decisões que dependem umas das outras e de critérios em conflito:

| Critério | Quem defende | Como é medido |
|---|---|---|
| jogabilidade (o Mario chega ao fim) | Playtesters | A\* com modelo de movimento validado (§5) |
| fidelidade de estilo (parecer com o original) | Curator | distância de padrões por posição; KL 2×2; C2ST; teste cego |
| preservação do conteúdo gerado (editar pouco) | norma N1 | tiles editados por chunk e no nível |
| originalidade (não copiar o jogo) | norma N4 | distância estrutural ≥ τ = 0,10 a qualquer janela original |

Um SMA é justificado porque os critérios pertencem a papéis diferentes, com informação local
diferente, e o conflito entre eles é resolvido por **negociação** (o curador concede quando o
impasse bloqueia a montagem; o arquiteto recua quando a falha está no vizinho) e por **alocação
competitiva** (o reparo mais barato vence o Contract Net). As ablações E2-a e E2-r (§7) medem quanto
cada mecanismo acrescenta em relação a uma pipeline fixa.

## 3. Arquitetura

![Arquitetura](diagramas/arquitetura.svg)

### 3.1 Agentes

| Agente | Arquitetura | Objetivo próprio | Conhecimento |
|---|---|---|---|
| LevelArchitect | BDI (crenças com fonte, desejos, pilhas de intenção, planos como corrotinas, tratadores `-!`) | fase completa e jogável | resultados de playtest, pareceres, memória episódica |
| Curator | BDI | fase com cara de original; nada de cópia | corpus de originais do bioma (VGLC) |
| Playtester P-Peq / P-Gde | reativo | testar trechos | modelo de movimento (§5) |
| Repairer costura / folga / suporte | reativo, especializado | ganhar contratos de reparo | causas de falha que sabe tratar |

O interpretador BDI (`src/ChunkLink.Core/Bdi/MotorBdi.cs`) executa um ciclo perceber → atualizar
crenças → deliberar → executar um passo da intenção. A **política de reconsideração** do arquiteto
(`LevelArchitectAgent.Reconsiderar`) abandona `!preencher(k)` quando surge uma crença nova que torna o
plano atual inútil, por exemplo `culpa_costura(k)`: dois candidatos diferentes falham nas primeiras
colunas do slot *k*, logo o problema é a saída do slot *k−1*.

![Ciclo BDI](diagramas/bdi.svg)

### 3.2 Protocolos

| Id | Protocolo | Performativas | Detalhe |
|---|---|---|---|
| P1 | Playtest | Request → Inform/Failure | `docs/PROTOCOLOS.md` §3 |
| P2 | Preenchimento de slot | intenções do arquiteto, com tratadores de falha | §4 e diagrama `p2-preenchimento` |
| P3 | Contract Net de reparo | Cfp → Propose/Refuse → Accept/Reject → Inform | §5 e diagrama `p3-contract-net` |
| P4 | Estilo e aprovação | Request → Inform (parecer) / Agree/Refuse (aprovação) | §6 |
| P5 | Reserva e edição provisória | operações do ambiente, sem mensagem | §7 |

![Contract Net](diagramas/p3-contract-net.svg)

### 3.3 Normas e segurança impostas pelo ambiente

As normas não dependem da boa vontade dos agentes: o `MessageBus` e o `Nivel` as verificam e lançam
`ViolacaoNorma` (*fail-closed*).

- **N1** orçamento de edição: e_max = 10 tiles por chunk e 40 no nível.
- **N2** nenhum chunk repetido; **N3** reservas de colunas exclusivas durante uma edição.
- **N4** distância estrutural mínima τ = 0,10 a qualquer janela original (veto do curador).
- **N5** *commit* só com aprovação do curador, de uso único e amarrada a conversa, slot, chunk e hash
  do diff.
- **PAPEL/SEQ**: o barramento emite a credencial e carimba o remetente; cada papel só envia as
  performativas da sua *allowlist*.
- **DIFF** (DSM4): diff com coordenada fora da grade, tile inválido, tile de origem desatualizado ou
  coordenada repetida é recusado **antes** de reservar ou alterar qualquer estado (§4).

### 3.4 Memória episódica

`Memoria/MemoriaEpisodica.cs` guarda em SQLite, por bioma, os pares (chunk, chunk) que falharam na
costura e os chunks vetados, com validade contada em execuções (TTL = 5). Na execução seguinte, o
arquiteto evita de saída as combinações que já falharam. O efeito está na §8.5.

## 4. Resposta ao parecer da DSM3

| # | Pedido do parecer | O que foi feito | Evidência |
|---|---|---|---|
| 1 | cópias defensivas ou conteúdo imutável nas mensagens | `MessageBus.Enviar` grava `Conteudos.Copiar(conteudo)`: grades clonadas, listas viram `ReadOnlyCollection`, `Diff` tem `Alteracoes` somente leitura | `Int_GradeAlterada…`, `Int_ListaAlterada…`, `Int_DiffNaoMuda…` |
| 2 | `AbrirEdicao` reservava antes de validar | `Diff.Invalidade(alvo)` valida limites, tile de destino, tile de origem e duplicatas antes de construir a edição e de reservar; o id da edição só avança depois da reserva | `Int_DiffInvalidoNaoReserva…` (4 casos), `Int_DiffComCoordenadaRepetida…` |
| 3 | testes de integração e adversariais | reparador defeituoso propõe diff fora da grade (filtrado pelo arquiteto, `cn.proposta.invalida`); curador recebe diff inválido e um "resultado" falso — recusa com norma DIFF e recalcula o resultado a partir do diff | `Int_ReparadorComDiffInvalido…`, `Int_CuradorRecusaDiffInvalido…` |
| 4 | ImageSharp 3.1.12 com alertas de segurança | atualizado para 3.2.1 (sem alertas). A 3.2 exige chave de licença em *Release*; o Docker compila em *Debug* por padrão e aceita `--build-arg SIXLABORS_LICENSE_KEY` | `src/ChunkLink.Core/ChunkLink.Core.csproj`, `Dockerfile` |
| 5 | experimentos: conflito jogabilidade × estilo × orçamento; variar e_max, pool e critério do curador; quando a negociação ajuda ou bloqueia; mais sementes; subconjuntos; pareamento; baselines comparáveis | 5 experimentos, 14 940 execuções, 30 sementes, subconjuntos sorteados por semente e comparações pareadas (McNemar, Wilcoxon, Holm). Baselines com o **mesmo** orçamento N1 e, à parte, todos com edição livre | §7–§8 |
| 6 | simulador: plataformas móveis, agachar, saltos longos | salto com embalo (alcance 7 após 3 colunas de corrida) e deslize agachado do Mario grande; validação 21/30 → **24/30**; plataformas móveis continuam fora (o VGLC não as representa) | §5, `Mov_SaltoDeCorrida…`, `Mov_MarioGrandeDesliza…` |
| 7 | teste cego com participantes e análise estatística | `chunklink teste-cego` gera HTML autocontido (30 formulários × 36 telas) e `gabarito.json` separado; `analise/teste_cego.py` (Wilson, GEE por participante, TOST ±10 pp, d′) | §8.7 |
| 8 | ablação da memória (mensagens, recuos, tentativas) | experimento `memoria`: 5 execuções seguidas por semente, com e sem banco, pareadas | §8.5 |
| 9 | apresentação: negociação de reparo, reconsideração BDI, falha recuperada, benefício da cooperação | `ferramentas/demo-final.sh` (8 passos, cada um com o arquivo do código) e `docs/ROTEIRO_VIDEO.md` | — |
| 10 | domínio da arquitetura pelo autor | `docs/ROTEIRO_VIDEO.md` traz o percurso pelo código; `USO_DE_IA.md` separa o que foi gerado pela IA e o que foi verificado | — |

**Uma falha de coordenação encontrada pelos próprios experimentos.** Na primeira rodada da DSM4, E2
montava 0% das fases no treetop com pools reparados de 10 chunks, contra 100% de E1. Os motivos de
falha mostraram a causa: o curador recusava por estilo candidatos jogáveis e, depois de dois impasses,
**cedia** — mas o arquiteto já tinha marcado esses candidatos como tentados e **nunca os
reapresentava**. Com pool pequeno, os candidatos acabavam antes da concessão ter efeito. A correção é
um tratador de falha novo, `renegociar_estilo` (§6.2). A ablação E2-r mede o efeito: sem ele, essa
condição volta a 0%.

## 5. Modelo de movimento e seus limites

O playtest é uma busca A\* sobre posições (x, y) com modelos de salto discretos.

| Elemento | DSM3 | DSM4 |
|---|---|---|
| salto parado | altura 4, alcance 5 | igual |
| salto com embalo | — | alcance 7 depois de 3 colunas planas de corrida |
| quebrar tijolo por baixo (Mario grande) | sim, um por salto | igual |
| pisar em inimigo / quicar | sim | igual |
| deslizar agachado sob teto de 1 tile (Mario grande) | — | até 4 colunas |
| plataformas móveis | — | — (o VGLC não as codifica) |

**Validação contra o jogo.** Todo nível original deveria ser completável. Com o modelo da DSM4, 24 das
30 combinações nível × perfil são completadas; as 6 falhas são os três níveis com plataformas móveis
(1-3, 5-3, 6-3). Com o modelo da DSM3: 21/30.

**Efeito na classificação (RQ5).** Dos 360 pares (chunk, perfil) dos pools, só 3 mudaram de
classificação entre os modelos, todos de "falha" para "jogável". O modelo é monotônico: tudo que era
jogável continua jogável. Mesmo assim, E1 caiu de 100% para 13% no overworld com pool bruto ao trocar
de modelo. A causa não é o simulador, e sim a **dependência de caminho do guloso**: o novo modelo muda
o *ranking* de progresso, E1 escolhe outro chunk cedo e, sem retrocesso, fica sem candidato válido no
slot 3–5. E2, que recua, monta 100% com os dois modelos. Isso é evidência a favor da coordenação, e
também um alerta: os resultados de E1 são sensíveis a detalhes do modelo de movimento.

**Limites que afetam a jogabilidade medida.** (i) Plataformas móveis: chunks de treetop que dependem
delas são julgados injogáveis. (ii) Física discreta: sem velocidade contínua, saltos que no jogo exigem
controle fino do ar podem ser aceitos ou rejeitados indevidamente. (iii) Inimigos parados: o modelo
trata inimigo como apoio ou obstáculo pisável, sem patrulha nem projéteis. (iv) A\* encontra *um*
caminho; não mede dificuldade nem quantos caminhos existem. Por isso "jogável" aqui significa
"existe um caminho no modelo validado", não "é divertido" nem "é fácil".

## 6. Comportamento coletivo

### 6.1 O ciclo de um slot

1. O arquiteto pede playtests de *M* candidatos (P1) e um parecer de estilo ao curador (P4).
2. O curador ranqueia por distância de estilo à posição correspondente nos originais; pode vetar por
   cópia (N4) e publicar restrições proativas (por exemplo "o próximo slot precisa começar baixo").
3. Se nenhum candidato serve, o tratador de falha certo é escolhido pelo contexto:
   - `recuar_por_culpa_da_costura`: dois candidatos diferentes falham na costura → a culpa é do
     vizinho → recua o slot anterior;
   - `tentar_outros_candidatos`: nova rodada com os próximos do *ranking*;
   - `renegociar_estilo` (DSM4): reapresenta ao curador os candidatos recusados só por estilo;
   - `recuar_por_esgotamento`: nada mais a tentar neste slot.
4. Se um candidato é jogável exceto por um defeito localizado, o arquiteto abre um Contract Net (P3):
   os reparadores propõem diffs com custo, o curador aprova o mais barato que respeita as normas, e o
   vencedor reserva colunas, edita e faz *commit* (P5). Qualquer falha no caminho dispara *rollback*.

### 6.2 Renegociação de estilo (DSM4)

O curador reconsidera seus próprios compromissos: depois de *n* recusas por estilo no mesmo slot, ele
afrouxa o limiar (`concessao`) e, após dois impasses, suspende o desejo `parecer_original` naquele slot
(`reconsideracao`), mantendo N1, N2 e N4. A renegociação fecha o laço do lado do arquiteto: quando os
candidatos se esgotam e algum foi recusado **só por estilo** (sem veto), ele os reapresenta, até
`Renegociacoes = 2` vezes por slot. É a contraproposta que produz o impasse repetido que leva o curador
a ceder; sem ela, a concessão chega tarde demais (teste `Ren_RenegociacaoReapresentaCandidatos…`).

### 6.3 Interações observadas (E2, orçamento padrão, 90 execuções por linha)

Média por execução e, entre parênteses, a porcentagem das execuções em que o mecanismo ocorreu.

| bioma | pool | concessões | estilo suspenso | renegociações | reconsiderações do arquiteto | recuos | Contract Nets | commits | rollbacks |
|---|---|---|---|---|---|---|---|---|---|
| overworld | bruto | 0,82 (50%) | 0,24 (14%) | 0,90 (29%) | 0,22 (18%) | 1,02 (24%) | 1,02 (26%) | 0,00 | 0,00 |
| overworld | reparado | 0,03 (3%) | 0,00 | 0,03 (3%) | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| treetop | bruto | 3,93 (100%) | 2,51 (89%) | 2,13 (56%) | 0,09 (9%) | 0,71 (53%) | 1,06 (53%) | 0,24 (21%) | 0,20 (19%) |
| treetop | reparado | 4,46 (100%) | 4,09 (100%) | 2,40 (59%) | 0,01 (1%) | 0,07 (4%) | 1,41 (62%) | 0,44 (31%) | 0,16 (16%) |
| underground | bruto | 1,90 (100%) | 0,42 (39%) | 0,54 (40%) | 0,01 (1%) | 0,04 (4%) | 0,27 (27%) | 0,00 | 0,04 (4%) |
| underground | reparado | 0,64 (64%) | 0,38 (38%) | 0,26 (26%) | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |

**Leitura.** O comportamento coletivo depende da dificuldade do bioma. No overworld reparado quase não
há conflito: o arquiteto escolhe, o curador concorda. No treetop, **toda** execução tem concessão do
curador e a maioria tem renegociação e Contract Net: é onde estilo e jogabilidade entram em choque
(chunks com plataformas e buracos largos). Os *rollbacks* aparecem quando um reparo aprovado deixa de
servir (por exemplo, o arquiteto recuou o slot enquanto a edição estava aberta), e o ambiente devolve
as colunas reservadas. Mais detalhes por condição: `analise/saida/resultados.md`.

## 7. Desenho experimental

### 7.1 Perguntas de pesquisa

| Id | Pergunta | Experimento |
|---|---|---|
| RQ1 | Em que condições a cooperação (E2) monta mais e melhor que baselines **com a mesma permissão de edição**? Quanto disso vem da cognição (E2-a) e da renegociação (E2-r)? | `cooperacao` |
| RQ2 | Como o orçamento de reparo e o tamanho do pool modulam o conflito entre jogabilidade e fidelidade? | `orcamento` |
| RQ3 | Um critério fixo mais frouxo do curador substitui a negociação? Quando as restrições do curador bloqueiam soluções viáveis? | `aceitacao` |
| RQ4 | A memória episódica reduz mensagens, tentativas e recuos? | `memoria` |
| RQ5 | Como os limites do simulador afetam a classificação de jogabilidade e a montagem? | `movimento` + `classificar-chunks` |
| RQ6 | Pessoas distinguem as fases montadas das originais? E um classificador? | teste cego + C2ST |

### 7.2 Estratégias e o que cada uma pode fazer

O parecer pediu baselines comparáveis em recursos e permissões, ou diferenças tratadas
explicitamente. A tabela abaixo é esse tratamento.

| | E0 aleatória | E1 central guloso | E2 ChunkLink | E2-a sem cognição | E2-r sem renegociação |
|---|---|---|---|---|---|
| ordem dos chunks | sorteada | *ranking* por progresso no playtest | negociada | negociada | negociada |
| playtest durante a montagem | não (só no fim) | sim, sem limite, prefixo inteiro | sim, *M* = 5 candidatos por rodada | igual a E2 | igual a E2 |
| reparo | pipeline do TCC no chunk inteiro, se couber no orçamento | igual a E0 | reparos locais por Contract Net (3 especialistas, um deles é a pipeline do TCC) | igual a E2 | igual a E2 |
| orçamento de edição | **o mesmo N1** (10/chunk, 40/nível) ou livre | **o mesmo N1** ou livre | N1 | N1 | N1 |
| conhecimento de estilo | não | não | curador | curador, limiar fixo | curador |
| recuo (backtracking) | não | não | até 3 por slot | só por esgotamento | sim |
| inferência de culpa, reconsideração, concessão | — | — | sim | **não** | sim |
| renegociação | — | — | sim | não | **não** |

Diferenças que permanecem e são assumidas: E1 tem playtests **ilimitados** (testa o prefixo inteiro
para cada candidato), o que o favorece em jogabilidade; E2 tem conhecimento de estilo e recuo, que
são exatamente os mecanismos do SMA em avaliação. E2-a e E2-r isolam os mecanismos cognitivos com o
resto igual.

### 7.3 Condições

| Experimento | Fatores | Estratégias | Execuções |
|---|---|---|---|
| `cooperacao` | 3 biomas × pool {reparado, bruto} × tamanho {10, 16, 24} × orçamento {padrão, livre} × 30 sementes | E0, E1, E2, E2-a, E2-r | 5 400 |
| `orcamento` | 3 biomas × pool bruto × tamanho {8, 12, 16, 24} × e_max {0, 5, 10, 25, 50, ∞} (nível = 4·e_max) × 30 | E1, E2 | 4 320 |
| `aceitacao` | 3 biomas × pool × tamanho {12, 24} × limiar do curador {1,0; 1,5; 2,5; 4,0; ∞} × 30 | E2, E2-a | 3 600 |
| `memoria` | 3 biomas × pool bruto de 16 × 30 sementes × memória {sim, não} × 5 execuções seguidas | E2 | 900 |
| `movimento` | 3 biomas × pool × 24 chunks × modelo {DSM3, DSM4} × 30 | E1, E2 | 720 |

- **Pools.** 30 chunks por bioma, congelados em `dados/pool/{bioma}/{bruto,reparado}`: *bruto* é a
  saída do gerador; *reparado* passou pela pipeline de reparo estrutural do TCC.
- **Subconjuntos.** Em cada semente, todas as estratégias recebem o **mesmo** subconjunto, sorteado por
  um hash estável de (bioma, pool, tamanho, semente). Isso permite comparações pareadas.
- **Slots.** O comprimento segue o original de referência: 7 slots no overworld (1-1), 5 no
  underground (1-2) e 5 no treetop (1-3).
- **Determinismo.** Cada execução é determinística; o experimento roda em paralelo e ordena a saída,
  então o CSV é idêntico em qualquer máquina.

### 7.4 Métricas e estatística

- **Montagem**: a fase foi fechada e ambos os perfis a completam. IC de Wilson 95%.
- **KL 2×2**: divergência entre a distribuição de padrões 2×2 de tiles da fase e a dos originais do
  bioma (menor = mais parecido).
- **Tiles editados**, **mensagens**, **recuos**, **playtests pedidos**: custo.
- **Sucesso pareado**: McNemar exato nos pares discordantes. **Qualidade pareada** (KL, tiles, só nos
  pares em que ambas montaram): Wilcoxon de postos sinalizados, diferença mediana com IC de
  *bootstrap* (2000 reamostragens). **Holm** dentro de cada pergunta.
- **C2ST**: regressão logística sobre histogramas de padrões 2×2 em janelas de 28 colunas, validação
  cruzada agrupada por nível (`StratifiedGroupKFold`), IC de 90% por *bootstrap* sobre níveis, TOST
  com δ = 5 pp.

## 8. Resultados

### 8.1 RQ1 — Cooperação contra baselines com o mesmo orçamento

![RQ1](../analise/saida/figuras/rq1_montagem.png)

Taxa de montagem agregada no orçamento padrão (540 execuções por estratégia): **E2 98,9%**, E1 90,0%,
E2-r 81,1%, E0 49,3%, E2-a 38,5%. Recortes (30 sementes cada, orçamento padrão):

| bioma | pool | chunks | E0 | E1 | E2 | E2-a | E2-r |
|---|---|---|---|---|---|---|---|
| overworld | bruto | 10 | 3% | 67% | **80%** | 23% | 67% |
| overworld | bruto | 16 | 3% | 40% | **100%** | 97% | 100% |
| overworld | bruto | 24 | 13% | 13% | **100%** | 100% | 100% |
| treetop | reparado | 10 | 33% | 100% | **100%** | 0% | 0% |
| treetop | bruto | 10 | 40% | 100% | **100%** | 0% | 7% |
| underground | bruto | 10 | 37% | 100% | **100%** | 0% | 77% |
| underground | reparado | 10 | 100% | 100% | 100% | 23% | 100% |

- **Onde a cooperação ajuda.** Overworld com pool bruto: E1 cai para 13–40% porque a pipeline do TCC
  custa mais que o orçamento e o guloso não recua; E2 monta 100% sem editar (mediana de 0 tiles),
  escolhendo e ordenando chunks que já se encaixam (McNemar com Holm: p = 7,7·10⁻⁴ em 16 chunks e
  3,6·10⁻⁶ em 24).
- **Onde não faz diferença.** Pools reparados no overworld e no underground: E1 e E2 montam 100%.
- **A cognição é necessária.** E2-a (sem inferência de culpa, concessões nem renegociação) monta 0% no
  treetop e no underground bruto. O mesmo código com os mecanismos cognitivos desligados vira uma
  pipeline que trava no primeiro conflito de estilo.
- **A renegociação é necessária em pools pequenos.** Treetop reparado com 10 chunks: E2 100% × E2-r 0%
  (30 pares discordantes de 30, p = 2,7·10⁻⁷). Com 24 chunks há alternativas suficientes e E2-r chega
  a 100%.
- **Edição livre para todos.** E1 sobe para 100% em quase tudo, e E2 empata, exceto no overworld bruto
  com 10 chunks (93% × 100%, diferença não significativa). Nessa condição, E1 tem **KL melhor** que E2
  no overworld e no underground brutos (+0,10 a +0,21): a pipeline do TCC reescreve centenas de tiles
  (mediana de 261 a mais que E2 em RQ2) e aproxima os padrões locais dos originais. É o conflito da
  RQ2.
- **Qualidade com orçamento igual.** No treetop, E2 tem KL menor que E1 em todas as condições (−0,11 a
  −0,24, p < 0,006 com Holm). No overworld reparado, também é menor (−0,03 a −0,06). No underground
  reparado, E2 é **pior** (+0,05 a +0,06; com 24 chunks, não significativo); ver §8.3 e §9.

### 8.2 RQ2 — Jogabilidade × fidelidade × orçamento

![RQ2](../analise/saida/figuras/rq2_orcamento.png)

Pareado E2 × E1, somando biomas e tamanhos (360 pares por linha):

| e_max | E2 | E1 | só E2 / só E1 | p (Holm) | Δtiles mediana | ΔKL mediana [IC95] |
|---|---|---|---|---|---|---|
| 0 | 93% | 78% | 56 / 4 | 2,7·10⁻¹² | 0 | −0,087 [−0,100; −0,067] |
| 10 | 93% | 78% | 58 / 4 | 1,3·10⁻¹² | 0 | −0,089 [−0,104; −0,068] |
| 25 | 94% | 79% | 57 / 3 | 3,8·10⁻¹³ | 0 | −0,088 [−0,114; −0,069] |
| 50 | 98% | 95% | 14 / 5 | 0,13 | −143 | −0,084 [−0,130; −0,052] |
| ∞ | 99% | 99% | 3 / 4 | 1 | −261 | **+0,098** [+0,081; +0,124] |

- **E1 é uma função degrau do orçamento**: a pipeline do TCC só cabe a partir de e_max ≈ 50. Abaixo
  disso, E1 monta com os chunks crus e depende da sorte do *ranking*.
- **E2 quase não depende do orçamento**: a mediana de tiles editados é 0. A jogabilidade vem da
  **seleção e da ordem** negociadas, e os reparos locais do Contract Net cobrem o resto com poucos
  tiles.
- **O conflito aparece no extremo**: com edição ilimitada, as duas montam igual, mas E1 fica com KL
  menor porque edita muito mais (261 tiles a mais por fase, na mediana). Fidelidade estatística pode
  ser comprada com edição, ao custo de reescrever o que o gerador produziu. A norma N1 escolhe o outro
  lado desse conflito, e com ela o SMA é melhor em montagem **e** em KL.

### 8.3 RQ3 — Critério de aceitação do curador

| bioma | pool | chunks | limiar 1,0 | 1,5 | 2,5 | 4,0 | ∞ |
|---|---|---|---|---|---|---|---|
| treetop | reparado | 12 | 100 / 0 | 100 / 0 | 100 / 3 | 100 / 97 | 100 / 100 |
| treetop | bruto | 24 | 100 / 0 | 100 / 0 | 100 / 100 | 100 / 100 | 100 / 100 |
| underground | bruto | 12 | 100 / 0 | 100 / 0 | 100 / 100 | 100 / 100 | 100 / 100 |
| overworld | bruto | 12 | 97 / 50 | 100 / 57 | 87 / 87 | 87 / 87 | 87 / 87 |

Células: % montagem de E2 (negocia) / E2-a (limiar fixo, sem concessão). Tabela completa em
`resultados.md`.

- **Quando as restrições bloqueiam soluções viáveis.** Com limiar fixo estrito (1,0–1,5), E2-a fica
  em 0% em vários cenários: existe fase jogável no pool, mas o critério do curador a proíbe. E2, com o
  mesmo limiar inicial, monta 97–100% porque o curador cede quando o impasse persiste.
- **Quando a negociação é irrelevante.** A partir do limiar 4,0, E2-a monta tanto quanto E2 (99%;
  p = 0,13). O curador não bloqueia nada, e não há o que negociar.
- **O que a negociação não faz.** Nos pares em que as duas montam, o KL é praticamente igual
  (ΔKL mediana 0,000). E o KL de E2 quase não varia com o limiar (treetop: 1,09 / 1,04 / 1,00 / 1,08 /
  1,08). A distância de estilo do curador, que é local e por posição, é pouco correlacionada com o KL
  global. **A negociação evita que o critério de estilo trave a montagem, mas não torna a fase mais
  parecida com o original pelas métricas globais.** Isso é uma limitação do modelo de conhecimento do
  curador (§9).

### 8.4 Fidelidade automática (C2ST)

| bioma | E0 | E1 | E2 | E2-a |
|---|---|---|---|---|
| overworld | 79,3% | 81,5% | **74,3%** [63,2; 82,9] | 74,3% |
| underground | 92,9% | 94,0% | 95,2% | 95,2% |
| treetop | 89,4% | 88,0% | 86,1% [77,9; 92,3] | sem fases |

Acurácia balanceada do classificador ao separar janelas originais de montadas (50% = indistinguível;
IC de 90%). Nenhuma estratégia é equivalente aos originais na margem de ±5 pp. E2 tem a menor
acurácia no overworld e no treetop, mas os ICs se sobrepõem. O underground tem só dois níveis
originais (42 janelas), o que torna a estimativa instável. **O estilo das fases é limitado pelo
conteúdo dos chunks gerados**, que nenhuma estratégia de montagem corrige sem reescrevê-los.

### 8.5 RQ4 — Ablação da memória episódica

Pool bruto de 16 chunks, 5 execuções seguidas por semente sobre subconjuntos sobrepostos; Δ = com
memória − sem memória, pareado por (bioma, semente, posição na sequência). 360 pares nas execuções 2–5.

| métrica | 1ª execução | execuções 2–5: Δ total | p (Wilcoxon) |
|---|---|---|---|
| recuos | 0 | **−31,8%** | 4,5·10⁻⁸ |
| playtests pedidos | 0 | −1,4% | 8,8·10⁻⁶ |
| mensagens | 0 | −1,2% | 7,7·10⁻⁴ |
| ticks | 0 | −0,3% | 1 |

A montagem é 100% com e sem memória. A memória elimina quase um terço dos recuos (o arquiteto deixa
de tentar costuras que já falharam), mas o ganho em mensagens é pequeno, porque cada recuo evitado
economiza poucas mensagens perto das ~290 de uma execução. Na primeira execução da sequência, as duas
condições são idênticas (o banco está vazio), o que confirma que o efeito é da memória e não do sorteio.

### 8.6 RQ5 — Modelo de movimento

Ver §5. Resumo: 3 de 360 classificações mudaram (todas para "jogável"); E2 monta 100% com os dois
modelos; E1 cai de 100% para 13% no overworld bruto por dependência de caminho.

### 8.7 RQ6 — Teste cego com participantes

**Instrumento** (`chunklink teste-cego`, `teste-cego/`):

- escolha forçada entre duas janelas de 84 colunas (3 chunks), uma original e uma montada, renderizadas
  com os mesmos *sprites*;
- 30 formulários de 36 telas: 3 estratégias (E0, E1, E2) × 3 biomas × 4 repetições, em ordem e posição
  sorteadas;
- o participante recebe o formulário pelo código e informa a experiência com o jogo e a confiança em
  cada resposta;
- o HTML não contém o gabarito, que fica em `gabarito.json`.

As bordas dos níveis (8 colunas iniciais, 24 finais, onde ficam castelo e bandeira) são excluídas dos
dois lados. E2-a ficou de fora: suas fases são quase iguais às de E2 (ΔKL = 0 em RQ1).

**Análise** (`analise/teste_cego.py`):

- acerto por estratégia (50% = indistinguível), com IC de Wilson;
- GEE binomial com correlação permutável por participante, porque julgamentos do mesmo participante
  não são independentes;
- TOST com δ = 10 pp sobre o IC de 90% do GEE;
- contrastes E2 × E1 e E2 × E0 como razão de chances;
- d′ = √2·Φ⁻¹(acerto);
- recortes por bioma e por experiência;
- análise no nível do participante (a pessoa é a unidade independente): acerto de cada um, teste do
  sinal e de postos sinalizados contra 50%, diferenças pareadas entre estratégias. Essa é a análise
  válida com poucos participantes; o erro-padrão robusto do GEE só é confiável com mais pessoas.

O pipeline foi verificado com dados simulados (`--simular`): as taxas geradas, 85/75/65%, foram
recuperadas como 82/77/65%.

**Tamanho da amostra.** A estimativa em `PROTOCOLO_EXPERIMENTAL.md` §3 (efeito de desenho com 12
julgamentos por pessoa e ρ = 0,1) pede cerca de 450 julgamentos por estratégia, ou seja, ~38
participantes, para afirmar equivalência. Com menos participantes, o resultado será reportado como
estimativa com IC, sem afirmar equivalência.

**Coleta.** Entre 30/11 e 02/12/2026, 7 pessoas completaram o teste, somando 252 julgamentos (84 por
estratégia): 6 voluntários recrutados pelo autor (3 nunca jogaram, 3 jogaram pouco) e o **próprio
autor** (participante 00, que joga muito). O autor conhece o sistema, mas respondeu pelo mesmo HTML, que
não indica qual janela é a original. Ele foi mantido na análise principal; a análise sem ele está logo abaixo. Nenhuma resposta
foi descartada. Dois participantes receberam o mesmo código (04); como a experiência declarada e as
respostas eram diferentes, o segundo foi registrado como `04b`. Saída completa:
`analise/saida/teste_cego.md`.

**Resultados por estratégia** (50% = indistinguível; IC de Wilson, que trata as telas como
independentes):

| estratégia | julgamentos | acerto | IC95 Wilson | d′ |
|---|---|---|---|---|
| E0 aleatória | 84 | 75,0% | [64,8; 83,0] | 0,95 |
| E1 central guloso | 84 | 76,2% | [66,1; 84,0] | 1,01 |
| **E2 ChunkLink** | 84 | 77,4% | [67,4; 85,0] | 1,06 |

**Por participante** (a unidade independente): acertos de 83%, 44%, 100%, 44%, 67%, 94% e 100%. A
média é **76,2%** (IC95 por *bootstrap* sobre participantes: 58,7–92,9%). Cinco dos sete acertaram
mais da metade, mas com sete pessoas os testes no nível do participante não chegam a 5% (sinal:
p = 0,45; postos sinalizados contra 50%: p = 0,078).

**Entre estratégias**, não há diferença. A diferença pareada por participante tem mediana de 0 pp
tanto em E2 − E1 quanto em E2 − E0 (p = 1). Pelo GEE, as razões de chances são E2 × E1 = 1,07
[0,61; 1,86] e E2 × E0 = 1,14 [0,64; 2,03].

**Leitura.**

- **As pessoas tendem a reconhecer o original** em cerca de 3 de cada 4 telas, nas três estratégias,
  e com mais confiança quando acertam (2,04 contra 1,77 numa escala de 1 a 3). Isso é coerente com o
  C2ST (§8.4).
- **Não é possível afirmar equivalência** (o IC de 90% de E2 fica todo acima de 60%). Também não é
  possível afirmar, com rigor, que são distinguíveis no nível do participante, por causa do tamanho
  da amostra.
- **A fase montada pelo ChunkLink não engana mais que as dos baselines.** A coordenação melhorou a
  jogabilidade (§8.1), não a aparência. Essa é a mesma conclusão da §8.3, agora com observadores
  humanos.
- **A heterogeneidade é grande:** dois participantes acertaram tudo e dois ficaram abaixo de 50%. Um
  dos que acertaram 100% nunca tinha jogado, o que sugere pistas visuais que não dependem de conhecer
  o jogo. Na apresentação da DSM2, o autor já havia notado algumas: tijolos e blocos isolados, filas
  de moedas, poucos canos. Essa hipótese **não foi medida**: o teste não perguntou o motivo da
  escolha.
- **Robustez:** sem o autor (participante 00, o único que "joga muito"), a média fica em 75,0% e E2 em
  77,8%; nada muda (`analise/saida/teste_cego_sem00.md`).

Por bioma, o acerto vai de 68% a 71% no treetop e de 79% a 86% no underground.

## 9. Ameaças à validade e limitações

**Validade interna**
- Os experimentos rodam sobre um único pool congelado de 30 chunks por bioma e versão. Os
  subconjuntos variam por semente, mas os chunks são sempre os mesmos 30; outro lote do gerador pode
  mudar as taxas.
- O conhecimento de estilo do curador vem dos mesmos originais usados para medir KL e C2ST. Isso
  favoreceria E2 nas métricas de estilo; mesmo assim a vantagem de estilo é pequena (§8.3–8.4).
- Os parâmetros (M = 5, B = 3, limiar 1,5, `Renegociacoes = 2`) foram escolhidos na DSM2–DSM4 e não
  otimizados por busca. A renegociação foi adicionada depois de observar a falha no treetop: os
  resultados de E2 nessa condição foram obtidos **após** a correção, e E2-r é a medida honesta do
  quanto ela contribui.

**Validade de construto**
- "Jogável" = existe caminho no modelo A\* validado (24/30 níveis originais). Plataformas móveis não
  são modeladas; dificuldade e diversão não são medidas.
- KL 2×2 e a distância do curador medem padrões locais de tiles, não estrutura de alto nível (ritmo
  de desafios, progressão). A curadoria e o KL discordam (§8.3).
- No underground, E2 tem KL pior que E1 com pools reparados. Hipótese: a métrica de posição do curador
  favorece chunks com teto contínuo de tijolos, que são raros em 1-2 e 4-2. Não foi investigado a
  fundo.

**Validade externa**
- Só *Super Mario Bros.* (VGLC, 15 níveis com 3 biomas). O underground tem 2 níveis originais.
- Só um gerador (o do TCC). Os pools "reparados" usam a própria pipeline do TCC, o que aproxima E0/E1
  de E2 nessas condições.

**Teste cego**
- **O autor participou** (participante 00). Ele conhece o sistema e o que procurar, o que pode inflar o
  acerto; sem ele, os resultados são praticamente iguais (75,0% × 76,2%).
- **A amostra é pequena e de conveniência:** 6 voluntários recrutados pelo autor e o próprio autor, contra os ~38 previstos
  para testar equivalência. Os testes no nível do participante não têm poder para resultados
  moderados, e o GEE não é confiável com tão poucos grupos (por isso a análise principal é por
  participante).
- As janelas de 84 colunas não mostram a fase inteira. Um participante pode reconhecer um trecho
  famoso (por exemplo, o início de 1-1); por isso as 8 primeiras colunas são excluídas, mas trechos
  memoráveis do meio continuam possíveis.

**Limitações do sistema**
- A troca de mensagens é síncrona e simulada em um processo, com ticks discretos. Não há rede real, e
  as falhas de entrega são injetadas.
- Custo: E2 troca ~230–370 mensagens por fase (mediana). É barato aqui, mas cresceria com mais slots e
  agentes.
- A memória ajuda pouco em mensagens; o ganho é em recuos.
- O estilo final é limitado pelo gerador de chunks, não pela montagem.

## 10. Reprodutibilidade

```bash
dotnet test                                        # 82 testes, offline
dotnet run --project src/ChunkLink.Cli -- depurar  # cenário controlado (assinatura do trace A28FE5A04937194E)
for n in cooperacao orcamento aceitacao memoria movimento; do
  dotnet run --project src/ChunkLink.Cli -- experimento --nome $n --vglc "$VGLC" --sementes 30 --saida dados/resultados
done
dotnet run --project src/ChunkLink.Cli -- classificar-chunks --saida dados/resultados/chunks.csv
python analise/analisar.py && python analise/c2st.py --vglc "$VGLC"
```

As 14 940 execuções levam cerca de 4 minutos numa máquina de 28 núcleos lógicos. Os CSVs ficam em
`dados/resultados/` e são idênticos entre execuções: o experimento `aceitacao`, rodado duas vezes,
produziu o mesmo CSV byte a byte. O README detalha o Docker e o CI.

## 11. Conclusão

O ChunkLink cumpre o objetivo de **jogabilidade**: monta fases completáveis pelos dois perfis em
98,9% das execuções com orçamento de edição restrito, acima de baselines com a mesma permissão. As
ablações mostram que isso não é efeito de uma pipeline: sem os mecanismos cognitivos, a taxa cai para
38,5%; sem a renegociação, para 81,1%, com quedas de 100% para 0% em pools pequenos. Os experimentos
também mostraram onde a coordenação **não** ajuda (pools fartos e reparados) e onde as restrições do
curador **bloqueiam** soluções viáveis (limiar estrito sem negociação).

O objetivo de **indistinguibilidade** não foi atingido. O classificador automático distingue todas as
estratégias, e no teste cego os 7 participantes apontaram o original em cerca de 3 de cada 4 telas,
sem diferença entre a montagem do ChunkLink e a dos baselines. Isso é uma limitação do conteúdo gerado
e do conhecimento de estilo do curador, não da coordenação. O próximo passo natural é levar o estilo
para dentro da geração (o TCC) ou dar ao curador um modelo de estilo que capte estruturas, não só
padrões locais.
