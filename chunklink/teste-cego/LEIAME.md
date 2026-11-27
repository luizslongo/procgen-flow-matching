# Teste cego com participantes

Instrumento da RQ6 (relatório §8.7). O participante vê pares de trechos de fases, um original do jogo
e outro montado por E0, E1 ou E2, e aponta qual é o original.

## Arquivos

| Arquivo | Para quem | Conteúdo |
|---|---|---|
| `teste-cego.html` | participantes | página autocontida (~1 MB, sem rede): 30 formulários de 36 telas |
| `gabarito.json` | **só o pesquisador** | qual lado é o original em cada tela, a estratégia, o bioma e a origem de cada janela |
| `respostas/` | pesquisador | um CSV por participante (criar a pasta) |

O HTML **não** contém o gabarito: as imagens têm ids opacos e embaralhados. Não envie o
`gabarito.json` aos participantes.

## Como aplicar

1. Dê a cada participante um **código diferente**: `01`, `02`, `03`… O código escolhe o formulário
   (`01` → formulário 1, …, `31` → formulário 1 de novo). Códigos em sequência garantem que os
   formulários se repitam igualmente.
2. Envie o `teste-cego.html` (por e-mail, mensagem ou pendrive). O participante abre no navegador do
   computador; no celular funciona, mas as imagens ficam pequenas.
3. O participante informa o código e quanto já jogou *Super Mario Bros.*, responde às 36 telas (≈ 10
   min) e, no fim, clica em **Baixar respostas** (ou copia o texto) e devolve o arquivo.
4. Salve cada CSV em `teste-cego/respostas/`. O nome do arquivo não importa.

Texto sugerido para o convite:

> Estou avaliando um sistema que monta fases de Super Mario para a disciplina de Sistemas
> Multiagentes da UFSC. São 36 telas, cerca de 10 minutos: em cada uma, você aponta qual de dois trechos
> é de uma fase original. Não precisa saber jogar. Abra o arquivo anexo no navegador, use o código
> **NN** e, no fim, me mande o arquivo de respostas. Nenhum dado pessoal é coletado.

## Cuidados

- **Uso acadêmico.** As imagens usam os gráficos do jogo (Nintendo). Envie o HTML só a participantes
  do estudo; não publique.
- **Privacidade (RS05).** O CSV guarda apenas o código, a experiência declarada, as escolhas, a
  confiança e o tempo por tela. Não peça nome nem e-mail no código.
- **Não explique** como os níveis são montados antes do teste nem dê dicas sobre o que diferencia os
  trechos.
- **Uma resposta por pessoa.** Se alguém refizer o teste, descarte a segunda tentativa.

## Análise

```bash
python analise/teste_cego.py --gabarito teste-cego/gabarito.json --respostas teste-cego/respostas
```

A saída vai para `analise/saida/teste_cego.md`: acerto por estratégia com IC, GEE por participante,
TOST com margem de ±10 pp, d′, recortes por bioma e por experiência. Copie a tabela para o relatório
(§8.7).

Para testar o pipeline antes de haver respostas, use dados simulados numa pasta **separada**:

```bash
python analise/teste_cego.py --simular 20 --saida-simulacao /tmp/sim
python analise/teste_cego.py --respostas /tmp/sim --saida /tmp/sim.md
```

As respostas simuladas são marcadas `SIMULADO`, e o relatório gerado avisa isso no topo.

## Tamanho da amostra

Para **afirmar** equivalência (acerto entre 40% e 60%) são precisos cerca de 450 julgamentos por
estratégia, ou ~38 participantes (`docs/PROTOCOLO_EXPERIMENTAL.md` §3). Com menos, o resultado é
reportado como estimativa com intervalo de confiança. A comparação **entre** estratégias (E2 engana
mais que E1?) precisa de menos gente.

## Regerar

```bash
dotnet run --project src/ChunkLink.Cli -- teste-cego --vglc "$VGLC" --sprites "<procgen-flow-matching>/sprites" \
    --saida teste-cego [--formularios 30] [--repeticoes 4] [--semente 2026]
```

A mesma semente gera o mesmo HTML e o mesmo gabarito. Se você regerar com outra semente depois de
começar a coleta, as respostas antigas deixam de corresponder ao gabarito: a análise recusa respostas
de outra versão.
