using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.IdentityModel.Tokens;
using System.Security.Claims;
namespace LotoGames.Api.Modules.Security;
// Resource server integration. No identity provider is provisioned by this code.
public static class OidcLab
{
    public static bool Configure(IServiceCollection services)
    {
        var authority=Environment.GetEnvironmentVariable("LOTO_OIDC_AUTHORITY");
        if(string.IsNullOrWhiteSpace(authority))
        {
            services.AddAuthentication("LabBearer").AddScheme<AuthenticationSchemeOptions,LabAuthenticationHandler>("LabBearer",null);
            return false;
        }
        string Required(string name)=>Environment.GetEnvironmentVariable(name) is {Length:>0} v?v:throw new InvalidOperationException($"Missing {name}");
        var issuer=Required("LOTO_OIDC_ISSUER"); var audience=Required("LOTO_OIDC_AUDIENCE");
        var admin=Required("LOTO_OIDC_ADMIN_SUB");var auditor=Required("LOTO_OIDC_AUDITOR_SUB");
        if(!Uri.TryCreate(authority,UriKind.Absolute,out var url)||url.Scheme!="https"||!string.IsNullOrEmpty(url.UserInfo)||!string.IsNullOrEmpty(url.Query)||!string.IsNullOrEmpty(url.Fragment)||admin==auditor)
            throw new InvalidOperationException("Invalid OIDC configuration");
        services.AddAuthentication("OidcBearer").AddJwtBearer("OidcBearer",o=>{
            o.Authority=authority;o.RequireHttpsMetadata=true;o.MapInboundClaims=false;
            o.TokenValidationParameters=new TokenValidationParameters{
                ValidateIssuer=true,ValidIssuer=issuer,ValidateAudience=true,ValidAudience=audience,
                ValidateIssuerSigningKey=true,RequireSignedTokens=true,RequireExpirationTime=true,ValidateLifetime=true,
                ValidTypes=new[]{"at+jwt","application/at+jwt"},ClockSkew=TimeSpan.FromSeconds(30)
            };
            o.Events=new JwtBearerEvents{OnTokenValidated=c=>{
                // Never trust external role claims. Only two explicit synthetic staff accounts.
                var sub=c.Principal?.FindFirst("sub")?.Value;
                var role=sub==admin?"admin":sub==auditor?"auditor":null;
                if(role is null||!string.Equals(c.SecurityToken.Issuer,issuer,StringComparison.Ordinal)) {c.Fail("Unassigned laboratory subject");return Task.CompletedTask;}
                c.Principal=new ClaimsPrincipal(new ClaimsIdentity(new[]{new Claim(ClaimTypes.NameIdentifier,role),new Claim(ClaimTypes.Name,role),new Claim(ClaimTypes.Role,role)},"OidcBearer"));
                return Task.CompletedTask;
            }};
        });
        return true;
    }
}
