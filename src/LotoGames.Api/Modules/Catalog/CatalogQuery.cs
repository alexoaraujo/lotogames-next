using System.Text.Json;
using LotoGames.Api.Application;
namespace LotoGames.Api.Modules.Catalog;
public sealed class CatalogQuery(ILabStore store)
{
    public Task<JsonElement> Execute(CancellationToken ct) => store.Read("catalog",ct);
}
