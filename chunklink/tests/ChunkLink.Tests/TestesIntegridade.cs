using System.Text.Json;
using c2_pcg.flowMatchingDataloader;
using ChunkLink.Agentes;
using ChunkLink.Ambiente;
using ChunkLink.Comunicacao;
using ChunkLink.Estilo;
using ChunkLink.Movimento;
using ChunkLink.Runtime;
using Xunit;

namespace ChunkLink.Tests;

// DSM4, parecer da DSM3: (1) conteúdo de mensagem alterado depois da validação e antes do
// processamento; (2) diff com coordenadas inválidas que deixava a reserva de colunas presa.
public class TestesIntegridade
{
    private static IEnumerable<(EventoTrace E, JsonElement D)> Eventos(Tracer t, string tipo, string? agente = null) =>
        t.Eventos.Where(e => e.Tipo == tipo && (agente == null || e.Agente == agente))
            .Select(e => (e, JsonDocument.Parse(e.Dados).RootElement));

    private static string S(JsonElement d, string campo) => d.GetProperty(campo).ToString();

    // ------------------------------------------------------------------ cópia defensiva no barramento

    [Fact]
    public void Int_GradeAlteradaDepoisDoEnvioNaoChegaAoDestinatario()
    {
        var bus = new MessageBus(new Tracer());
        var arq = bus.Registrar("arquiteto", Papel.Arquiteto);
        var jogador = bus.Registrar("jogador-P-Peq", Papel.Jogador);
        var trecho = CenarioControlado.Pool().Obter("a-baixo").Mapa;
        string hashEnviado = Grade.Hash(trecho);

        bus.Enviar(arq, "jogador-P-Peq", Performativa.Request, new PedidoPlaytest("r", trecho), "c", 1);
        // O remetente adultera a grade depois que o barramento validou a mensagem.
        for (int x = 0; x < trecho.Width; x++) Grade.Definir(trecho, x, 11, TileTypeEnum.Solid);

        var recebido = (PedidoPlaytest)Assert.Single(bus.Retirar(jogador)).Conteudo;
        Assert.Equal(hashEnviado, Grade.Hash(recebido.Trecho));
        Assert.NotSame(trecho, recebido.Trecho);
    }

    [Fact]
    public void Int_ListaAlteradaDepoisDoEnvioNaoChegaAoDestinatario()
    {
        var bus = new MessageBus(new Tracer());
        var arq = bus.Registrar("arquiteto", Papel.Arquiteto);
        var cur = bus.Registrar("curador", Papel.Curador);
        var pool = CenarioControlado.Pool();
        var candidatos = new List<CandidatoEstilo> { new("a-baixo", Grade.Clonar(pool.Obter("a-baixo").Mapa)) };

        bus.Enviar(arq, "curador", Performativa.Request, new PedidoEstilo(1, 4, candidatos, null), "c", 1);
        candidatos.Add(new CandidatoEstilo("f-copia", pool.Obter("f-copia").Mapa));
        Grade.Definir(candidatos[0].Conteudo, 0, 0, TileTypeEnum.Solid);

        var recebido = (PedidoEstilo)Assert.Single(bus.Retirar(cur)).Conteudo;
        var unico = Assert.Single(recebido.Candidatos);
        Assert.Equal(Grade.Hash(pool.Obter("a-baixo").Mapa), Grade.Hash(unico.Conteudo));
        // A coleção entregue é somente leitura: o destinatário também não consegue alterá-la.
        Assert.IsNotType<List<CandidatoEstilo>>(recebido.Candidatos);
    }

    [Fact]
    public void Int_DiffNaoMudaQuandoAListaDeOrigemMuda()
    {
        var alteracoes = new List<AlteracaoTile> { new(1, 1, TileTypeEnum.Empty, TileTypeEnum.Coin) };
        var diff = new Diff(alteracoes, "moeda");
        string hash = diff.Hash;

        alteracoes.Add(new AlteracaoTile(2, 2, TileTypeEnum.Empty, TileTypeEnum.Coin));
        alteracoes[0] = new AlteracaoTile(5, 5, TileTypeEnum.Empty, TileTypeEnum.Solid);

        Assert.Equal(hash, diff.Hash);
        Assert.Single(diff.Alteracoes);
        Assert.IsNotType<AlteracaoTile[]>(diff.Alteracoes);
    }

    // ------------------------------------------------------------------ diff inválido não ocupa recursos

    public static IEnumerable<object[]> DiffsInvalidos()
    {
        // e-buraco1 tem chão nas linhas 12 e 13 e céu acima.
        yield return new object[] { "coluna fora da largura", new AlteracaoTile(40, 0, TileTypeEnum.Empty, TileTypeEnum.Solid) };
        yield return new object[] { "linha negativa", new AlteracaoTile(3, -1, TileTypeEnum.Empty, TileTypeEnum.Solid) };
        yield return new object[] { "tile de destino inválido", new AlteracaoTile(3, 3, TileTypeEnum.Empty, TileTypeEnum.Error) };
        yield return new object[] { "tile de origem desatualizado", new AlteracaoTile(3, 3, TileTypeEnum.Solid, TileTypeEnum.Coin) };
    }

    [Theory]
    [MemberData(nameof(DiffsInvalidos))]
    public void Int_DiffInvalidoNaoReservaColunasNemAbreEdicao(string caso, AlteracaoTile invalida)
    {
        var pool = CenarioControlado.Pool();
        var (nivel, arq, cur, rep, _) = TestesAmbienteEMovimento.NivelDeTeste(3);
        TestesAmbienteEMovimento.FixarComAceite(nivel, arq, cur, 1, pool.Obter("a-baixo"));
        var chunk = pool.Obter("e-buraco1");
        var diff = new Diff(new[] { new AlteracaoTile(0, 0, TileTypeEnum.Empty, TileTypeEnum.Coin), invalida }, caso);

        var e = Assert.Throws<ViolacaoNorma>(() => nivel.AbrirEdicao(rep, "reparo:2:1", 2, chunk, diff));
        Assert.Equal("DIFF", e.Norma);
        Assert.Empty(nivel.Reservas.Ativas);
        Assert.Empty(nivel.EdicoesAbertas("reparo:2:1"));

        // O recurso continua livre: uma edição válida na mesma região abre normalmente.
        var valida = new Diff(new[] { new AlteracaoTile(0, 0, TileTypeEnum.Empty, TileTypeEnum.Coin) }, "moeda");
        var edicao = nivel.AbrirEdicao(rep, "reparo:2:2", 2, chunk, valida);
        Assert.Equal(1, edicao.Id);
        Assert.Single(nivel.Reservas.Ativas);
    }

    [Fact]
    public void Int_DiffComCoordenadaRepetidaEhRecusado()
    {
        var chunk = CenarioControlado.Pool().Obter("e-buraco1");
        var diff = new Diff(new[]
        {
            new AlteracaoTile(2, 2, TileTypeEnum.Empty, TileTypeEnum.Coin),
            new AlteracaoTile(2, 2, TileTypeEnum.Empty, TileTypeEnum.Solid),
        }, "repetida");
        Assert.NotNull(diff.Invalidade(chunk.Mapa));
        Assert.Equal("DIFF", Assert.Throws<ViolacaoNorma>(() => diff.AplicarEm(chunk.Mapa)).Norma);
    }

    // ------------------------------------------------------------------ integração: reparador defeituoso

    [Fact]
    public void Int_ReparadorComDiffInvalidoNaoComprometeInvariantes()
    {
        // A proposta mais barata (1 tile) escreve fora da grade; sem validação, ela seria aprovada e
        // corromperia a linha seguinte do chunk.
        var defeituoso = new EspecificacaoReparador("reparador-defeituoso", new HashSet<CausaFalha> { CausaFalha.Buraco },
            (_, c) => new Diff(new[] { new AlteracaoTile(c.Width + 5, 0, TileTypeEnum.Empty, TileTypeEnum.Solid) }, "fora da grade"));
        var sistema = CenarioControlado.Criar(new[] { defeituoso, Reparos.Costura, Reparos.Folga, Reparos.Suporte });
        var r = sistema.Executar();

        Assert.True(r.Metricas.Sucesso, r.Metricas.Motivo);
        Assert.Contains(Eventos(r.Tracer, "cn.proposta.invalida"), x => S(x.D, "reparador") == "reparador-defeituoso");
        Assert.DoesNotContain(Eventos(r.Tracer, "nivel.commit"), x => S(x.D, "reparador") == "reparador-defeituoso");
        Assert.Empty(sistema.Mundo.Nivel.Reservas.Ativas);
        Assert.Empty(r.Tracer.DoTipo("msg.rejeitada"));
    }

    [Fact]
    public void Int_CuradorRecusaDiffInvalidoMesmoSemOFiltroDoArquiteto()
    {
        var tracer = new Tracer();
        var bus = new MessageBus(tracer);
        var mundo = new Mundo
        {
            Bus = bus, Tracer = tracer, Relogio = new Relogio { Tick = 1 },
            Nivel = new Nivel(4, BiomeTypeEnum.Overworld, bus, new RegrasNivel(40, 10, 0.10, null)), Pool = CenarioControlado.Pool(),
            Estilo = new ConhecimentoEstilo(CenarioControlado.Referencia()), P = new Parametros(), PerfisAlvo = CenarioControlado.Perfis,
        };
        var arq = bus.Registrar(Mundo.IdArquiteto, Papel.Arquiteto);
        var curador = new CuratorAgent(mundo);
        var chunk = mundo.Pool.Obter("e-buraco1");
        var invalido = new Diff(new[] { new AlteracaoTile(99, 0, TileTypeEnum.Empty, TileTypeEnum.Solid) }, "fora da grade");

        // O "resultado" enviado é falso (o próprio chunk, sem alteração): o curador não deve confiar nele.
        bus.Enviar(arq, Mundo.IdCurador, Performativa.Request,
            new PedidoAprovacao(4, chunk.Id, invalido, chunk.Mapa, 4, null, "reparo:4:1"), "aprov:1", 1);
        curador.Ciclo();
        mundo.Relogio.Tick++;
        curador.Ciclo();

        var resposta = Assert.Single(bus.Retirar(arq));
        Assert.Equal(Performativa.Refuse, resposta.Performativa);
        Assert.Equal("DIFF", ((RecusaAprovacao)resposta.Conteudo).Norma);
    }

    // ------------------------------------------------------------------ renegociação de estilo (DSM4)

    // Pool pequeno em que os únicos chunks jogáveis são recusados por estilo no limiar estrito: o
    // curador concede, mas sem renegociar o arquiteto já os marcou como tentados e falha no slot 1.
    private static Metricas Montar(int renegociacoes, out Tracer tracer)
    {
        var completo = CenarioControlado.Pool();
        var pool = new PoolChunks(new[] { "a-baixo", "d-escada" }.Select(completo.Obter));
        var p = CenarioControlado.Parametros with { Slots = 2, LimiarEstilo = 0.01, Renegociacoes = renegociacoes };
        var r = new SistemaChunkLink(pool, CenarioControlado.Referencia(), p, CenarioControlado.Perfis, BiomeTypeEnum.Overworld).Executar();
        tracer = r.Tracer;
        return r.Metricas;
    }

    [Fact]
    public void Ren_RenegociacaoReapresentaCandidatosRecusadosPorEstilo()
    {
        var sem = Montar(0, out var tSem);
        var com = Montar(2, out var tCom);

        Assert.False(sem.Sucesso);
        Assert.Empty(tSem.DoTipo("renegociacao"));
        Assert.True(com.Sucesso, com.Motivo);
        var ren = Eventos(tCom, "renegociacao", Mundo.IdArquiteto).ToList();
        Assert.Contains(ren, x => x.D.GetProperty("slot").GetInt32() == 1);
        // No máximo P.Renegociacoes contrapropostas por slot.
        Assert.All(ren.GroupBy(x => x.D.GetProperty("slot").GetInt32()), g => Assert.InRange(g.Count(), 1, 2));
        // A contraproposta é o que leva o curador a reconsiderar: a suspensão do estilo vem depois dela
        // e o chunk é fixado "por concessão".
        long primeira = ren[0].E.Seq;
        var suspensao = tCom.Eventos.First(e => e.Tipo == "reconsideracao" && e.Agente == Mundo.IdCurador);
        Assert.True(suspensao.Seq > primeira);
        Assert.Contains(Eventos(tCom, "nivel.fixar"), x => S(x.D, "motivo").Contains("concessão"));
    }

    [Fact]
    public void Ren_RenegociacaoRespeitaOLimitePorSlot()
    {
        // Com limiar impossível de satisfazer e sem reparo de estilo, o arquiteto não renegocia para sempre.
        var completo = CenarioControlado.Pool();
        var pool = new PoolChunks(new[] { "a-baixo" }.Select(completo.Obter));
        var p = CenarioControlado.Parametros with { Slots = 2, LimiarEstilo = 0.01, Renegociacoes = 2 };
        var r = new SistemaChunkLink(pool, CenarioControlado.Referencia(), p, CenarioControlado.Perfis, BiomeTypeEnum.Overworld).Executar();
        Assert.False(r.Metricas.Sucesso);
        Assert.All(Eventos(r.Tracer, "renegociacao"), x => Assert.InRange(x.D.GetProperty("rodada").GetInt32(), 1, 2));
    }
}
