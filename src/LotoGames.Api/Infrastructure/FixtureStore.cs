using System.Text.Json;
using LotoGames.Api.Application;
namespace LotoGames.Api.Infrastructure;
public sealed class FixtureStore : ILabStore
{
    private readonly JsonElement _root;
    public FixtureStore(string path) { using var document = JsonDocument.Parse(File.ReadAllText(path)); _root = document.RootElement.Clone(); }
    public string Mode => "synthetic";
    public Task<bool> Ready(CancellationToken ct) => Task.FromResult(true);
    public Task<JsonElement> Read(string view, CancellationToken ct) => Task.FromResult(_root.GetProperty(view));
    public Task<RegistrationOutcome> Register(Registration input, CancellationToken ct) => throw new NotSupportedException("Fixture read-only");
}
