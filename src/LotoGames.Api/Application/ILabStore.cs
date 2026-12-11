using System.Text.Json;
namespace LotoGames.Api.Application;
public sealed record Player(Guid Id, string PublicAlias, bool Synthetic);
public sealed record Registration(Guid RegistrationKey, string? PublicAlias);
public sealed record RegistrationOutcome(Player Player, bool Created, bool Conflict);
public interface ILabStore
{
    string Mode { get; }
    Task<bool> Ready(CancellationToken ct);
    Task<JsonElement> Read(string view, CancellationToken ct);
    Task<RegistrationOutcome> Register(Registration input, CancellationToken ct);
}
