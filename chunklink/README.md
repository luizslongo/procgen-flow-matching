# ChunkLink — DSM4: sistema final, experimentos e análise

Entrega DSM4 da disciplina **INE5628 — Sistemas Multiagentes** (UFSC, 2026.2, Prof. Rafael Luiz Cancian).
Autor: Luiz Gabriel Slongo.

[![ChunkLink](https://github.com/luizslongo/procgen-flow-matching/actions/workflows/chunklink.yml/badge.svg?branch=chunklink)](https://github.com/luizslongo/procgen-flow-matching/actions/workflows/chunklink.yml?query=branch%3Achunklink)
Código público na branch [`chunklink`](https://github.com/luizslongo/procgen-flow-matching/tree/chunklink/chunklink)
do repositório do TCC. Ver [Integração contínua](#integração-contínua).

**ChunkLink** é um Sistema Multiagente que monta níveis completos de Super Mario Bros a partir dos *chunks*
gerados pelo modelo de *Conditional Flow Matching* do meu TCC. O objetivo final é uma imagem PNG do nível
montado que, ao lado de um nível original do mesmo bioma renderizado pelo mesmo renderizador, não
possa ser distinguida dele, e que seja jogável.

Sete agentes cooperam:

- o **arquiteto** (BDI), que monta o nível slot a slot;
- o **curador** (BDI), que zela pelo estilo e pelas normas;
- dois **jogadores** (busca A*), que testam a jogabilidade;
- três **reparadores**, que disputam reparos num Contract Net.

**Resultado em uma frase.** Com o mesmo orçamento de edição para todas as estratégias, o ChunkLink
monta níveis jogáveis em 98,9% de 540 execuções, contra 90,0% do baseline centralizado e 38,5% da
mesma arquitetura sem cognição. Os níveis, porém, **ainda são distinguíveis dos originais**: por um
classificador automático e, no teste cego, por 7 participantes, que apontaram o original em cerca de 3
de cada 4 telas (ver o [relatório](docs/RELATORIO.md) §8 e [Limitações](#limitações)).

## Entregáveis da DSM4

| Item do enunciado | Onde está |
|---|---|
| Código e configurações | `src/`, `tests/`, `ChunkLink.sln`, `Directory.Build.props`, `Dockerfile`, `.github/workflows/chunklink.yml` (na branch) |
| README reprodutível | este arquivo ([Como reproduzir](#como-reproduzir)) |
| Relatório técnico | [`docs/RELATORIO.md`](docs/RELATORIO.md) e `DSM4_ChunkLink_LuizSlongo_relatorio.pdf` |
| Diagramas | [`docs/diagramas/`](docs/diagramas) (arquitetura, ciclo BDI, P2, P3, reconsideração; `.mmd`, `.svg`, `.png`) |
| Testes e cenários experimentais | 82 testes xUnit (`tests/`); cenário controlado (`depurar`); 5 experimentos (`experimento --nome …`) |
| Dados e resultados | `dados/resultados/*.csv` (14 940 execuções); `analise/saida/` (tabelas, figuras, C2ST) |
| Teste cego com participantes | `teste-cego/` (HTML, gabarito, [instruções](teste-cego/LEIAME.md) e as 7 respostas); análise em `analise/teste_cego.py` → `analise/saida/teste_cego.md` |
| Vídeo explicativo | arquivo separado, fora do zip; roteiro em [`docs/ROTEIRO_VIDEO.md`](docs/ROTEIRO_VIDEO.md) |
| Demonstração | [`ferramentas/demo-final.sh`](ferramentas/demo-final.sh): negociação de reparo, reconsideração BDI, falha recuperada, benefício da cooperação |
| Uso de IA | [`USO_DE_IA.md`](USO_DE_IA.md) |

## Resposta ao parecer da DSM3

| Ponto do parecer | O que foi feito | Evidência |
|---|---|---|
| Conteúdo de mensagem mutável depois do envio | o barramento entrega uma **cópia profunda** (`Conteudos.Copiar`): grades clonadas, coleções somente leitura, `Diff` imutável | `Int_GradeAlterada…`, `Int_ListaAlterada…`, `Int_DiffNaoMuda…` |
| `AbrirEdicao` reservava colunas antes de validar o diff | `Diff.Invalidade` valida limites, tiles, origem e duplicatas **antes** de qualquer reserva; o curador também valida e recalcula o resultado a partir do diff, sem confiar no `Resultado` enviado | `Int_DiffInvalidoNaoReserva…` (4 casos), `Int_CuradorRecusaDiffInvalido…` |
| Testes de integração e adversariais | reparador defeituoso com diff fora da grade: proposta filtrada, nenhuma reserva presa, nível montado | `Int_ReparadorComDiffInvalido…` |
| ImageSharp 3.1.12 com alertas | **3.2.1**, sem alertas (Docker em *Debug*; licença opcional para *Release*) | `ChunkLink.Core.csproj`, `Dockerfile` |
| Experimentos com mais sementes, variações e pareamento; baselines comparáveis | 5 experimentos, 30 sementes, subconjuntos pareados, McNemar/Wilcoxon/Holm; **baselines com o mesmo orçamento de edição**, e à parte todos com edição livre | [`RELATORIO.md`](docs/RELATORIO.md) §7–§8 |
| Simulador: agachar, saltos longos, plataformas móveis | salto com embalo (alcance 7) e deslize agachado; validação 21/30 → **24/30**; plataformas móveis documentadas como limite | `Mov_SaltoDeCorrida…`, `Mov_MarioGrandeDesliza…`, RQ5 |
| Teste cego com participantes | ferramenta, gabarito separado, análise por participante, GEE, TOST e d′; **aplicado a 7 participantes** (252 julgamentos) | `teste-cego/`, `analise/saida/teste_cego.md`, RELATORIO §8.7 |
| Ablação da memória | experimento `memoria`: −31,8% de recuos nas execuções 2–5 (p = 4,5·10⁻⁸) | RQ4 |
| Apresentação final | roteiro de demonstração com os quatro pontos pedidos | `ferramentas/demo-final.sh` |

Os experimentos também revelaram uma **falha de coordenação**: o curador cedia, mas o arquiteto nunca
reapresentava os candidatos recusados por estilo, e no treetop com 10 chunks o E2 montava 0%. O
tratador novo `renegociar_estilo` corrigiu isso (100%), e a ablação **E2-r** mede o efeito
(`Ren_*`, RELATORIO §4 e §6.2).

## Requisitos para rodar

- **.NET 8 SDK**, ou só **Docker** (veja abaixo). O projeto não depende de rede, de GPU nem de
  serviço pago.
- **Código do TCC:** é compilado por *link*. A ordem de busca é:
  1. o *snapshot* em `tcc-vendor/`, que vem no zip da entrega;
  2. a pasta pai, quando o ChunkLink está dentro do repositório do TCC (branch `chunklink`);
  3. um clone de [luizslongo/procgen-flow-matching](https://github.com/luizslongo/procgen-flow-matching)
     ao lado desta pasta;
  4. `-p:TccDir=<caminho>/`.
- **Só para comandos com níveis reais (experimentos, montagem, C2ST, teste cego):**
  - o diretório `Processed` do [VGLC](https://github.com/TheVGLC/TheVGLC), que não é redistribuído;
  - para PNG e teste cego, os *sprites* gerados por `scripts/extract-sprites.py` do TCC.
- **Análise estatística:** Python 3.11+ com `pip install -r analise/requirements.txt` (numpy, scipy,
  pandas, matplotlib, scikit-learn, statsmodels).

## Como reproduzir

```bash
# sem .NET instalado: compila e roda os 82 testes no build da imagem, depois o cenário controlado
docker build -t chunklink . && docker run --rm chunklink depurar

# com .NET 8
dotnet build ChunkLink.sln
dotnet test                                                  # 82 testes, ~3 s

# cenário controlado: narrativa cognitiva + trace JSONL (assinatura A28FE5A04937194E)
dotnet run --project src/ChunkLink.Cli -- depurar --trace saida/depuracao/trace.jsonl
#   … com falhas de entrega injetadas, ou com memória persistente
dotnet run --project src/ChunkLink.Cli -- depurar --perder 0.08 --duplicar 0.2 --semente 3
dotnet run --project src/ChunkLink.Cli -- depurar --memoria saida/memoria.db

# demonstração final, passo a passo (os 4 pontos pedidos no parecer)
bash ferramentas/demo-final.sh --preparar && bash ferramentas/demo-final.sh
```

**Experimentos e análise** (`VGLC` = caminho de `TheVGLC/Super Mario Bros/Processed`):

```bash
for n in cooperacao orcamento aceitacao memoria movimento; do
  dotnet run --project src/ChunkLink.Cli -- experimento --nome $n --vglc "$VGLC" --sementes 30 --saida dados/resultados
done                                                         # 14 940 execuções, ~4 min, CSV determinístico
dotnet run --project src/ChunkLink.Cli -- classificar-chunks --saida dados/resultados/chunks.csv
python analise/analisar.py                                   # → analise/saida/resultados.md, figuras/, tabelas/
python analise/c2st.py --vglc "$VGLC"                        # → analise/saida/c2st.md
```

**Teste cego** (instruções completas em [`teste-cego/LEIAME.md`](teste-cego/LEIAME.md)):

```bash
dotnet run --project src/ChunkLink.Cli -- teste-cego --vglc "$VGLC" --sprites "<procgen-flow-matching>/sprites" --saida teste-cego
# participantes abrem teste-cego/teste-cego.html e devolvem o CSV; coloque-os em teste-cego/respostas/
python analise/teste_cego.py                                 # → analise/saida/teste_cego.md
```

**Outros comandos:**

```bash
dotnet run --project src/ChunkLink.Cli -- validar-movimento --vglc "$VGLC"         # simulador × originais (24/30)
dotnet run --project src/ChunkLink.Cli -- montar --pool dados/pool/treetop/reparado --vglc "$VGLC" \
    --bioma treetop --original mario-1-3 --sprites "<…>/sprites" --saida saida/treetop  # PNG + par cego
dotnet run --project src/ChunkLink.Cli -- comparar --pool dados/pool/overworld/bruto --vglc "$VGLC" --bioma overworld
dotnet run --project src/ChunkLink.Cli -- lote --pool dados/pool/overworld/bruto --vglc "$VGLC" --bioma overworld \
    --sementes 10 --tamanho 16                               # --orcamento livre reproduz a comparação da DSM3
```

`comparar` e `lote` dão aos baselines o mesmo orçamento de edição do ChunkLink, a menos que se passe
`--orcamento livre`.

Os exemplos em `exemplos/` foram gerados por `ferramentas/gerar-exemplos.sh`:

| Pasta ou arquivo | Conteúdo |
|---|---|
| `depuracao/` | cenário controlado: narrativa e *trace* |
| `falhas/` | cenário com duplicação e perda de mensagens, e as taxas de sucesso |
| `memoria/` | três execuções reais compartilhando a memória |
| `validacao-movimento.txt` | os originais completáveis por perfil |
| `montagem-*/` | nível em ASCII e PNG, par cego com gabarito, métricas e *trace* |
| `comparacao-baselines.txt` | uma execução por bioma, mesmo orçamento para todos |
| `lote-*/` | 10 sementes por bioma e condição |

Os PNGs e o `teste-cego.html` usam os *sprites* do jogo (gráficos da Nintendo). Eles estão no pacote
somente para avaliação acadêmica, seguindo a política do repositório do TCC, e não devem ser
redistribuídos.

O zip da entrega é gerado por `ferramentas/empacotar.sh`; os diagramas, por
`node ferramentas/diagramas.mjs`; o PDF do relatório, por `node ferramentas/relatorio.mjs`.

## Integração contínua

O *workflow* [`chunklink.yml`](https://github.com/luizslongo/procgen-flow-matching/actions/workflows/chunklink.yml?query=branch%3Achunklink)
roda no GitHub Actions a cada push na branch `chunklink`, sem nada instalado na máquina de quem
avalia:

1. compila e roda os 82 testes;
2. executa o cenário controlado, o cenário com falhas de entrega injetadas e a demonstração final
   (sem os passos que exigem o VGLC);
3. refaz a análise estatística (`analisar.py`) a partir dos CSVs versionados em `dados/resultados/`;
4. gera o zip da entrega, constrói a imagem Docker a partir dele (o *build* roda os testes de novo)
   e executa o cenário dentro do contêiner.

Na página de cada execução ficam o resumo, os resultados dos testes (`.trx`), os *traces*, as tabelas
e figuras da análise e o zip da entrega para download. Na branch pública não são publicados os PNGs
de `exemplos/` e o HTML do teste cego (têm sprites da Nintendo), nem o gabarito e as respostas do teste
cego, que vão só no zip da entrega.

## Resultados

Detalhes, tabelas completas e testes estatísticos: [`docs/RELATORIO.md`](docs/RELATORIO.md) §8 e
[`analise/saida/resultados.md`](analise/saida/resultados.md).

| Pergunta | Resposta curta |
|---|---|
| RQ1 — a cooperação monta mais, com o mesmo orçamento? | E2 98,9% · E1 90,0% · E2-r 81,1% · E0 49,3% · E2-a 38,5%. A vantagem está nos pools brutos e pequenos; em pools fartos e reparados, todas empatam |
| RQ2 — jogabilidade × fidelidade × orçamento | E1 depende de editar muito (degrau em e_max ≈ 50); E2 monta sem editar (mediana 0 tiles). Com edição ilimitada, E1 empata em montagem e tem KL **melhor**, reescrevendo ~261 tiles a mais |
| RQ3 — o critério do curador bloqueia soluções? | com limiar estrito e sem negociação (E2-a), 0% em vários cenários; E2 cede e monta 97–100%. A negociação não melhora o KL |
| RQ4 — a memória ajuda? | −31,8% de recuos; −1,2% de mensagens |
| RQ5 — o simulador muda a classificação? | 3 de 360 classificações mudaram; E1 é sensível ao modelo por dependência de caminho, E2 não |
| C2ST — um classificador distingue? | sim, para todas as estratégias (74–95%); E2 tem a menor acurácia no overworld e no treetop |
| Teste cego com pessoas (7 participantes, um deles o autor) | acertaram o original em 75% (E0), 76% (E1) e 77% (E2) das telas: tendem a distinguir, sem diferença entre estratégias. Amostra pequena: não permite afirmar equivalência nem diferença no nível do participante (p = 0,078) |

## Estrutura

```text
ChunkLink/
├── src/ChunkLink.Core/
│   ├── Agentes/        LevelArchitect e Curator (BDI), Playtester, Repair, Parametros, Mundo
│   ├── Ambiente/       Grade, Pool, Corpus, Nível (autorizações, reservas, edição, commit, validação de diff)
│   ├── Bdi/            interpretador BDI (crenças, desejos, intenções, planos, reconsideração)
│   ├── Comunicacao/    mensagens, credenciais, política por papel, MessageBus (cópia defensiva), Tracer
│   ├── Estilo/         conhecimento de estilo do curador (KL 2×2, costura, cópia)
│   ├── Memoria/        memória episódica persistente (SQLite, TTL em execuções)
│   ├── Movimento/      modelo de movimento (embalo, agachar, quebrar, pisar) e jogador A*
│   └── Runtime/        sistema, baselines, experimentos, contagens coletivas, cenário controlado,
│                       renderização, teste cego
├── src/ChunkLink.Cli/  depurar, montar, comparar, lote, experimento, classificar-chunks, teste-cego,
│                       validar-movimento, importar-pool
├── tests/              82 testes xUnit
├── dados/              geração bruta do TCC (logs), pools congelados por bioma, resultados/ dos experimentos
├── analise/            analisar.py (RQ1–RQ5), c2st.py, teste_cego.py, saida/
├── teste-cego/         HTML do teste, gabarito.json, LEIAME.md, respostas/
├── docs/               RELATORIO, ARQUITETURA, PROTOCOLOS, PROTOCOLO_EXPERIMENTAL, EVIDENCIAS_DSM3,
│                       ROTEIRO_VIDEO, diagramas/
├── exemplos/           saídas dos comandos acima
├── ferramentas/        demo-final.sh, empacotar.sh, gerar-exemplos.sh, diagramas.mjs, relatorio.mjs
├── Dockerfile          verificação independente dos testes, sem .NET
├── CHECKPOINTS.md      registro progressivo CP1–CP13
└── USO_DE_IA.md
```

## Limitações

1. **Os níveis montados ainda são distinguíveis dos originais** pelo C2ST, em todas as estratégias.
   O estilo é limitado pelo conteúdo dos chunks do gerador; a negociação do curador evita bloqueios,
   mas quase não altera o KL global.
2. **Movimento discreto:** sem plataformas móveis (o VGLC não as representa) nem física contínua. Por
   isso, 6 de 30 combinações nível original × perfil (os três níveis com plataformas móveis) não são
   completáveis no simulador.
3. **Comparação com E1:** mesmo com o orçamento igualado, E1 faz playtests ilimitados do prefixo
   inteiro e E2 tem conhecimento de estilo e recuo. Essas diferenças estão explícitas no relatório
   §7.2, e as ablações E2-a e E2-r isolam os mecanismos cognitivos.
4. **Um único lote de chunks por bioma** (30 chunks); outro lote do gerador pode mudar as taxas.
5. **Interpretador BDI mínimo e runtime de um processo:** sem semântica AgentSpeak completa e sem
   distribuição. Credenciais protegem contra erro e mau uso dentro do processo, não contra código
   arbitrário com acesso à memória.
6. **Teste cego com só 7 participantes** (de conveniência, incluindo o autor), contra os ~38 previstos
   para testar equivalência: o resultado é uma estimativa com IC largo. Sem o autor, os resultados
   praticamente não mudam.

## Autoria e uso de IA

Ver [`USO_DE_IA.md`](USO_DE_IA.md).
