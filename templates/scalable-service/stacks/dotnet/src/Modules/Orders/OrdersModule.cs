using System;
using App.Modules.Catalog;
using App.Modules.Orders.Adapters;

namespace App.Modules.Orders;

/// <summary>Factory for wiring the module; adapters stay internal.</summary>
public static class OrdersModule
{
    public static OrdersService InMemory(CatalogService catalog, Func<string> nextId) =>
        new(catalog, new InMemoryOrderRepository(), nextId);
}
