using System.Text;
using System.Text.Json;
using c2_pcg.flowMatchingDataloader;
using ChunkLink.Ambiente;

namespace ChunkLink.Runtime;

// Teste cego com participantes (DSM4, parecer da DSM3): gera um HTML autocontido com formulários de
// escolha forçada entre duas janelas de 84 colunas (3 chunks), uma de um nível original do VGLC e
// outra de um nível montado por E0, E1 ou E2. O HTML não contém o gabarito: ele vai para
// gabarito.json, lido só pela análise (analise/teste_cego.py).
//
// Cada formulário tem a mesma composição (estratégias × biomas × repetições), em ordem e lados
// sorteados; o participante recebe um formulário pelo código. Bordas dos níveis (8 colunas iniciais
// e 24 finais, onde ficam o castelo e a bandeira dos originais) ficam de fora nos dois lados.
public sealed record ConfigTesteCego(
    string DirVglc, string DirNiveis, string DirSprites, string Saida,
    int Formularios = 30, int RepeticoesPorCelula = 4, int JanelasPorCelula = 12, int Semente = 2026,
    int TamanhoTile = 12);

public static class TesteCego
{
    public const int Largura = 84;
    private const int MargemInicio = 8, MargemFim = 24;
    public static readonly string[] Estrategias = { "E0", "E1", "E2" };

    // Originais por bioma: os mesmos do C2ST (analise/c2st.py).
    public static readonly IReadOnlyDictionary<string, string[]> Originais = new Dictionary<string, string[]>
    {
        ["overworld"] = new[] { "1-1", "2-1", "3-1", "4-1", "5-1", "6-1", "6-2", "7-1", "8-1" },
        ["underground"] = new[] { "1-2", "4-2" },
        ["treetop"] = new[] { "1-3", "3-3", "5-3", "6-3" },
    };

    private sealed record JanelaImagem(string Id, string Bioma, string Fonte, string Nivel, int X, TileMap Mapa);

    public static (int Imagens, int Formularios, long Bytes) Gerar(ConfigTesteCego c)
    {
        var rng = new Random(c.Semente);
        var banco = new List<JanelaImagem>();
        foreach (var (bioma, nomes) in Originais)
        {
            var b = Enum.Parse<BiomeTypeEnum>(bioma, true);
            // Originais: todas as janelas possíveis com passo de 14 colunas; sorteia até JanelasPorCelula.
            var candidatas = nomes.SelectMany(n =>
            {
                var mapa = Grade.DeAscii(File.ReadAllLines(Path.Combine(c.DirVglc, $"mario-{n}.txt")).Where(l => l.Length > 0).ToList(), b);
                return Posicoes(mapa.Width, 14).Select(x => (n, x, mapa));
            }).OrderBy(_ => rng.Next()).Take(c.JanelasPorCelula).ToList();
            foreach (var (n, x, mapa) in candidatas)
                banco.Add(new JanelaImagem("", bioma, "original", $"mario-{n}", x, Grade.Janela(mapa, x, Largura)));

            foreach (var e in Estrategias)
            {
                string dir = Path.Combine(c.DirNiveis, bioma, e);
                var arquivos = Directory.GetFiles(dir, "*.txt").OrderBy(f => f, StringComparer.Ordinal).ToList();
                if (arquivos.Count == 0) throw new FileNotFoundException($"nenhum nível montado em {dir}");
                foreach (var f in arquivos.OrderBy(_ => rng.Next()).Take(c.JanelasPorCelula))
                {
                    var mapa = Grade.DeAscii(File.ReadAllLines(f).Where(l => l.Length > 0).ToList(), b);
                    var pos = Posicoes(mapa.Width, 1).ToList();
                    int x = pos[rng.Next(pos.Count)];
                    banco.Add(new JanelaImagem("", bioma, e, Path.GetFileNameWithoutExtension(f), x, Grade.Janela(mapa, x, Largura)));
                }
            }
        }
        // Ids opacos e embaralhados: a ordem no HTML não revela a fonte.
        banco = banco.OrderBy(_ => rng.Next()).Select((j, i) => j with { Id = $"i{i:D3}" }).ToList();

        // Renderiza cada janela com o renderizador do TCC (mesmos sprites para originais e montados).
        var imagens = new Dictionary<string, string>();
        string tmp = Path.Combine(Path.GetTempPath(), "chunklink-cego-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(tmp);
        try
        {
            foreach (var j in banco)
            {
                string png = Path.Combine(tmp, j.Id + ".png");
                Renderizacao.RenderizarNivel(j.Mapa, c.DirSprites, png, c.TamanhoTile);
                imagens[j.Id] = Convert.ToBase64String(File.ReadAllBytes(png));
            }
        }
        finally
        {
            Directory.Delete(tmp, recursive: true);
        }

        // Formulários: cada célula (estratégia × bioma) aparece RepeticoesPorCelula vezes.
        var formularios = new List<object>();
        var gabarito = new List<object>();
        for (int f = 1; f <= c.Formularios; f++)
        {
            var ensaios = new List<(string Bioma, string Estrategia, JanelaImagem Original, JanelaImagem Montada, bool OriginalEmA)>();
            foreach (var bioma in Originais.Keys)
            {
                var originais = banco.Where(j => j.Bioma == bioma && j.Fonte == "original").OrderBy(_ => rng.Next()).ToList();
                int k = 0;
                foreach (var e in Estrategias)
                {
                    var montadas = banco.Where(j => j.Bioma == bioma && j.Fonte == e).OrderBy(_ => rng.Next()).Take(c.RepeticoesPorCelula);
                    foreach (var m in montadas)
                        ensaios.Add((bioma, e, originais[k++ % originais.Count], m, rng.Next(2) == 0));
                }
            }
            ensaios = ensaios.OrderBy(_ => rng.Next()).ToList();
            formularios.Add(ensaios.Select(t => new[]
            {
                t.OriginalEmA ? t.Original.Id : t.Montada.Id, t.OriginalEmA ? t.Montada.Id : t.Original.Id,
            }).ToList());
            gabarito.AddRange(ensaios.Select((t, i) => (object)new
            {
                formulario = f, ensaio = i + 1, bioma = t.Bioma, estrategia = t.Estrategia,
                original = t.OriginalEmA ? "A" : "B",
                imagem_original = t.Original.Id, imagem_montada = t.Montada.Id,
                fonte_original = $"{t.Original.Nivel}@{t.Original.X}", fonte_montada = $"{t.Montada.Nivel}@{t.Montada.X}",
            }));
        }

        Directory.CreateDirectory(c.Saida);
        var json = new JsonSerializerOptions { WriteIndented = false };
        string html = Modelo
            .Replace("/*IMAGENS*/", JsonSerializer.Serialize(imagens, json))
            .Replace("/*FORMULARIOS*/", JsonSerializer.Serialize(formularios, json))
            .Replace("/*VERSAO*/", JsonSerializer.Serialize($"dsm4-s{c.Semente}", json));
        string arquivoHtml = Path.Combine(c.Saida, "teste-cego.html");
        File.WriteAllText(arquivoHtml, html, new UTF8Encoding(false));
        File.WriteAllText(Path.Combine(c.Saida, "gabarito.json"),
            JsonSerializer.Serialize(new
            {
                versao = $"dsm4-s{c.Semente}", largura = Largura, formularios = c.Formularios,
                imagens = banco.Select(j => new { id = j.Id, bioma = j.Bioma, fonte = j.Fonte, nivel = j.Nivel, x = j.X }),
                ensaios = gabarito,
            }, new JsonSerializerOptions { WriteIndented = true }));
        return (banco.Count, c.Formularios, new FileInfo(arquivoHtml).Length);
    }

    private static IEnumerable<int> Posicoes(int largura, int passo)
    {
        for (int x = MargemInicio; x + Largura <= largura - MargemFim; x += passo) yield return x;
    }

    // Página autocontida: sem rede, sem dependências; as respostas ficam na memória da página e
    // saem como CSV (baixar ou copiar) no fim.
    private const string Modelo = """
<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Teste cego ChunkLink</title>
<style>
  :root { --fundo: #f6f7f9; --texto: #1d2430; --suave: #5b6675; --borda: #d5dae1; --acento: #2b6cb0; --cartao: #fff; }
  @media (prefers-color-scheme: dark) {
    :root { --fundo: #14181f; --texto: #e6e9ee; --suave: #9aa5b4; --borda: #2c3440; --acento: #6aa5e8; --cartao: #1b2029; }
  }
  * { box-sizing: border-box; }
  body { margin: 0; font: 16px/1.5 system-ui, -apple-system, "Segoe UI", sans-serif; background: var(--fundo); color: var(--texto); }
  main { max-width: 1100px; margin: 0 auto; padding: 24px 16px 48px; }
  h1 { font-size: 1.5rem; margin: 0 0 8px; }
  p { margin: 8px 0; overflow-wrap: anywhere; }
  .suave { color: var(--suave); font-size: .92rem; }
  .cartao { background: var(--cartao); border: 1px solid var(--borda); border-radius: 10px; padding: 20px; margin: 16px 0; }
  label { display: block; margin: 10px 0 4px; font-weight: 600; }
  input, select { font: inherit; padding: 8px 10px; border: 1px solid var(--borda); border-radius: 6px; background: var(--fundo); color: var(--texto); width: 100%; max-width: 360px; }
  button { font: inherit; padding: 10px 18px; border-radius: 8px; border: 1px solid var(--acento); background: var(--acento); color: #fff; cursor: pointer; }
  button.secundario { background: transparent; color: var(--acento); }
  button:disabled { opacity: .45; cursor: default; }
  .par { display: grid; gap: 14px; }
  .opcao { border: 3px solid var(--borda); border-radius: 8px; padding: 6px; cursor: pointer; background: var(--cartao); }
  .opcao.marcada { border-color: var(--acento); }
  .opcao img { display: block; width: 100%; image-rendering: pixelated; }
  .opcao span { display: block; font-weight: 700; margin-bottom: 4px; }
  .confianca { display: flex; gap: 8px; flex-wrap: wrap; margin: 12px 0; }
  .confianca button { background: transparent; color: var(--texto); border-color: var(--borda); }
  .confianca button.marcada { border-color: var(--acento); color: var(--acento); font-weight: 700; }
  .barra { height: 6px; background: var(--borda); border-radius: 3px; overflow: hidden; margin: 8px 0 16px; }
  .barra div { height: 100%; background: var(--acento); width: 0; }
  textarea { width: 100%; height: 160px; font: 12px/1.4 ui-monospace, monospace; background: var(--fundo); color: var(--texto); border: 1px solid var(--borda); border-radius: 6px; }
  .acoes { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 12px; }
  [hidden] { display: none !important; }
</style>
</head>
<body>
<main>
  <section id="inicio">
    <h1>Qual trecho é de uma fase original?</h1>
    <p>Em cada tela aparecem dois trechos de fases de <em>Super Mario Bros.</em> Um deles foi tirado de uma fase original do jogo; o outro foi montado por um programa. Escolha o que você acha que é o <strong>original</strong> e diga quanta certeza tem.</p>
    <p class="suave">São cerca de 36 telas (uns 10 minutos). Não há tempo limite. Se não souber, escolha mesmo assim. No fim, a página gera um arquivo com suas respostas para você enviar ao pesquisador. Nenhum dado é enviado pela internet. Uso exclusivamente acadêmico (UFSC, INE5628); os gráficos do jogo pertencem à Nintendo.</p>
    <div class="cartao">
      <label for="codigo">Código de participante (recebido do pesquisador)</label>
      <input id="codigo" autocomplete="off" placeholder="ex.: 07">
      <label for="experiencia">Quanto você já jogou Super Mario Bros. (o original, de 1985)?</label>
      <select id="experiencia">
        <option value="">— escolha —</option>
        <option value="nunca">nunca joguei</option>
        <option value="pouco">joguei poucas vezes</option>
        <option value="muito">joguei muitas vezes</option>
      </select>
      <div class="acoes"><button id="comecar" disabled>Começar</button></div>
    </div>
  </section>

  <section id="ensaio" hidden>
    <div class="suave" id="progresso"></div>
    <div class="barra"><div id="barra"></div></div>
    <div class="par">
      <div class="opcao" data-lado="A"><span>A</span><img alt="trecho A"></div>
      <div class="opcao" data-lado="B"><span>B</span><img alt="trecho B"></div>
    </div>
    <p><strong>Quanta certeza você tem?</strong></p>
    <div class="confianca">
      <button data-c="1">chute</button><button data-c="2">alguma certeza</button><button data-c="3">muita certeza</button>
    </div>
    <div class="acoes"><button id="proximo" disabled>Próxima</button></div>
  </section>

  <section id="fim" hidden>
    <h1>Obrigado!</h1>
    <p>Baixe o arquivo de respostas e envie ao pesquisador (ou copie o texto abaixo e cole numa mensagem).</p>
    <div class="acoes"><button id="baixar">Baixar respostas (.csv)</button><button class="secundario" id="copiar">Copiar texto</button></div>
    <p class="suave" id="aviso"></p>
    <textarea id="csv" readonly></textarea>
  </section>
</main>
<script>
const IMAGENS = /*IMAGENS*/;
const FORMULARIOS = /*FORMULARIOS*/;
const VERSAO = /*VERSAO*/;
const $ = s => document.querySelector(s);
let participante = "", experiencia = "", formulario = 0, ensaios = [], i = 0, escolha = null, confianca = null, t0 = 0;
const respostas = [];

function validar() { $("#comecar").disabled = !($("#codigo").value.trim() && $("#experiencia").value); }
$("#codigo").addEventListener("input", validar);
$("#experiencia").addEventListener("change", validar);

// Formulário a partir do código: participantes com códigos diferentes recebem formulários diferentes.
function formularioDe(codigo) {
  const n = parseInt(codigo, 10);
  if (Number.isFinite(n) && n > 0) return ((n - 1) % FORMULARIOS.length) + 1;
  let h = 2166136261;
  for (const ch of codigo) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619) >>> 0; }
  return (h % FORMULARIOS.length) + 1;
}

$("#comecar").addEventListener("click", () => {
  participante = $("#codigo").value.trim().replace(/[;\n\r]/g, " ");
  experiencia = $("#experiencia").value;
  formulario = formularioDe(participante);
  ensaios = FORMULARIOS[formulario - 1];
  $("#inicio").hidden = true; $("#ensaio").hidden = false;
  mostrar();
});

function mostrar() {
  escolha = null; confianca = null;
  const [a, b] = ensaios[i];
  const imgs = document.querySelectorAll(".opcao img");
  imgs[0].src = "data:image/png;base64," + IMAGENS[a];
  imgs[1].src = "data:image/png;base64," + IMAGENS[b];
  document.querySelectorAll(".opcao, .confianca button").forEach(e => e.classList.remove("marcada"));
  $("#progresso").textContent = `Tela ${i + 1} de ${ensaios.length}`;
  $("#barra").style.width = `${100 * i / ensaios.length}%`;
  $("#proximo").disabled = true;
  t0 = performance.now();
  window.scrollTo(0, 0);
}

function atualizar() { $("#proximo").disabled = !(escolha && confianca); }
document.querySelectorAll(".opcao").forEach(e => e.addEventListener("click", () => {
  document.querySelectorAll(".opcao").forEach(x => x.classList.remove("marcada"));
  e.classList.add("marcada"); escolha = e.dataset.lado; atualizar();
}));
document.querySelectorAll(".confianca button").forEach(e => e.addEventListener("click", () => {
  document.querySelectorAll(".confianca button").forEach(x => x.classList.remove("marcada"));
  e.classList.add("marcada"); confianca = e.dataset.c; atualizar();
}));

$("#proximo").addEventListener("click", () => {
  respostas.push([VERSAO, participante, experiencia, formulario, i + 1, escolha, confianca, Math.round(performance.now() - t0)]);
  i++;
  if (i < ensaios.length) { mostrar(); return; }
  $("#ensaio").hidden = true; $("#fim").hidden = false;
  const csv = ["versao;participante;experiencia;formulario;ensaio;escolha;confianca;tempo_ms",
    ...respostas.map(r => r.join(";"))].join("\n") + "\n";
  $("#csv").value = csv;
});

$("#baixar").addEventListener("click", () => {
  const url = URL.createObjectURL(new Blob([$("#csv").value], { type: "text/csv" }));
  const a = document.createElement("a");
  a.href = url; a.download = `teste-cego-${participante.replace(/[^\w-]/g, "_")}.csv`;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
$("#copiar").addEventListener("click", async () => {
  try { await navigator.clipboard.writeText($("#csv").value); $("#aviso").textContent = "Copiado."; }
  catch { $("#csv").select(); $("#aviso").textContent = "Selecione o texto e copie com Ctrl+C."; }
});
</script>
</body>
</html>
""";
}
