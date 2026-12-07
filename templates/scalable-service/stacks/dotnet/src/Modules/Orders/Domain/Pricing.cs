using System;
using System.Collections.Generic;
using System.Linq;

namespace App.Modules.Orders.Domain;

/// <summary>Pure pricing logic: no I/O, no clock, no randomness.</summary>
internal static class Pricing
{
    public static IReadOnlyList<PricedLine> PriceLines(IReadOnlyList<OrderLine> lines, Func<string, long> unitPriceOf)
    {
        if (lines.Count == 0)
        {
            throw new InvalidOrderException("an order needs at least one line");
        }

        return lines
            .Select(line => line.Quantity > 0
                ? new PricedLine(line.Sku, line.Quantity, unitPriceOf(line.Sku))
                : throw new InvalidOrderException($"quantity must be > 0 for {line.Sku}, got {line.Quantity}"))
            .ToList();
    }
}
