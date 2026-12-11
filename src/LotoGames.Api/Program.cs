using System.Net;
using LotoGames.Api.Application;
using LotoGames.Api.Infrastructure;
using LotoGames.Api.Modules.Identity;
using LotoGames.Api.Modules.Catalog;
using Npgsql;
var builder = WebApplication.CreateBuilder(args);
builder.Services.ConfigureHttpJsonOptions(o => o.SerializerOptions.UnmappedMemberHandling = System.Text.Json.Serialization.JsonUnmappedMemberHandling.Disallow);
var cs = Environment.GetEnvironmentVariable("LOTO_LAB_DB");
if (!string.IsNullOrWhiteSpace(cs))
{
    var parsed = new NpgsqlConnectionStringBuilder(cs);
    if (parsed.Database != "loto_audit") throw new InvalidOperationException("Only the disposable loto_audit database is supported");
    builder.Services.AddSingleton<NpgsqlDataSource>(_ => NpgsqlDataSource.Create(parsed.ConnectionString));
    builder.Services.AddSingleton<ILabStore,PostgresLabStore>();
}
else builder.Services.AddSingleton<ILabStore>(_ => new FixtureStore(Path.Combine(builder.Environment.ContentRootPath,"Fixtures","demo.json")));
builder.Services.AddSingleton<CatalogQuery>();
var app = builder.Build();
// No external access in the laboratory. This is NOT production authentication.
app.Use(async (context,next) => {
    var ip = context.Connection.RemoteIpAddress;
    if (ip is null || !IPAddress.IsLoopback(ip.IsIPv4MappedToIPv6 ? ip.MapToIPv4() : ip)) { context.Response.StatusCode=403; return; }
    await next(context);
});
app.MapGet("/health", async (ILabStore s,CancellationToken ct) => {
    try { return await s.Ready(ct) ? Results.Json(new { status="ok",mode=s.Mode }) : Results.Problem(statusCode:503,title:"Laboratório não inicializado"); }
    catch (NpgsqlException) { return Results.Problem(statusCode:503,title:"Banco indisponível"); }
});
app.MapGet("/api/v1/catalog", async (CatalogQuery q,CancellationToken ct) => Results.Json(await q.Execute(ct)));
app.MapGet("/api/v1/rounds", async (ILabStore s,CancellationToken ct) => Results.Json(await s.Read("rounds",ct)));
app.MapGet("/api/v1/sessions", async (ILabStore s,CancellationToken ct) => Results.Json(await s.Read("sessions",ct)));
app.MapGet("/api/v1/plays", async (ILabStore s,CancellationToken ct) => Results.Json(await s.Read("plays",ct)));
app.MapGet("/api/v1/reconciliation", async (ILabStore s,CancellationToken ct) => Results.Json(await s.Read("reconciliation",ct)));
app.MapGet("/api/v1/players", async (ILabStore s,CancellationToken ct) => Results.Json(await s.Read("players",ct)));
app.MapPost("/api/v1/players", async Task<IResult> (Registration input,ILabStore s,CancellationToken ct) => {
    if (!IdentityRules.IsValid(input)) return Results.Problem(statusCode:400,title:"Use uma chave UUID e um apelido DEMO- válido");
    if(s.Mode!="postgres-lab") return Results.Problem(statusCode:503,title:"Fixture somente leitura");
    var r=await s.Register(input,ct);
    if(r.Conflict) return Results.Problem(statusCode:409,title:"Chave de registro reutilizada com conteúdo diferente");
    return r.Created ? Results.Json(r.Player,statusCode:201) : Results.Ok(r.Player);
});
app.Run();
