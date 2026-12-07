using System.Collections.Generic;
using App.Modules.Catalog.Adapters;

namespace App.Modules.Catalog;

/// <summary>Factory for wiring the module; adapters stay internal.</summary>
public static class CatalogModule
{
    public static CatalogService InMemory(IEnumerable<Product> products) =>
        new(new InMemoryProductRepository(products));
}
