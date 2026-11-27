#!/usr/bin/env bash
# Roteiro da demonstração final (DSM4). Cobre os quatro pontos pedidos no parecer da DSM3:
#   (1) negociação de reparo, (2) reconsideração BDI, (3) falha recuperada pelo protocolo,
#   (4) benefício da cooperação — e mais a renegociação e a integridade das mensagens.
# Cada passo espera [Enter] e diz em qual arquivo está o código que produz o que aparece na tela.
#
#   bash ferramentas/demo-final.sh --preparar   # antes: compila (os passos usam --no-build)
#   bash ferramentas/demo-final.sh              # durante a apresentação ou a gravação do vídeo
#
# VGLC="/caminho/Processed" aponta outro diretório de níveis originais (passo 5).
set -uo pipefail

RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
VGLC="${VGLC:-/mnt/c/Users/luizg/Desktop/kk-digital-docker/TCC/TheVGLC/Super Mario Bros/Processed}"
SAIDA="$RAIZ/saida/demo-final"
cd "$RAIZ"

cli() { dotnet run --project src/ChunkLink.Cli --no-build -- "$@"; }
passo() {
    echo
    printf '\033[1;33m━━ %s ━━\033[0m\n' "$1"
    [[ -n "${2:-}" ]] && printf '\033[0;36m   código: %s\033[0m\n' "$2"
    [[ "${AUTO:-0}" == 1 ]] || read -r -p "[Enter para executar] " _
}
mostrar() { grep -E "$1" "$2" | cut -c1-200; }

if [[ "${1:-}" == "--preparar" ]]; then
    dotnet build ChunkLink.sln -nologo -v q && echo "pronto: compilado"
    exit
fi
mkdir -p "$SAIDA"

passo "0 · Suíte de testes (82 testes, offline)" "tests/ChunkLink.Tests/"
dotnet test --no-build -nologo 2>&1 | tail -n 1

passo "1 · Cenário controlado: execução nominal" "src/ChunkLink.Core/Runtime/CenarioControlado.cs"
cli depurar --trace "$SAIDA/trace.jsonl" > "$SAIDA/nominal.txt"
mostrar "^(sucesso|sequência|tiles editados|assinatura)" "$SAIDA/nominal.txt"
sed -n '/^Nível montado:/,/^$/p' "$SAIDA/nominal.txt"

passo "2 · Reconsideração BDI: duas falhas na costura → crença inferida → abandona a intenção → recua" \
      "LevelArchitectAgent.cs (InferirCostura, Reconsiderar, plano recuar_por_culpa_da_costura → Recuar); Bdi/MotorBdi.cs"
mostrar "culpa_costura\(2\) =|reconsideracao|recuar_por_culpa|nivel\.recuar" "$SAIDA/nominal.txt"

passo "3 · Negociação de reparo (Contract Net P3 + aprovação P4 + reserva/commit no Nível)" \
      "LevelArchitectAgent.cs (RepararSlot); RepairAgent.cs; CuratorAgent.cs (DecidirAprovacao); Ambiente/Nivel.cs (AbrirEdicao, Commit)"
mostrar "Cfp →|Propose →|Refuse →.*reparo|cn\.propostas|aprov:reparo|AcceptProposal|RejectProposal|nivel\.reserva|nivel\.commit" "$SAIDA/nominal.txt"

passo "4 · Falha recuperada: perda de 8% e duplicação de 20% das mensagens (semente 3)" \
      "Comunicacao/Mensagens.cs (InjetorFalhas); Agentes/Base.cs (Receber: dedupe); LevelArchitectAgent.cs (PedirComReenvio, tratadores -!preencher)"
cli depurar --perder 0.08 --duplicar 0.2 --semente 3 --trace "$SAIDA/trace-falhas.jsonl" > "$SAIDA/falhas.txt"
echo "mensagens perdidas: $(grep -c 'falha.perda' "$SAIDA/falhas.txt") · duplicatas descartadas: $(grep -c 'msg.duplicada' "$SAIDA/falhas.txt") · reenvios: $(grep -c '"tipo":"reenvio"' "$SAIDA/trace-falhas.jsonl")"
mostrar "falha\.perda: \{\"id\":107|reparo:4:1\",\"falha|reparo:3:2\",\"falha|plano\.falhou.*contract_net|slot_reaberto\":3|nivel\.commit" "$SAIDA/falhas.txt"
mostrar "^(sucesso|sequência|tiles editados)" "$SAIDA/falhas.txt"
echo "→ a única proposta do Contract Net se perdeu; o plano falhou, o tratador recuou o slot 3 e outro reparo (folga) fechou o nível."

passo "5 · Benefício da cooperação: mesmo orçamento de edição para todos, 10 sementes, pool bruto (16 chunks)" \
      "Runtime/SistemaChunkLink.cs (Baselines.E0/E1, OrcamentoEdicao); Cli/Program.cs (lote)"
if [[ -d "$VGLC" ]]; then
    cli lote --pool dados/pool/overworld/bruto --vglc "$VGLC" --bioma overworld --sementes 10 --tamanho 16 --saida "$SAIDA/lote" | sed -n '1,8p'
else
    echo "(VGLC não encontrado em $VGLC)"
fi
echo; echo "30 sementes (analise/saida/resultados.md, RQ1, orçamento padrão):"
grep -E "^\| overworld \| bruto \| (16|24) \|" analise/saida/resultados.md | head -2

passo "6 · Renegociação de estilo (DSM4): sem ela, o arquiteto desiste de candidatos que o curador já aceitaria" \
      "LevelArchitectAgent.cs (tratador renegociar_estilo); TestesIntegridade.cs (Ren_*)"
dotnet test --no-build -nologo --logger "console;verbosity=normal" --filter "FullyQualifiedName~Ren_" 2>&1 | grep -E "^\s+Passed |^\s+Failed "
echo "30 sementes, treetop, pool reparado de 10 chunks — montagem E2 × E2-r (sem renegociação):"
grep -A40 "Pareado E2 × E2-r" analise/saida/resultados.md | grep -E "treetop \| reparado \| 10 \| padrao"

passo "7 · Integridade (parecer da DSM3): cópia defensiva, diff inválido não reserva colunas, curador recalcula o resultado" \
      "Comunicacao/Mensagens.cs (Conteudos.Copiar); Ambiente/Nivel.cs (Diff.Invalidade, AbrirEdicao); TestesIntegridade.cs"
dotnet test --no-build -nologo --logger "console;verbosity=normal" --filter "FullyQualifiedName~Int_" 2>&1 | grep -E "^\s+Passed |^\s+Failed "

passo "8 · Reprodutibilidade: mesma execução, mesma assinatura do trace" "Runtime/SistemaChunkLink.cs (Executar, cultura invariante)"
grep "assinatura" "$SAIDA/nominal.txt"
cli depurar --trace "$SAIDA/trace-2.jsonl" | grep "assinatura"

echo; echo "saídas em $SAIDA/"
