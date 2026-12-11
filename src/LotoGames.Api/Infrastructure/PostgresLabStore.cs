using System.Text.Json;
using Npgsql;
using LotoGames.Api.Application;
namespace LotoGames.Api.Infrastructure;
public sealed class PostgresLabStore(NpgsqlDataSource source) : ILabStore
{
    public string Mode => "postgres-lab";
    private static readonly IReadOnlyDictionary<string,string> Queries = new Dictionary<string,string>
    {
        ["catalog"] = "SELECT coalesce(jsonb_agg(jsonb_build_object('id',code,'name',display_name,'mode','synthetic') ORDER BY code),'[]'::jsonb)::text FROM catalog.game_type",
        ["rounds"] = "SELECT coalesce(jsonb_agg(jsonb_build_object('id',id::text,'state',state,'legacyState',legacy_state) ORDER BY id),'[]'::jsonb)::text FROM games.round",
        ["sessions"] = "SELECT coalesce(jsonb_agg(jsonb_build_object('id',s.id::text,'state',s.state,'playerAlias',p.public_alias) ORDER BY s.id),'[]'::jsonb)::text FROM games.session s JOIN identity.player p ON p.id=s.player_id WHERE p.synthetic",
        ["plays"] = "SELECT coalesce(jsonb_agg(jsonb_build_object('id',p.id::text,'sessionId',p.session_id::text,'mode','historical-fixture','recordedResult',(SELECT coalesce(jsonb_agg(r.ball ORDER BY r.sequence_no),'[]'::jsonb) FROM games.recorded_result r WHERE r.play_id=p.id)) ORDER BY p.id),'[]'::jsonb)::text FROM games.play p JOIN games.session s ON s.id=p.session_id JOIN identity.player i ON i.id=s.player_id WHERE i.synthetic",
        ["reconciliation"] = "SELECT jsonb_build_object('mode','synthetic','journalCount',count(*),'balancedCount',count(*) FILTER (WHERE balanced),'unbalancedCount',count(*) FILTER (WHERE NOT balanced))::text FROM accounting.v_journal_reconciliation",
        ["players"] = "SELECT coalesce(jsonb_agg(jsonb_build_object('id',id::text,'publicAlias',public_alias,'synthetic',synthetic) ORDER BY id),'[]'::jsonb)::text FROM identity.player WHERE synthetic"
    };
    public async Task<bool> Ready(CancellationToken ct)
    {
        // Verify the migration rather than just TCP connectivity.
        await using var cmd = source.CreateCommand("SELECT current_database()='loto_audit' AND EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema='identity' AND table_name='player' AND column_name='registration_key') AND to_regclass('catalog.game_type') IS NOT NULL AND to_regclass('identity.lab_profile') IS NOT NULL AND to_regclass('catalog.lab_version_note') IS NOT NULL AND to_regclass('catalog.lab_review') IS NOT NULL AND to_regclass('identity.lab_session_grant') IS NOT NULL AND to_regclass('migration.synthetic_stage') IS NOT NULL");
        return await cmd.ExecuteScalarAsync(ct) is true;
    }
    public async Task<JsonElement> Read(string view, CancellationToken ct)
    {
        if (!Queries.TryGetValue(view, out var sql)) throw new ArgumentOutOfRangeException(nameof(view));
        await using var cmd = source.CreateCommand(sql);
        var value = (string?)await cmd.ExecuteScalarAsync(ct) ?? throw new InvalidOperationException("Missing query result");
        using var doc = JsonDocument.Parse(value); return doc.RootElement.Clone();
    }
    public async Task<RegistrationOutcome> Register(Registration input, CancellationToken ct)
    {
        await using var conn = await source.OpenConnectionAsync(ct);
        await using var tx = await conn.BeginTransactionAsync(System.Data.IsolationLevel.ReadCommitted, ct);
        await using var insert = new NpgsqlCommand("INSERT INTO identity.player(public_alias, synthetic, registration_key) VALUES ($1,true,$2) ON CONFLICT (registration_key) DO NOTHING RETURNING id", conn, tx);
        insert.Parameters.Add(new NpgsqlParameter { Value = input.PublicAlias! }); insert.Parameters.Add(new NpgsqlParameter { Value = input.RegistrationKey });
        var created = await insert.ExecuteScalarAsync(ct) is Guid;
        // Separate statement sees the committed row after a concurrent INSERT waits on the unique constraint.
        await using var read = new NpgsqlCommand("SELECT id,public_alias,synthetic FROM identity.player WHERE registration_key=$1",conn,tx);
        read.Parameters.Add(new NpgsqlParameter { Value = input.RegistrationKey });
        Player player;
        await using (var reader = await read.ExecuteReaderAsync(ct))
        {
            if (!await reader.ReadAsync(ct)) throw new InvalidOperationException("Registration row missing");
            player = new Player(reader.GetGuid(0),reader.GetString(1),reader.GetBoolean(2));
        }
        var conflict = !player.Synthetic || !string.Equals(player.PublicAlias,input.PublicAlias,StringComparison.Ordinal);
        if (conflict) { await tx.RollbackAsync(ct); return new(player,false,true); }
        await tx.CommitAsync(ct); return new(player,created,false);
    }
}
