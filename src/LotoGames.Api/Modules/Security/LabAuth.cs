using System.Collections.Concurrent;
using System.Security.Claims;
using System.Security.Cryptography;
using System.Text;
using System.Text.Encodings.Web;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Identity;
using Microsoft.Extensions.Options;

namespace LotoGames.Api.Modules.Security;
public sealed record LoginRequest(string? Username, string? Password);
public sealed record LabPrincipal(string Username, string Role);
public sealed record LoginResult(string AccessToken, string TokenType, int ExpiresIn, string Role);
// Single-process, disposable lab only. No default credentials; no legacy passwords.
public sealed class LabAuth
{
    private readonly PasswordHasher<LabPrincipal> hasher = new();
    private readonly Dictionary<string,(LabPrincipal User,string Hash)> accounts = new(StringComparer.Ordinal);
    private readonly ConcurrentDictionary<string,(LabPrincipal User,DateTimeOffset Expires)> sessions = new();
    private readonly object gate = new();
    private readonly TimeProvider clock;
    public LabAuth(TimeProvider clock)
    {
        this.clock = clock;
        var admin=Environment.GetEnvironmentVariable("LOTO_LAB_ADMIN_PASSWORD");
        var auditor=Environment.GetEnvironmentVariable("LOTO_LAB_AUDITOR_PASSWORD");
        if(admin is not null && admin==auditor) throw new InvalidOperationException("Distinct laboratory credentials required");
        Add("admin","admin",admin); Add("auditor","auditor",auditor);
    }
    private void Add(string username,string role,string? password)
    {
        if(string.IsNullOrEmpty(password)) return;
        if(password.Length is <24 or >256) throw new InvalidOperationException("Laboratory password must have 24–256 characters");
        var user=new LabPrincipal(username,role); accounts.Add(username,(user,hasher.HashPassword(user,password)));
    }
    private static string Digest(string token)=>Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(token)));
    public LoginResult? Login(LoginRequest input)
    {
        if(input.Username is null || input.Password is null || input.Password.Length>256 || !accounts.TryGetValue(input.Username,out var account)) return null;
        if(hasher.VerifyHashedPassword(account.User,account.Hash,input.Password)==PasswordVerificationResult.Failed)return null;
        var token=Convert.ToHexString(RandomNumberGenerator.GetBytes(32));
        lock(gate){var now=clock.GetUtcNow();foreach(var s in sessions)if(s.Value.Expires<=now)sessions.TryRemove(s.Key,out _);if(sessions.Count>=128)return null;sessions[Digest(token)]=(account.User,now.AddMinutes(15));}
        return new(token,"Bearer",900,account.User.Role);
    }
    public LabPrincipal? Validate(string token)
    {
        if(token.Length!=64 || !token.All(Uri.IsHexDigit)) return null;
        var key=Digest(token);if(!sessions.TryGetValue(key,out var session))return null;
        if(session.Expires<=clock.GetUtcNow()){sessions.TryRemove(key,out _);return null;}return session.User;
    }
    public void Revoke(string token){if(token.Length==64)sessions.TryRemove(Digest(token),out _);}
    public static string Token(HttpContext context){var value=context.Request.Headers.Authorization.ToString();return value.StartsWith("Bearer ",StringComparison.OrdinalIgnoreCase)?value[7..]:"";}
}
public sealed class LabAuthenticationHandler(IOptionsMonitor<AuthenticationSchemeOptions> options, ILoggerFactory logger, UrlEncoder encoder, LabAuth auth):AuthenticationHandler<AuthenticationSchemeOptions>(options,logger,encoder)
{
    protected override Task HandleChallengeAsync(AuthenticationProperties properties)
    { Response.Headers.WWWAuthenticate="Bearer"; return base.HandleChallengeAsync(properties); }
    protected override Task<AuthenticateResult> HandleAuthenticateAsync()
    {
        var user=auth.Validate(LabAuth.Token(Context));
        if(user is null)return Task.FromResult(AuthenticateResult.NoResult());
        var identity=new ClaimsIdentity(new[]{new Claim(ClaimTypes.NameIdentifier,user.Username),new Claim(ClaimTypes.Name,user.Username),new Claim(ClaimTypes.Role,user.Role)},Scheme.Name);
        return Task.FromResult(AuthenticateResult.Success(new AuthenticationTicket(new ClaimsPrincipal(identity),Scheme.Name)));
    }
}
