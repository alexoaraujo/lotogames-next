using System.Net;
using System.Net.Http.Json;
using System.Net.Security;
using System.Security.Claims;
using System.Security.Cryptography;
using System.Security.Cryptography.X509Certificates;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.RateLimiting;
using LotoGames.Api.Modules.Security;
using LotoGames.Api.Modules.Catalog;
using LotoGames.Api.Application;
using LotoGames.Api.Infrastructure;

if (Environment.GetEnvironmentVariable("LOTO_WEB_CI_CONFIRM") != "disposable-synthetic-only")
    throw new InvalidOperationException("Synthetic confirmation required");
foreach (System.Collections.DictionaryEntry entry in Environment.GetEnvironmentVariables())
    if (entry.Key is string key && key.StartsWith("LOTO_") && key != "LOTO_WEB_CI_CONFIRM")
        Environment.SetEnvironmentVariable(key, null);
foreach (var pair in new Dictionary<string,string> {
    ["LOTO_OIDC_WEB_ENABLED"]="true", ["LOTO_OIDC_AUTHORITY"]="https://lotogames.us.auth0.com",
    ["LOTO_OIDC_ISSUER"]="https://lotogames.us.auth0.com/", ["LOTO_OIDC_AUDIENCE"]="https://api.lotogames.dev",
    ["LOTO_OIDC_CLIENT_ID"]="synthetic-test-client", ["LOTO_OIDC_CLIENT_SECRET"]=Convert.ToHexString(RandomNumberGenerator.GetBytes(32)),
    ["LOTO_OIDC_ADMIN_SUB"]="synthetic-admin", ["LOTO_OIDC_AUDITOR_SUB"]="synthetic-auditor",
    ["LOTO_E2E_DIAGNOSTICS_ENABLED"]="true"
}) Environment.SetEnvironmentVariable(pair.Key,pair.Value);

using var rsa = RSA.Create(2048);
var req = new CertificateRequest("CN=localhost",rsa,HashAlgorithmName.SHA256,RSASignaturePadding.Pkcs1);
var san = new SubjectAlternativeNameBuilder();
san.AddDnsName("localhost");
req.CertificateExtensions.Add(san.Build());
using var cert = req.CreateSelfSigned(DateTimeOffset.UtcNow.AddMinutes(-1),DateTimeOffset.UtcNow.AddMinutes(30));
var builder = WebApplication.CreateBuilder(new WebApplicationOptions { EnvironmentName="Development", Args=Array.Empty<string>() });
builder.WebHost.ConfigureKestrel(o => o.Listen(IPAddress.Loopback,7043,l=>l.UseHttps(cert)));
builder.Services.AddLogging(o=>o.ClearProviders());
if (!OidcLab.Configure(builder.Services) || !Auth0WebLab.Configure(builder.Services,true))
    throw new InvalidOperationException("Web laboratory not enabled");
// Resolve the committed fixture independently of dotnet run working directory.
var fixture = Path.Combine(AppContext.BaseDirectory,"Fixtures","demo.json");
if (!File.Exists(fixture)) throw new InvalidOperationException("Synthetic fixture missing from test output");
builder.Services.AddSingleton<ILabStore>(new FixtureStore(fixture));
builder.Services.AddSingleton<CatalogQuery>();
builder.Services.AddAuthorization(o=>o.AddPolicy("LabReader",p=>p.RequireRole("admin","auditor")));
builder.Services.AddRateLimiter(o=>o.AddFixedWindowLimiter("login",x=>{x.PermitLimit=10;x.Window=TimeSpan.FromMinutes(1);x.QueueLimit=0;}));
await using var app=builder.Build();
Auth0WebLab.UseOriginGuard(app);
app.UseRouting();
app.UseRateLimiter();
app.UseAuthentication();
app.UseAuthorization();
Auth0WebLab.Map(app);
Auth0WebLab.MapCatalog(app);
app.MapGet("/test/api",()=>Results.Ok()).RequireAuthorization("LabReader");
// This route exists ONLY in this standalone test executable, never in the API.
var admission=Convert.ToHexString(RandomNumberGenerator.GetBytes(32));
app.MapPost("/test/session/{role}",async (HttpContext c,string role)=>{
    if(c.Request.Headers["X-Test-Admission"].ToString()!=admission || role is not ("admin" or "auditor"))
        return Results.NotFound();
    var identity=new ClaimsIdentity(new[]{new Claim(ClaimTypes.NameIdentifier,role),new Claim(ClaimTypes.Role,role)},"LotoWebCookie");
    await c.SignInAsync("LotoWebCookie",new ClaimsPrincipal(identity));
    return Results.NoContent();
});
await app.StartAsync();
try
{
    using var handler=new HttpClientHandler {
        AllowAutoRedirect=false, UseCookies=false,
        ServerCertificateCustomValidationCallback=(request,remote,chain,errors)=>
            request.RequestUri?.Host=="localhost" && remote is not null &&
            remote.GetCertHashString(HashAlgorithmName.SHA256)==cert.GetCertHashString(HashAlgorithmName.SHA256) &&
            (errors & ~SslPolicyErrors.RemoteCertificateChainErrors)==SslPolicyErrors.None
    };
    using var client=new HttpClient(handler){BaseAddress=new Uri("https://localhost:7043"),Timeout=TimeSpan.FromSeconds(10)};
    async Task<HttpResponseMessage> Send(string path,HttpMethod? method=null,string? cookie=null,string? origin=null,string? csrf=null,bool issue=false)
    {
        using var message=new HttpRequestMessage(method??HttpMethod.Get,path);
        if(cookie is not null)message.Headers.Add("Cookie",cookie);
        if(origin is not null)message.Headers.Add("Origin",origin);
        if(csrf is not null)message.Headers.Add("X-Loto-CSRF",csrf);
        if(issue)message.Headers.Add("X-Test-Admission",admission);
        return await client.SendAsync(message);
    }
    void Check(bool ok,string name){if(!ok)throw new InvalidOperationException(name);Console.WriteLine("PASS authenticated web: "+name);}
    string CookieValue(HttpResponseMessage r,string name)=>r.Headers.GetValues("Set-Cookie").Single(x=>x.StartsWith(name+"=",StringComparison.Ordinal)).Split(';')[0];
    foreach(var role in new[]{"admin","auditor"})
    {
        using var issued=await Send("/test/session/"+role,HttpMethod.Post,issue:true);
        Check(issued.StatusCode==HttpStatusCode.NoContent,role+" synthetic session issued");
        var attributes=issued.Headers.GetValues("Set-Cookie").Single(x=>x.StartsWith("__Host-LotoWeb="));
        Check(attributes.Contains("; secure",StringComparison.OrdinalIgnoreCase)&&attributes.Contains("; httponly",StringComparison.OrdinalIgnoreCase)&&attributes.Contains("path=/",StringComparison.OrdinalIgnoreCase),role+" secure cookie");
        var cookie=CookieValue(issued,"__Host-LotoWeb");
        using var session=await Send("/auth/session",cookie:cookie);
        var body=await session.Content.ReadFromJsonAsync<System.Text.Json.JsonElement>();
        Check(session.StatusCode==HttpStatusCode.OK&&body.GetProperty("role").GetString()==role,role+" mapped web session");
        var token=body.GetProperty("csrf").GetString()!;
        var cookies=cookie+"; "+CookieValue(session,"__Host-LotoCSRF");
        using var api=await Send("/test/api",cookie:cookies);
        Check(api.StatusCode==HttpStatusCode.Unauthorized,role+" valid cookie cannot authorize Bearer API");
        using var catalog=await Send("/auth/catalog",cookie:cookies);
        Check(catalog.StatusCode==HttpStatusCode.OK,role+" cookie catalog status "+(int)catalog.StatusCode);
        using var roleAllowed=await Send("/auth/e2e/role/"+role,cookie:cookies);
        Check(roleAllowed.StatusCode==HttpStatusCode.NoContent,role+" explicit role policy");
        var oppositeRole=role=="admin"?"auditor":"admin";
        using var roleDenied=await Send("/auth/e2e/role/"+oppositeRole,cookie:cookies);
        Check(roleDenied.StatusCode==HttpStatusCode.Forbidden,role+" opposite role denied");
        using var readerAllowed=await Send("/auth/e2e/role/reader",cookie:cookies);
        Check(readerAllowed.StatusCode==HttpStatusCode.NoContent,role+" reader policy");
        var catalogBody=await catalog.Content.ReadFromJsonAsync<System.Text.Json.JsonElement>();
        Check(catalogBody.ValueKind==System.Text.Json.JsonValueKind.Array && catalogBody.GetArrayLength()==2 && catalogBody.EnumerateArray().All(g=>g.GetProperty("mode").GetString()=="synthetic"),role+" synthetic catalog contract");
        using var cross=await Send("/auth/logout",HttpMethod.Post,cookies,"https://invalid.example",token);
        Check(cross.StatusCode==HttpStatusCode.Forbidden,role+" foreign origin rejected");
        using var missing=await Send("/auth/logout",HttpMethod.Post,cookies,"https://localhost:7043");
        Check(missing.StatusCode==HttpStatusCode.Forbidden,role+" missing CSRF rejected");
        using var wrong=await Send("/auth/logout",HttpMethod.Post,cookies,"https://localhost:7043","forged");
        Check(wrong.StatusCode==HttpStatusCode.Forbidden,role+" invalid CSRF rejected");
        using var form=new HttpRequestMessage(HttpMethod.Post,"/auth/logout") { Content=new FormUrlEncodedContent(new Dictionary<string,string>{{"__RequestVerificationToken",token}}) };
        form.Headers.Add("Cookie",cookies);
        form.Headers.Add("Origin","https://localhost:7043");
        using var logout=await client.SendAsync(form);
        Check(logout.StatusCode==HttpStatusCode.Redirect && logout.Headers.Location?.Host=="lotogames.us.auth0.com" &&
            logout.Headers.Location.AbsolutePath=="/v2/logout",role+" fixed provider logout redirect");
        using var replay=await Send("/auth/session",cookie:cookie);
        Check(replay.StatusCode==HttpStatusCode.Unauthorized,role+" copied session cookie revoked");
        using var denied=await Send("/auth/catalog",cookie:cookie);
        Check(denied.StatusCode==HttpStatusCode.Unauthorized,role+" revoked cookie cannot read catalog");
    }
}
finally { await app.StopAsync(); }
