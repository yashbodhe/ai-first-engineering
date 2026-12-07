using System.Collections.Generic;
using System.Linq;

namespace App.Modules.Orders;

public sealed record OrderLine(string Sku, int Quantity);

public sealed record PricedLine(string Sku, int Quantity, long UnitPriceMinor)
{
    public long SubtotalMinor => Quantity * UnitPriceMinor;
}

public sealed record Order(string Id, IReadOnlyList<PricedLine> Lines)
{
    public long TotalMinor => Lines.Sum(line => line.SubtotalMinor);
}
