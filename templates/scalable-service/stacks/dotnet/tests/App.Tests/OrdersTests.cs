using System;
using System.Collections.Generic;
using App.Modules.Catalog;
using App.Modules.Orders;
using Xunit;

namespace App.Tests;

public sealed class OrdersTests
{
    private static OrdersService BuildService()
    {
        var catalog = CatalogModule.InMemory(
        [
            new Product("TEA-001", "Green tea", 450),
            new Product("MUG-002", "Mug", 1200),
        ]);
        var n = 0;
        return OrdersModule.InMemory(catalog, () => $"ord-{++n}");
    }

    public static TheoryData<string, OrderLine[], long> Totals => new()
    {
        { "single line", [new("TEA-001", 1)], 450 },
        { "quantity multiplies", [new("TEA-001", 3)], 1350 },
        { "lines add up", [new("TEA-001", 2), new("MUG-002", 1)], 2100 },
    };

    [Theory]
    [MemberData(nameof(Totals))]
    public void ComputesTotal(string name, OrderLine[] lines, long expected) =>
        Assert.True(BuildService().PlaceOrder(lines).TotalMinor == expected, name);

    [Fact]
    public void PlacedOrderIsStoredAndRetrievable()
    {
        var service = BuildService();
        var order = service.PlaceOrder([new OrderLine("TEA-001", 1)]);
        Assert.Equal("ord-1", order.Id);
        Assert.Same(order, service.GetOrder("ord-1"));
    }

    public static TheoryData<string, OrderLine[], Type> Rejections => new()
    {
        { "empty order", [], typeof(InvalidOrderException) },
        { "zero quantity", [new("TEA-001", 0)], typeof(InvalidOrderException) },
        { "negative quantity", [new("TEA-001", -2)], typeof(InvalidOrderException) },
        { "unknown product", [new("NOPE", 1)], typeof(ProductNotFoundException) },
    };

    [Theory]
    [MemberData(nameof(Rejections))]
    public void RejectsInvalidOrders(string name, OrderLine[] lines, Type error)
    {
        var service = BuildService();
        var thrown = Record.Exception(() => service.PlaceOrder(lines));
        Assert.True(thrown?.GetType() == error, $"{name}: expected {error.Name}, got {thrown?.GetType().Name ?? "nothing"}");
        Assert.Null(service.GetOrder("ord-1"));
    }

    [Fact]
    public void CompositionRootWiresTheApp() =>
        Assert.Equal(2100, Composition.BuildOrders().PlaceOrder(
            new List<OrderLine> { new("TEA-001", 2), new("MUG-002", 1) }).TotalMinor);
}
