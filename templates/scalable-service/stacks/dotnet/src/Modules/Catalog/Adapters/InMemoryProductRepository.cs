using System.Collections.Generic;
using System.Linq;

namespace App.Modules.Catalog.Adapters;

internal sealed class InMemoryProductRepository(IEnumerable<Product> products) : IProductRepository
{
    private readonly Dictionary<string, Product> _bySku = products.ToDictionary(p => p.Sku);

    public Product? Get(string sku) => _bySku.GetValueOrDefault(sku);
}
