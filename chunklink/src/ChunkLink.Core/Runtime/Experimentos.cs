using System.Collections.Concurrent;
using System.Globalization;
using c2_pcg.flowMatchingDataloader;
using ChunkLink.Agentes;
using ChunkLink.Ambiente;
using ChunkLink.Estilo;
using ChunkLink.Memoria;
using ChunkLink.Movimento;

namespace ChunkLink.Runtime;

// Uma condição experimental: o subconjunto do pool (bioma, tipo de pool, tamanho, semente) e os
// parâmetros da política de coordenação (orçamento de edição, limiar de aceitação do curador,
// modelo de movimento, memória). Todas as estratégias de uma condição rodam sobre o mesmo
// subconjunto de chunks, o que permite comparações pareadas.
public sealed record Condicao(
    string Experimento, string Bioma, string Pool, int Tamanho, int Semente, string Orcamento, int EMaxChunk, int EMaxNivel,
    double Limiar, string Modelo = "dsm4", bool Memoria = false, int Sequencia = 0);

public sealed record Execucao(Condicao C, string Estrategia, Metricas M, IReadOnlyList<int>? Coletivo, TileMap? Nivel);

// Laboratório: carrega pools e corpora uma vez e executa os experimentos da DSM4 em paralelo.
// Cada execução é independente e determinística; a saída é ordenada, então o CSV é reprodutível.
public sealed class Laboratorio
{
    public static readonly string[] Biomas = { "overworld", "underground", "treetop" };
    private static readonly Dictionary<string, string> Originais = new()
    {
        ["overworld"] = "mario-1-1", ["underground"] = "mario-1-2", ["treetop"] = "mario-1-3",
    };
    public const int Infinito = int.MaxValue / 4;

    private readonly Dictionary<(string Bioma, string Pool), PoolChunks> _pools = new();
    private readonly Dictionary<string, CorpusReferencia> _corpora = new();
    private readonly Dictionary<string, ConhecimentoEstilo> _estilos = new();
    private readonly Dictionary<string, int> _slots = new();

    public Laboratorio(string dirDados, string dirVglc)
    {
        foreach (var b in Biomas)
        {
            var bioma = Enum.Parse<BiomeTypeEnum>(b, true);
            foreach (var pool in new[] { "reparado", "bruto" })
                _pools[(b, pool)] = PoolChunks.Carregar(Path.Combine(dirDados, "pool", b, pool));
            _corpora[b] = CorpusReferencia.DoVglc(dirVglc, bioma);
            _estilos[b] = new ConhecimentoEstilo(_corpora[b]);
            _slots[b] = _corpora[b].Niveis.First(n => n.Nome == Originais[b]).Mapa.Width / Grade.LarguraChunk;
        }
    }

    public static IReadOnlyList<string> Nomes => new[] { "cooperacao", "orcamento", "aceitacao", "memoria", "movimento" };

    // ------------------------------------------------------------------ definição dos experimentos

    public static IEnumerable<(Condicao C, string[] Estrategias)> Planejar(string experimento, int sementes)
    {
        var s = Enumerable.Range(1, sementes);
        string[] todas = { "E0", "E1", "E2", "E2-a" };
        switch (experimento)
        {
            // RQ1: em que condições a cooperação (E2) e a cognição (E2 × E2-a) ajudam? Baselines com o
            // mesmo orçamento de edição do ChunkLink e, à parte, todos com edição livre.
            case "cooperacao":
                foreach (var b in Biomas) foreach (var pool in new[] { "reparado", "bruto" }) foreach (var t in new[] { 10, 16, 24 })
                foreach (var (nome, porChunk, nivel) in new[] { ("padrao", 10, 40), ("livre", Infinito, Infinito) })
                foreach (var x in s)
                    yield return (new Condicao(experimento, b, pool, t, x, nome, porChunk, nivel, 1.5), todas.Append("E2-r").ToArray());
                break;

            // RQ2: conflito jogabilidade × fidelidade × orçamento: varia e_max e o tamanho do pool.
            case "orcamento":
                foreach (var b in Biomas) foreach (var t in new[] { 8, 12, 16, 24 })
                foreach (var e in new[] { 0, 5, 10, 25, 50, Infinito })
                foreach (var x in s)
                    yield return (new Condicao(experimento, b, "bruto", t, x, e == Infinito ? "livre" : $"e{e}", e,
                        e == Infinito ? Infinito : 4 * e, 1.5), new[] { "E1", "E2" });
                break;

            // RQ3: critério de aceitação do curador: um limiar fixo mais frouxo substitui a concessão cognitiva?
            case "aceitacao":
                foreach (var b in Biomas) foreach (var pool in new[] { "reparado", "bruto" }) foreach (var t in new[] { 12, 24 })
                foreach (var l in new[] { 1.0, 1.5, 2.5, 4.0, 1e9 })
                foreach (var x in s)
                    yield return (new Condicao(experimento, b, pool, t, x, "padrao", 10, 40, l), new[] { "E2", "E2-a" });
                break;

            // RQ4: ablação da memória: 5 execuções seguidas sobre subconjuntos sobrepostos do mesmo pool.
            case "memoria":
                foreach (var b in Biomas) foreach (var x in s) foreach (bool mem in new[] { false, true })
                    yield return (new Condicao(experimento, b, "bruto", 16, x, "padrao", 10, 40, 1.5, Memoria: mem), new[] { "E2" });
                break;

            // RQ5: efeito do modelo de movimento (DSM3 × DSM4) na classificação e na montagem.
            case "movimento":
                foreach (var b in Biomas) foreach (var pool in new[] { "reparado", "bruto" }) foreach (var m in new[] { "dsm3", "dsm4" })
                foreach (var x in s)
                    yield return (new Condicao(experimento, b, pool, 24, x, "padrao", 10, 40, 1.5, Modelo: m), new[] { "E1", "E2" });
                break;

            default:
                throw new ArgumentException($"experimento desconhecido: {experimento} (opções: {string.Join(", ", Nomes)})");
        }
    }

    // ------------------------------------------------------------------ execução

    public IReadOnlyList<Execucao> Executar(string experimento, int sementes, int paralelismo, Action<int, int>? progresso = null)
    {
        var plano = Planejar(experimento, sementes).ToList();
        var resultados = new ConcurrentBag<Execucao>();
        int feitas = 0;
        Parallel.ForEach(plano, new ParallelOptions { MaxDegreeOfParallelism = paralelismo }, item =>
        {
            CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
            foreach (var e in item.C.Memoria || experimento == "memoria" ? ExecutarSequencia(item.C) : ExecutarCondicao(item.C, item.Estrategias))
                resultados.Add(e);
            progresso?.Invoke(Interlocked.Increment(ref feitas), plano.Count);
        });
        return resultados
            .OrderBy(r => r.C.Bioma).ThenBy(r => r.C.Pool).ThenBy(r => r.C.Tamanho).ThenBy(r => r.C.Orcamento).ThenBy(r => r.C.EMaxChunk)
            .ThenBy(r => r.C.Limiar).ThenBy(r => r.C.Modelo).ThenBy(r => r.C.Memoria).ThenBy(r => r.C.Semente).ThenBy(r => r.C.Sequencia)
            .ThenBy(r => r.Estrategia, StringComparer.Ordinal).ToList();
    }

    private IEnumerable<Execucao> ExecutarCondicao(Condicao c, string[] estrategias)
    {
        var pool = Subconjunto(c, 0);
        var perfis = Perfis(c.Modelo);
        var estilo = _estilos[c.Bioma];
        var orcamento = new OrcamentoEdicao(c.EMaxChunk, c.EMaxNivel);
        foreach (var e in estrategias)
        {
            switch (e)
            {
                case "E0":
                    var e0 = Baselines.E0(pool, estilo, perfis, _slots[c.Bioma], c.Semente, orcamento);
                    yield return new Execucao(c, e, e0.Metricas, null, e0.Metricas.Sucesso ? e0.Nivel : null);
                    break;
                case "E1":
                    var e1 = Baselines.E1(pool, estilo, perfis, _slots[c.Bioma], orcamento);
                    yield return new Execucao(c, e, e1.Metricas, null, e1.Nivel);
                    break;
                default:
                    // E2-r: ablação da renegociação (E2 sem o tratador renegociar_estilo).
                    var r = Sistema(c, pool, perfis, cognicao: e != "E2-a", memoria: null, renegociacoes: e == "E2-r" ? 0 : null).Executar();
                    yield return new Execucao(c, e, r.Metricas, Coletivo.Contar(r.Tracer).ToList(), r.Nivel);
                    break;
            }
        }
    }

    // Memória (RQ4): 5 execuções seguidas sobre subconjuntos diferentes (e sobrepostos) do mesmo pool;
    // com memória, as execuções compartilham um banco SQLite novo por semente.
    private IEnumerable<Execucao> ExecutarSequencia(Condicao c)
    {
        string? arquivo = c.Memoria ? Path.Combine(Path.GetTempPath(), $"chunklink-rq4-{c.Bioma}-{c.Semente}-{Guid.NewGuid():N}.db") : null;
        var saida = new List<Execucao>();
        try
        {
            for (int i = 1; i <= 5; i++)
            {
                var ci = c with { Sequencia = i };
                using var memoria = arquivo != null ? new MemoriaEpisodica(arquivo, ttlExecucoes: 5) : null;
                var r = Sistema(ci, Subconjunto(c, i), Perfis(c.Modelo), cognicao: true, memoria).Executar();
                saida.Add(new Execucao(ci, "E2", r.Metricas, Coletivo.Contar(r.Tracer).ToList(), null));
            }
        }
        finally
        {
            if (arquivo != null) File.Delete(arquivo);
        }
        return saida;
    }

    private SistemaChunkLink Sistema(Condicao c, PoolChunks pool, IReadOnlyList<PerfilJogador> perfis, bool cognicao, MemoriaEpisodica? memoria,
        int? renegociacoes = null)
    {
        var p = new Parametros
        {
            Slots = _slots[c.Bioma], EMaxChunk = c.EMaxChunk, EMax = c.EMaxNivel, LimiarEstilo = c.Limiar, Cognicao = cognicao,
        };
        if (renegociacoes is { } n) p = p with { Renegociacoes = n };
        return new SistemaChunkLink(pool, _corpora[c.Bioma], p, perfis, Enum.Parse<BiomeTypeEnum>(c.Bioma, true), memoria: memoria);
    }

    // Subconjunto determinístico: a semente combinada com bioma, pool, tamanho e posição na sequência
    // por um hash estável (string.GetHashCode muda a cada processo).
    private PoolChunks Subconjunto(Condicao c, int sequencia)
    {
        var completo = _pools[(c.Bioma, c.Pool)];
        var rng = new Random(HashEstavel($"{c.Bioma}|{c.Pool}|{c.Tamanho}|{c.Semente}|{sequencia}"));
        return new PoolChunks(completo.Chunks.OrderBy(_ => rng.Next()).Take(Math.Min(c.Tamanho, completo.Chunks.Count)));
    }

    public static IReadOnlyList<PerfilJogador> Perfis(string modelo) => modelo switch
    {
        "dsm3" => new[] { PerfilJogador.Pequeno with { AlcanceCorrida = 0 }, PerfilJogador.Grande with { AlcanceCorrida = 0, Agacha = false } },
        _ => new[] { PerfilJogador.Pequeno, PerfilJogador.Grande },
    };

    private static int HashEstavel(string s)
    {
        unchecked
        {
            int h = (int)2166136261;
            foreach (char ch in s) h = (h ^ ch) * 16777619;
            return h & int.MaxValue;
        }
    }

    // ------------------------------------------------------------------ CSV

    public static readonly string Cabecalho = string.Join(';', new[]
    {
        "experimento", "bioma", "pool", "tamanho", "semente", "orcamento", "emax_chunk", "emax_nivel", "limiar", "modelo", "memoria",
        "sequencia", "estrategia", "montou", "p_peq", "p_gde", "kl", "costuras", "tiles", "mensagens", "backtracks", "ticks", "motivo",
    }.Concat(Coletivo.Campos));

    public static string Linha(Execucao e)
    {
        var c = e.C;
        var m = e.M;
        string Num(double v) => v.ToString("0.####", CultureInfo.InvariantCulture);
        string Bool(bool? v) => v == null ? "" : v.Value ? "1" : "0";
        bool? Perfil(string id) => m.ConclusaoPorPerfil.TryGetValue(id, out var v) ? v : null;
        var campos = new List<string>
        {
            c.Experimento, c.Bioma, c.Pool, c.Tamanho.ToString(), c.Semente.ToString(), c.Orcamento,
            c.EMaxChunk >= Infinito ? "inf" : c.EMaxChunk.ToString(), c.EMaxNivel >= Infinito ? "inf" : c.EMaxNivel.ToString(),
            c.Limiar >= 1e8 ? "inf" : Num(c.Limiar), c.Modelo, c.Memoria ? "1" : "0", c.Sequencia.ToString(), e.Estrategia,
            m.Sucesso ? "1" : "0", Bool(Perfil("P-Peq")), Bool(Perfil("P-Gde")), m.KlPadroes2x2 is { } kl ? Num(kl) : "",
            m.CosturasVisiveis.ToString(), m.TilesEditados.ToString(), m.Mensagens.ToString(), m.Backtracks.ToString(), m.Ticks.ToString(),
            (m.Motivo ?? "").Replace(';', ',').Replace('\n', ' '),
        };
        campos.AddRange(e.Coletivo?.Select(v => v.ToString()) ?? Coletivo.Campos.Select(_ => ""));
        return string.Join(';', campos);
    }
}
