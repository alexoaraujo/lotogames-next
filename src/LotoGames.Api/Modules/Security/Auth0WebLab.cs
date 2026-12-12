using Microsoft.AspNetCore.Antiforgery;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Authentication.OpenIdConnect;
using Microsoft.IdentityModel.Protocols.OpenIdConnect;
using Microsoft.IdentityModel.Tokens;
using System.Security.Claims;
using LotoGames.Api.Modules.Catalog;
using Microsoft.Extensions.FileProviders;

namespace LotoGames.Api.Modules.Security;

// Optional, loopback-only web identity laboratory. API policies remain Bearer-only.
public static class Auth0WebLab
{
    const string Cookie = "LotoWebCookie", Oidc = "LotoWebOidc";
    const string Origin = "https://localhost:7043";
    const string Authority = "https://lotogames.us.auth0.com";

    public static bool Configure(IServiceCollection services, bool externalOidc)
    {
        var enabled = Environment.GetEnvironmentVariable("LOTO_OIDC_WEB_ENABLED");
        if (string.IsNullOrEmpty(enabled) || enabled == "false") return false;
        string Required(string key) => Environment.GetEnvironmentVariable(key) is {Length: > 0} value
            ? value : throw new InvalidOperationException($"Missing {key}");
        if (enabled != "true" || !externalOidc ||
            Required("LOTO_OIDC_AUTHORITY") != Authority ||
            Required("LOTO_OIDC_ISSUER") != Authority + "/")
            throw new InvalidOperationException("Invalid web OIDC laboratory configuration");
        var client = Required("LOTO_OIDC_CLIENT_ID");
        var secret = Required("LOTO_OIDC_CLIENT_SECRET");
        var admin = Required("LOTO_OIDC_ADMIN_SUB");
        var auditor = Required("LOTO_OIDC_AUDITOR_SUB");
        if (admin == auditor) throw new InvalidOperationException("Distinct laboratory subjects required");
        // Do not change default API authentication scheme.
        services.AddAuthentication()
            .AddCookie(Cookie, o => {
                o.Cookie.Name = "__Host-LotoWeb";
                o.Cookie.Path = "/";
                o.Cookie.HttpOnly = true;
                o.Cookie.SecurePolicy = CookieSecurePolicy.Always;
                o.Cookie.SameSite = SameSiteMode.Lax;
                o.ExpireTimeSpan = TimeSpan.FromMinutes(15);
                o.SlidingExpiration = false;
                o.Events.OnRedirectToLogin = c => { c.Response.StatusCode = 401; return Task.CompletedTask; };
                o.Events.OnRedirectToAccessDenied = c => { c.Response.StatusCode = 403; return Task.CompletedTask; };
            })
            .AddOpenIdConnect(Oidc, o => {
                o.SignInScheme = Cookie;
                o.Authority = Authority;
                o.ClientId = client;
                o.ClientSecret = secret;
                o.CallbackPath = "/callback";
                o.RequireHttpsMetadata = true;
                o.ResponseType = OpenIdConnectResponseType.Code;
                o.UsePkce = true;
                o.MapInboundClaims = false;
                o.SaveTokens = false;
                o.UseTokenLifetime = false;
                o.Scope.Clear();
                o.Scope.Add("openid");
                o.Scope.Add("profile");
                o.Scope.Add("email");
                o.CorrelationCookie.SecurePolicy = CookieSecurePolicy.Always;
                o.NonceCookie.SecurePolicy = CookieSecurePolicy.Always;
                o.TokenValidationParameters = new TokenValidationParameters {
                    ValidateIssuer = true, ValidIssuer = Authority + "/",
                    ValidateAudience = true, ValidAudience = client,
                    RequireSignedTokens = true, ValidateIssuerSigningKey = true,
                    ValidateLifetime = true, RequireExpirationTime = true,
                    ValidAlgorithms = new[] { SecurityAlgorithms.RsaSha256 },
                    ClockSkew = TimeSpan.FromSeconds(30)
                };
                o.Events.OnRedirectToIdentityProvider = c => {
                    // This BFF uses the validated ID token only to establish its cookie session.
                    // It does not call the resource server, so do not request an API audience here.
                    if (c.Properties.Items.TryGetValue("recover", out var recover) && recover == "true")
                        c.ProtocolMessage.Prompt = "login";
                    return Task.CompletedTask;
                };
                o.Events.OnTokenValidated = c => {
                    var sub = c.Principal?.FindFirst("sub")?.Value;
                    var role = sub == admin ? "admin" : sub == auditor ? "auditor" : null;
                    if (role is null || c.SecurityToken.Issuer != Authority + "/")
                        c.Fail("Unassigned laboratory subject");
                    // Preserve validated OIDC claims until protocol/nonce validation completes.
                    return Task.CompletedTask;
                };
                o.Events.OnTicketReceived = c => {
                    var sub = c.Principal?.FindFirst("sub")?.Value;
                    var role = sub == admin ? "admin" : sub == auditor ? "auditor" : null;
                    if (role is null) { c.Fail("Unassigned laboratory subject"); return Task.CompletedTask; }
                    c.Principal = new ClaimsPrincipal(new ClaimsIdentity(new[] {
                        new Claim(ClaimTypes.NameIdentifier, role), new Claim(ClaimTypes.Role, role)
                    }, Cookie));
                    return Task.CompletedTask;
                };
                o.Events.OnRemoteFailure = c => {
                    c.HandleResponse();
                    c.Response.StatusCode = 400;
                    return c.Response.WriteAsync("Falha de autenticacao OIDC.");
                };
            });
        services.AddSingleton<WebLabTicketStore>();
        services.AddOptions<CookieAuthenticationOptions>(Cookie)
            .Configure<WebLabTicketStore>((o, store) => o.SessionStore = store);
        services.AddAntiforgery(o => {
            o.HeaderName = "X-Loto-CSRF";
            o.Cookie.Name = "__Host-LotoCSRF";
            o.Cookie.Path = "/";
            o.Cookie.HttpOnly = true;
            o.Cookie.SecurePolicy = CookieSecurePolicy.Always;
            o.Cookie.SameSite = SameSiteMode.Strict;
        });
        return true;
    }

    public static void UseOriginGuard(WebApplication app)
    {
        app.Use(async (c, next) => {
            if (c.Request.Path.StartsWithSegments("/app") || c.Request.Path.StartsWithSegments("/auth") || c.Request.Path == "/callback" || c.Request.Path == "/")
            {
                if (!c.Request.IsHttps || c.Request.Host.Value != "localhost:7043")
                { c.Response.StatusCode = 400; return; }
            }
            await next(c);
        });
    }

    // Serve only the built React index and assets, never the source tree or environment files.
    public static void UseFrontend(WebApplication app)
    {
        var dist = Environment.GetEnvironmentVariable("LOTO_WEB_DIST");
        if (string.IsNullOrEmpty(dist)) return;
        if (!Path.IsPathFullyQualified(dist) || !File.Exists(Path.Combine(dist,"index.html")) ||
            !Directory.Exists(Path.Combine(dist,"assets")))
            throw new InvalidOperationException("Invalid React build directory");
        app.UseStaticFiles(new StaticFileOptions {
            FileProvider = new PhysicalFileProvider(Path.Combine(dist,"assets")),
            RequestPath = "/app/assets",
            OnPrepareResponse = c => c.Context.Response.Headers.CacheControl = "no-store"
        });
        app.MapGet("/app/", () => Results.File(Path.Combine(dist,"index.html"),"text/html; charset=utf-8"));
        foreach (var (name, contentType) in new[] {
            ("manifest.webmanifest","application/manifest+json"),
            ("sw.js","text/javascript; charset=utf-8"),
            ("icon-192.png","image/png"),
            ("icon-512.png","image/png")
        })
        {
            var file = Path.Combine(dist,name);
            if (!File.Exists(file)) throw new InvalidOperationException("Missing PWA build asset: " + name);
            app.MapGet("/app/" + name, () => Results.File(file,contentType));
        }
    }
    public static void MapCatalog(WebApplication app)
    {
        app.MapGet("/auth/catalog", async (HttpContext c, CatalogQuery q, CancellationToken ct) => {
            var result = await c.AuthenticateAsync(Cookie);
            if (!result.Succeeded || result.Principal is null) return Results.Unauthorized();
            if (!result.Principal.IsInRole("admin") && !result.Principal.IsInRole("auditor"))
                return Results.StatusCode(403);
            return Results.Json(await q.Execute(ct));
        });
    }

    public static void Map(WebApplication app)
    {
        var destination = string.IsNullOrEmpty(Environment.GetEnvironmentVariable("LOTO_WEB_DIST")) ? "/auth/session" : "/app/";
        app.MapGet("/", () => Results.Content(
            "<!doctype html><html lang='pt-BR'><title>LotoGames Lab</title><h1>LotoGames Development</h1><a href='/auth/login'>Entrar</a> | <a href='/app/'>Interface React (quando configurada)</a> | <a href='/auth/recover'>Recuperar acesso</a><p>Na tela Auth0, selecione Esqueceu a senha.</p></html>",
            "text/html; charset=utf-8"));
        app.MapGet("/auth/login", () => Results.Challenge(new AuthenticationProperties { RedirectUri = destination }, new[] { Oidc }))
            .RequireRateLimiting("login");
        app.MapGet("/auth/recover", () => {
            var p = new AuthenticationProperties { RedirectUri = destination };
            p.Items["recover"] = "true";
            return Results.Challenge(p, new[] { Oidc });
        }).RequireRateLimiting("login");
        app.MapGet("/auth/session", async (HttpContext c, IAntiforgery csrf) => {
            var result = await c.AuthenticateAsync(Cookie);
            if (!result.Succeeded || result.Principal is null) return Results.Unauthorized();
            c.User = result.Principal;
            return Results.Json(new { role = c.User.FindFirstValue(ClaimTypes.Role), csrf = csrf.GetAndStoreTokens(c).RequestToken });
        });
        app.MapPost("/auth/logout", async (HttpContext c, IAntiforgery csrf) => {
            var result = await c.AuthenticateAsync(Cookie);
            if (!result.Succeeded || result.Principal is null) return Results.Unauthorized();
            c.User = result.Principal;
            if (!string.Equals(c.Request.Headers.Origin.ToString(), Origin, StringComparison.Ordinal))
                return Results.StatusCode(403);
            try { await csrf.ValidateRequestAsync(c); }
            catch (AntiforgeryValidationException) { return Results.StatusCode(403); }
            await c.SignOutAsync(Cookie);
            // Auth0 v2 logout uses fixed allowlisted returnTo, never user input.
            var client = Environment.GetEnvironmentVariable("LOTO_OIDC_CLIENT_ID")!;
            return Results.Redirect(Authority + "/v2/logout?client_id=" + Uri.EscapeDataString(client)
                + "&returnTo=" + Uri.EscapeDataString(Origin + "/"));
        });

        // Read-only role probes are available only in the disposable hosted E2E job.
        // They use the cookie scheme explicitly; the API remains Bearer-only.
        if (string.Equals(Environment.GetEnvironmentVariable("LOTO_E2E_DIAGNOSTICS_ENABLED"), "true", StringComparison.Ordinal))
        {
            var adminPolicy = new AuthorizationPolicyBuilder(Cookie).RequireRole("admin").Build();
            var auditorPolicy = new AuthorizationPolicyBuilder(Cookie).RequireRole("auditor").Build();
            var readerPolicy = new AuthorizationPolicyBuilder(Cookie).RequireRole("admin", "auditor").Build();
            app.MapGet("/auth/e2e/role/admin", () => Results.NoContent()).RequireAuthorization(adminPolicy);
            app.MapGet("/auth/e2e/role/auditor", () => Results.NoContent()).RequireAuthorization(auditorPolicy);
            app.MapGet("/auth/e2e/role/reader", () => Results.NoContent()).RequireAuthorization(readerPolicy);
        }
    }
}
