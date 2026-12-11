using System.Text.RegularExpressions;
using LotoGames.Api.Application;
namespace LotoGames.Api.Modules.Identity;
public static class IdentityRules
{
    public static bool IsValid(Registration input) => input.RegistrationKey != Guid.Empty
        && input.PublicAlias is not null
        && Regex.IsMatch(input.PublicAlias, @"\ADEMO-[A-Za-z0-9_-]{1,40}\z", RegexOptions.CultureInvariant);
}
