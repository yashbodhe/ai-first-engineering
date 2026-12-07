using System;

namespace App.Modules.Catalog.Domain;

internal static class PriceRules
{
    public static void EnsureValid(long unitPriceMinor)
    {
        if (unitPriceMinor < 0)
        {
            throw new ArgumentOutOfRangeException(nameof(unitPriceMinor), unitPriceMinor, "must be >= 0");
        }
    }
}
