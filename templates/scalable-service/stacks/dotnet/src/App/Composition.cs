using App.Modules.Catalog;
using App.Modules.Orders;

namespace App;

/// <summary>Composition root: the only place that chooses adapters and wires modules together.</summary>
public static class Composition
{
    public static OrdersService BuildOrders()
    {
        var catalog = CatalogModule.InMemory(
        [
            new Product("TEA-001", "Green tea", 450),
            new Product("MUG-002", "Ceramic mug", 1200),
        ]);
        var counter = 0;
        return OrdersModule.InMemory(catalog, () => $"ord-{++counter}");
    }
}
