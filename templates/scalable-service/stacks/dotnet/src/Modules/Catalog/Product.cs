using App.Modules.Catalog.Domain;

namespace App.Modules.Catalog;

public sealed record Product
{
    public Product(string sku, string name, long unitPriceMinor)
    {
        PriceRules.EnsureValid(unitPriceMinor);
        Sku = sku;
        Name = name;
        UnitPriceMinor = unitPriceMinor;
    }

    public string Sku { get; }

    public string Name { get; }

    public long UnitPriceMinor { get; }
}
