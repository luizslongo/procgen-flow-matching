using System.Text.Json;
using ChunkLink.Comunicacao;

namespace ChunkLink.Runtime;

// Contagem de eventos de interação no trace: evidência de comportamento coletivo (DSM3; renegociações na DSM4).
public static class Coletivo
{
    public static readonly string[] Campos =
    {
        "playtests_pedidos", "pareceres_de_estilo", "restricoes_proativas", "vetos", "concessoes", "suspensoes_de_estilo",
        "reconsideracoes_arquiteto", "recuos", "contract_nets", "propostas", "recusas_de_reparadores",
        "aprovacoes", "recusas_do_curador", "commits", "rollbacks", "renegociacoes",
    };

    public static IEnumerable<int> Contar(Tracer t)
    {
        var msgs = t.DoTipo("msg").Select(e => (e.Agente, Doc: JsonDocument.Parse(e.Dados).RootElement)).ToList();
        int Msg(string agente, string performativa, Func<string, bool>? conversa = null) => msgs.Count(m =>
            (agente == "*" || m.Agente == agente || (agente == "reparador" && m.Agente.StartsWith("reparador")))
            && m.Doc.GetProperty("performativa").GetString() == performativa
            && (conversa == null || conversa(m.Doc.GetProperty("conversa").GetString()!)));
        yield return Msg("arquiteto", "Request", c => c.StartsWith("slot:") || c == "ranking" || c == "validacao");
        yield return Msg("curador", "Inform", c => c.StartsWith("estilo:"));
        yield return Msg("curador", "Inform", c => c.StartsWith("restricao:"));
        yield return t.DoTipo("crenca+").Count(e => e.Agente == "curador" && e.Dados.Contains("\"predicado\":\"vetado\""));
        yield return t.DoTipo("concessao").Count();
        yield return t.DoTipo("reconsideracao").Count(e => e.Agente == "curador");
        yield return t.DoTipo("reconsideracao").Count(e => e.Agente == "arquiteto");
        yield return t.DoTipo("nivel.recuar").Count();
        yield return t.DoTipo("cn.propostas").Count();
        yield return Msg("reparador", "Propose");
        yield return Msg("reparador", "Refuse");
        yield return Msg("curador", "Agree");
        yield return Msg("curador", "Refuse");
        yield return t.DoTipo("nivel.commit").Count();
        yield return t.DoTipo("nivel.rollback").Count();
        yield return t.DoTipo("renegociacao").Count();
    }
}
