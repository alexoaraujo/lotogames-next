using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.Extensions.Caching.Memory;
using System.Security.Cryptography;

namespace LotoGames.Api.Modules.Security;

// Single-process laboratory only; restart and eviction intentionally invalidate sessions.
public sealed class WebLabTicketStore : ITicketStore, IDisposable
{
    private readonly MemoryCache cache = new(new MemoryCacheOptions { SizeLimit = 256 });
    private readonly object gate = new();
    public Task<string> StoreAsync(AuthenticationTicket ticket)
    {
        lock (gate)
        {
            var key = Convert.ToHexString(RandomNumberGenerator.GetBytes(32));
            Save(key, ticket);
            if (!cache.TryGetValue(key, out AuthenticationTicket? _))
                throw new InvalidOperationException("Laboratory session capacity reached");
            return Task.FromResult(key);
        }
    }
    private void Save(string key, AuthenticationTicket ticket)
    {
        var now = DateTimeOffset.UtcNow;
        var maximum = now.AddMinutes(15);
        var expires = ticket.Properties.ExpiresUtc ?? maximum;
        if (expires > maximum) expires = maximum;
        if (expires <= now) { cache.Remove(key); return; }
        cache.Set(key, ticket, new MemoryCacheEntryOptions { Size = 1, AbsoluteExpiration = expires });
    }
    public Task RenewAsync(string key, AuthenticationTicket ticket)
    {
        lock (gate)
        {
            // A concurrent sign-out must not recreate a removed ticket.
            if (cache.TryGetValue(key, out AuthenticationTicket? existing) && existing is not null)
            {
                if (existing.Properties.ExpiresUtc is { } oldExpiry &&
                    (ticket.Properties.ExpiresUtc is null || ticket.Properties.ExpiresUtc > oldExpiry))
                    ticket.Properties.ExpiresUtc = oldExpiry;
                Save(key, ticket);
            }
        }
        return Task.CompletedTask;
    }
    public Task<AuthenticationTicket?> RetrieveAsync(string key)
    {
        lock (gate)
        {
            cache.TryGetValue(key, out AuthenticationTicket? ticket);
            return Task.FromResult(ticket);
        }
    }
    public Task RemoveAsync(string key)
    {
        lock (gate) cache.Remove(key);
        return Task.CompletedTask;
    }
    public void Dispose() => cache.Dispose();
}
