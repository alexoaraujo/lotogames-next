using System.Security.Claims;
using LotoGames.Api.Modules.Telemetry;
using System.Threading.RateLimiting;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.RateLimiting;
using LotoGames.Api.Modules.Security;
using System.Net;
using LotoGames.Api.Application;
using LotoGames.Api.Infrastructure;
using LotoGames.Api.Modules.Identity;
using LotoGames.Api.Modules.Catalog;
using Npgsql;
var builder = WebApplication.CreateBuilder(args);
builder.Services.ConfigureHttpJsonOptions(o => o.SerializerOptions.UnmappedMemberHandling = System.Text.Json.Serialization.JsonUnmappedMemberHandling.Disallow);
var cs = Environment.GetEnvironmentVariable("LOTO_LAB_DB");
var expectedHost = Environment.GetEnvironmentVariable("LOTO_LAB_DB_EXPECTED_HOST");
var neonReadOnly = false;
if (!string.IsNullOrWhiteSpace(expectedHost) && string.IsNullOrWhiteSpace(cs))
    throw new InvalidOperationException("Neon connection required; fixture fallback disabled");
if (!string.IsNullOrWhiteSpace(cs))
{
    var parsed = new NpgsqlConnectionStringBuilder(cs);
    if (parsed.Database != "loto_audit") throw new InvalidOperationException("Only the disposable loto_audit database is supported");
    // For the dedicated Neon run, pin the same endpoint verified by psql.
    if (!string.IsNullOrWhiteSpace(expectedHost) &&
        (!string.Equals(parsed.Host, expectedHost, StringComparison.OrdinalIgnoreCase) || parsed.SslMode != SslMode.VerifyFull || parsed.Username != "loto_lab_reader"))
        throw new InvalidOperationException("Dedicated database endpoint, TLS mode or reader role mismatch");
    neonReadOnly = string.Equals(parsed.Username, "loto_lab_reader", StringComparison.Ordinal);
    builder.Services.AddSingleton<NpgsqlDataSource>(_ => NpgsqlDataSource.Create(parsed.ConnectionString));
    builder.Services.AddSingleton<ILabStore,PostgresLabStore>();
}
else builder.Services.AddSingleton<ILabStore>(_ => new FixtureStore(Path.Combine(builder.Environment.ContentRootPath,"Fixtures","demo.json")));
builder.Services.AddSingleton<CatalogQuery>();
builder.Services.AddSingleton(TimeProvider.System);
builder.Services.AddSingleton<LabAuth>();
var externalOidc = OidcLab.Configure(builder.Services);
var webOidc = Auth0WebLab.Configure(builder.Services, externalOidc);
LabTelemetry.Configure(builder.Services);
builder.Services.AddAuthorization(o=>{o.AddPolicy("LabAdmin",p=>p.RequireRole("admin"));o.AddPolicy("LabReader",p=>p.RequireRole("admin","auditor"));});
builder.Services.AddRateLimiter(o=>{o.RejectionStatusCode=429;o.AddFixedWindowLimiter("login",x=>{x.PermitLimit=10;x.Window=TimeSpan.FromMinutes(1);x.QueueLimit=0;});});
builder.Services.AddSingleton<LabQueries>(sp=>new LabQueries(sp.GetService<NpgsqlDataSource>()));
var app = builder.Build();
_ = app.Services.GetRequiredService<LabAuth>();
// Loopback restriction remains in force; bearer authentication is laboratory-only.
app.Use(async (context,next) => {
    var ip = context.Connection.RemoteIpAddress;
    if (ip is null || !IPAddress.IsLoopback(ip.IsIPv4MappedToIPv6 ? ip.MapToIPv4() : ip)) { context.Response.StatusCode=403; return; }
    context.Response.Headers.CacheControl="no-store";
    await next(context);
});
if (webOidc) { Auth0WebLab.UseOriginGuard(app); Auth0WebLab.UseFrontend(app); }
app.UseRouting();
app.Use(next=>context=>LabTelemetry.Observe(context,next));
app.UseRateLimiter();
app.UseAuthentication();
app.UseAuthorization();
// A read-only connection must not offer persistent write routes. Login/logout
// remain available for the synthetic HTTP smoke; those tokens live in memory.
app.Use(async (context, next) => {
    if (neonReadOnly && !HttpMethods.IsGet(context.Request.Method) && !HttpMethods.IsHead(context.Request.Method) &&
        !(HttpMethods.IsPost(context.Request.Method) &&
          (context.Request.Path == "/api/v1/auth/login" || context.Request.Path == "/api/v1/auth/logout" || (webOidc && context.Request.Path == "/auth/logout"))))
    {
        context.Response.StatusCode = StatusCodes.Status403Forbidden;
        return;
    }
    await next(context);
});
app.MapGet("/health", async (ILabStore s,CancellationToken ct) => {
    try { return await s.Ready(ct) ? Results.Json(new { status="ok",mode=s.Mode }) : Results.Problem(statusCode:503,title:"Laboratório não inicializado"); }
    catch (NpgsqlException) { return Results.Problem(statusCode:503,title:"Banco indisponível"); }
});
app.MapGet("/api/v1/catalog", async (CatalogQuery q,CancellationToken ct) => Results.Json(await q.Execute(ct))).RequireAuthorization("LabReader");
app.MapGet("/api/v1/rounds", async (ILabStore s,CancellationToken ct) => Results.Json(await s.Read("rounds",ct))).RequireAuthorization("LabReader");
app.MapGet("/api/v1/sessions", async (ILabStore s,LabQueries q,ClaimsPrincipal user,CancellationToken ct) => q.Available ? Output(await q.ScopedSessions(Subject(user),ct)) : Subject(user)=="admin" ? Results.Json(await s.Read("sessions",ct)) : Results.Forbid()).RequireAuthorization("LabReader");
app.MapGet("/api/v1/plays", async (ILabStore s,LabQueries q,ClaimsPrincipal user,CancellationToken ct) => q.Available ? Output(await q.ScopedPlays(Subject(user),ct)) : Subject(user)=="admin" ? Results.Json(await s.Read("plays",ct)) : Results.Forbid()).RequireAuthorization("LabReader");
app.MapGet("/api/v1/reconciliation", async (ILabStore s,CancellationToken ct) => Results.Json(await s.Read("reconciliation",ct))).RequireAuthorization("LabReader");
app.MapGet("/api/v1/players", async (ILabStore s,CancellationToken ct) => Results.Json(await s.Read("players",ct))).RequireAuthorization("LabReader");
app.MapPost("/api/v1/players", async Task<IResult> (Registration input,ILabStore s,CancellationToken ct) => {
    if (!IdentityRules.IsValid(input)) return Results.Problem(statusCode:400,title:"Use uma chave UUID e um apelido DEMO- válido");
    if(s.Mode!="postgres-lab") return Results.Problem(statusCode:503,title:"Fixture somente leitura");
    var r=await s.Register(input,ct);
    if(r.Conflict) return Results.Problem(statusCode:409,title:"Chave de registro reutilizada com conteúdo diferente");
    return r.Created ? Results.Json(r.Player,statusCode:201) : Results.Ok(r.Player);
}).RequireAuthorization("LabAdmin");
static string Subject(ClaimsPrincipal user)=>user.FindFirstValue(ClaimTypes.NameIdentifier)!;
static IResult Output(System.Text.Json.JsonElement? value,int missing=404)=>value is null?Results.Problem(statusCode:missing):Results.Json(value.Value);
static IResult Unavailable()=>Results.Problem(statusCode:503,title:"Banco de laboratório indisponível");
app.MapPost("/api/v1/auth/login", IResult (LoginRequest input,LabAuth auth)=>externalOidc ? Results.Problem(statusCode:404,title:"Use o provedor OIDC configurado") : auth.Login(input) is { } result ? Results.Ok(result) : Results.Problem(statusCode:401,title:"Credenciais inválidas ou sessão indisponível")).RequireRateLimiting("login");
app.MapPost("/api/v1/auth/logout", IResult (HttpContext context,LabAuth auth)=>{if(externalOidc)return Results.Problem(statusCode:501,title:"Encerrar sessão no provedor OIDC");auth.Revoke(LabAuth.Token(context));return Results.NoContent();}).RequireAuthorization("LabReader");
app.MapGet("/api/v1/profile", async (ClaimsPrincipal user,LabQueries q,CancellationToken ct)=>q.Available?Output(await q.Profile(Subject(user),ct)):Unavailable()).RequireAuthorization("LabReader");
app.MapPut("/api/v1/profile", async Task<IResult> (ProfileChange input,ClaimsPrincipal user,LabQueries q,CancellationToken ct)=>{
    if(input.Revision<1||!IdentityRules.IsValid(new Registration(Guid.NewGuid(),input.DisplayAlias)))return Results.Problem(statusCode:400);
    return q.Available?Output(await q.UpdateProfile(Subject(user),input,ct),409):Unavailable();
}).RequireAuthorization("LabReader");
app.MapGet("/api/v1/catalog/versions",async (LabQueries q,CancellationToken ct)=>q.Available?Output(await q.Versions(ct)):Unavailable()).RequireAuthorization("LabReader");
app.MapPost("/api/v1/catalog/versions",async Task<IResult> (CatalogDraft input,ClaimsPrincipal user,LabQueries q,CancellationToken ct)=>{
    if(input.Version<1||input.GameCode is null||input.GameCode.Length>80||string.IsNullOrWhiteSpace(input.Note)||input.Note.Length>200)return Results.Problem(statusCode:400);
    if(!q.Available)return Unavailable();var value=await q.CreateDraft(Subject(user),input,ct);return value is null?Results.Problem(statusCode:409,title:"Versão existente ou jogo desconhecido"):Results.Json(value.Value,statusCode:201);
}).RequireAuthorization("LabAdmin");
app.MapGet("/api/v1/schedule",async (LabQueries q,CancellationToken ct)=>q.Available?Output(await q.Schedule(ct)):Unavailable()).RequireAuthorization("LabReader");
app.MapGet("/api/v1/sessions/{id}",async (Guid id,LabQueries q,ClaimsPrincipal user,CancellationToken ct)=>q.Available?Output(await q.Session(id,Subject(user),ct)):Unavailable()).RequireAuthorization("LabReader");
app.MapGet("/api/v1/statements",async (LabQueries q,CancellationToken ct)=>q.Available?Output(await q.Statement(ct)):Unavailable()).RequireAuthorization("LabReader");
app.MapGet("/api/v1/reconciliation/details",async (LabQueries q,CancellationToken ct)=>q.Available?Output(await q.ReconciliationDetails(ct)):Unavailable()).RequireAuthorization("LabReader");
app.MapGet("/api/v1/catalog/reviews",async (LabQueries q,CancellationToken ct)=>q.Available?Output(await q.Reviews(ct)):Unavailable()).RequireAuthorization("LabReader");
app.MapPost("/api/v1/catalog/versions/{id}/transition",async Task<IResult> (Guid id,CatalogTransition input,ClaimsPrincipal user,LabQueries q,CancellationToken ct)=>{
    if(input.Action is not ("submit" or "approve" or "reject" or "publish_demo")||input.Revision<0)return Results.Problem(statusCode:400);
    var subject=Subject(user);if((input.Action is "approve" or "reject" ? subject!="auditor" : subject!="admin"))return Results.Forbid();
    if(!q.Available)return Unavailable();var result=await q.Transition(id,input.Action,subject,input.Revision,ct);
    return result is { } value && value.GetProperty("changed").GetBoolean()?Results.Ok(value):Results.Problem(statusCode:409,title:"Transição ou revisão inválida");
}).RequireAuthorization("LabReader");
app.MapGet("/api/v1/audit/summary",async (LabQueries q,CancellationToken ct)=>q.Available?Output(await q.AuditSummary(ct)):Unavailable()).RequireAuthorization("LabReader");
if (webOidc) { Auth0WebLab.Map(app); Auth0WebLab.MapCatalog(app); }
app.Run();
public sealed record CatalogTransition(string? Action,int Revision);

