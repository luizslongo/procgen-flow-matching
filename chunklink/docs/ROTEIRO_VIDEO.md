# Roteiro do vídeo explicativo (DSM4)

O enunciado pede um vídeo **focado no código-fonte e numa demonstração do protótipo**, entregue como
arquivo separado (fora do zip). Duração alvo: **12–15 min**. Grave a tela (OBS ou Win+Alt+R) com o
VS Code e um terminal lado a lado. Fale com as suas palavras: o roteiro diz **o que mostrar**, e os
tópicos são lembretes, não um texto para ler.

Antes de gravar:

```bash
bash ferramentas/demo-final.sh --preparar      # compila
code .                                         # abra os arquivos da tabela "percurso pelo código"
```

## Estrutura

| Tempo | Parte | Tela |
|---|---|---|
| 0:00–0:45 | 1. Problema e objetivo | `docs/RELATORIO.md` §1, ou o PNG de uma fase montada |
| 0:45–2:00 | 2. Arquitetura | `docs/diagramas/arquitetura.svg` |
| 2:00–7:30 | 3. Percurso pelo código | VS Code |
| 7:30–11:30 | 4. Demonstração | terminal: `bash ferramentas/demo-final.sh` |
| 11:30–13:30 | 5. Resultados e limitações | `analise/saida/figuras/rq1_montagem.png`, `RELATORIO.md` §8–§9 |
| 13:30–14:00 | 6. Fechamento e uso de IA | `USO_DE_IA.md` |

## 1. Problema e objetivo (45 s)

- O TCC gera **chunks** de 28×14 tiles, um de cada vez, sem saber o que vem antes ou depois.
- Juntá-los cria problemas: muro alto depois de uma saída baixa, buraco maior que o pulo, estilo
  diferente entre vizinhos.
- O ChunkLink monta a fase inteira com agentes que **negociam**: um quer jogabilidade, outro quer
  estilo, e as normas limitam quanto se pode editar.

## 2. Arquitetura (1 min 15 s)

Mostre o diagrama e aponte cada caixa:

- **Arquiteto** (BDI): escolhe chunk por slot, decide quando recuar.
- **Curador** (BDI): dá parecer de estilo, veta cópias, aprova reparos, **cede** quando o impasse
  trava a montagem.
- **Jogadores** P-Peq e P-Gde: A\* com o modelo de movimento do Mario.
- **Reparadores** costura, folga e suporte: competem num **Contract Net**.
- **Ambiente** (`Nivel`) e **barramento**: impõem as normas. Um agente não consegue burlá-las, porque
  a verificação está no ambiente, não no agente.

## 3. Percurso pelo código (5 min 30 s)

Abra cada arquivo na linha indicada e explique **o que** o trecho faz e **por que** está ali.

| # | Arquivo e linha | O que mostrar | O que dizer |
|---|---|---|---|
| 1 | `Comunicacao/Mensagens.cs:115` `Registrar` | o barramento emite a credencial | "o remetente é carimbado pelo barramento; ninguém se passa por outro agente" |
| 2 | `Comunicacao/Mensagens.cs:129` `Enviar` e `:227` `Conteudos.Copiar` | cópia profunda do conteúdo | parecer da DSM3: "quem envia não consegue alterar a mensagem depois que ela foi validada" |
| 3 | `Ambiente/Nivel.cs:28` `Diff.Invalidade` e `:247` `AbrirEdicao` | validação **antes** da reserva | parecer da DSM3: "um diff com coordenada fora da grade não deixa reserva presa" |
| 4 | `Ambiente/Nivel.cs:273` `Commit` | exige a aprovação de uso único (N5) | "a aprovação é amarrada a conversa, slot, chunk e hash do diff" |
| 5 | `Bdi/MotorBdi.cs:178` `Ciclo` | adotar desejos → política de reconsideração → executar um passo | "isto é o ciclo BDI: crenças, desejos, intenções" |
| 6 | `Agentes/LevelArchitectAgent.cs:42–61` | a biblioteca de planos, com os **tratadores de falha** `SeFalhar("preencher", …)` na ordem | "quando `preencher` falha, o contexto escolhe o tratador: culpa da costura, outros candidatos, renegociar, esgotamento" |
| 7 | `LevelArchitectAgent.cs:179` `InferirCostura` e `:211` `Reconsiderar` | a crença inferida `culpa_costura` e o abandono da intenção | "reparar o candidato trataria o sintoma; a causa é o slot anterior" |
| 8 | `LevelArchitectAgent.cs:312` `Renegociar` | reapresenta candidatos recusados só por estilo | "encontrei essa falha nos experimentos: o curador cedia, mas o arquiteto já tinha descartado os candidatos" |
| 9 | `Agentes/CuratorAgent.cs:92` `Deliberar` e `:165` `DecidirAprovacao` | concessão do limiar e suspensão do estilo; validação e recálculo do diff | "o curador reconsidera os próprios compromissos, mas N1, N2 e N4 nunca são relaxadas" |
| 10 | `Agentes/RepairAgent.cs:15–30` `Reparos` e `:167` | especialistas e abertura da edição | "cada reparador só propõe para as falhas da sua especialidade; o mais barato vence" |
| 11 | `Movimento/BuscaAEstrela.cs:107` `Sucessores`, `:134` `TemEmbalo`, `:146` `Deslizar` | modelo de movimento | "salto com embalo e deslize agachado foram pedidos no parecer; a validação passou de 21 para 24 de 30" |
| 12 | `Runtime/Experimentos.cs` `Planejar` | as condições dos 5 experimentos | "todas as estratégias recebem o mesmo subconjunto por semente, então a comparação é pareada" |

## 4. Demonstração (4 min)

Rode `bash ferramentas/demo-final.sh` e comente cada passo. Os quatro primeiros itens são os que o
parecer pediu:

| Passo | O que aparece | O que dizer |
|---|---|---|
| 2 · Reconsideração BDI | `culpa_costura(2)`, `reconsideracao`, `recuar_por_culpa_da_costura`, `nivel.recuar` | dois muros falham na entrada do slot 2 → o arquiteto **infere** que a culpa é da saída baixa do slot 1 → **abandona** o reparo → recua e troca o slot 1 por uma escada |
| 3 · Negociação de reparo | `Cfp` para 3 reparadores, 2 `Propose` e 1 `Refuse`, aprovação do curador, `AcceptProposal`, reserva, `commit`, `RejectProposal` | o buraco de 8 colunas é maior que o pulo; a costura propõe estreitar para 4 (4 tiles), a pipeline do TCC propõe 22 tiles; vence a mais barata |
| 4 · Falha recuperada | `falha.perda` da única proposta, Contract Net vazio, `plano.falhou`, recuo do slot 3, outro reparo, `sucesso: True` | 8% das mensagens se perdem e 20% duplicam; a proposta se perdeu, o plano falhou, o **tratador de falha** recuou e o sistema achou outro caminho |
| 5 · Benefício da cooperação | E0 2/10, E1 5/10, **E2 10/10** com o mesmo orçamento | "com 30 sementes: 100% × 40% (16 chunks) e 100% × 13% (24 chunks)" |
| 6 · Renegociação | testes `Ren_*` e a linha E2 100% × E2-r 0% | ablação: sem a renegociação, o treetop com pool pequeno não monta |
| 7 · Integridade | testes `Int_*` | os testes adversariais pedidos no parecer |
| 8 · Reprodutibilidade | a mesma assinatura do trace duas vezes | execução determinística, independente do idioma da máquina |

Se der tempo, abra `teste-cego/teste-cego.html` e mostre uma tela do teste cego.

## 5. Resultados e limitações (2 min)

- **Figura RQ1**: com o mesmo orçamento, E2 98,9%, E1 90,0%, E2-a 38,5%. A cooperação ajuda em pools
  brutos e pequenos e não faz diferença em pools fartos e reparados.
- **RQ2**: E1 só monta quando pode editar muito; E2 monta escolhendo e ordenando, com mediana de 0
  tiles editados. Com edição ilimitada, E1 tem KL melhor, porque reescreve ~261 tiles a mais.
- **RQ3**: com limiar estrito e sem negociação, a montagem vai a 0%; com negociação, 97–100%. A
  negociação **não** melhora o estilo medido pelo KL.
- **Limite principal**: o C2ST distingue todas as estratégias dos originais, e no teste cego os 7
  participantes apontaram o original em cerca de 3 de cada 4 telas (75–77%), sem diferença entre
  estratégias. O estilo é limitado pelos chunks do gerador. Diga também que a amostra é pequena.

## 6. Fechamento (30 s)

- O código foi escrito com assistência extensa de IA (Claude Code). O `USO_DE_IA.md` registra o que foi
  gerado, o que foi verificado e as decisões tomadas pelo autor.
- Diga uma decisão sua de projeto: por exemplo, a escolha de manter e_max = 10 (preservar o que o
  gerador produziu) mesmo sabendo que E1 ganha em KL com edição livre.
