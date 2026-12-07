using System;
using App.Modules.Catalog;
using Xunit;

namespace App.Tests;

public sealed class CatalogTests
{
    private readonly CatalogService _catalog = CatalogModule.InMemory([new Product("TEA-001", "Green tea", 450)]);

    [Fact]
    public void ReturnsKnownProduct() => Assert.Equal(450, _catalog.GetProduct("TEA-001").UnitPriceMinor);

    [Fact]
    public void UnknownSkuThrowsProductNotFound()
    {
        var error = Assert.Throws<ProductNotFoundException>(() => _catalog.GetProduct("NOPE"));
        Assert.Equal("NOPE", error.Sku);
    }

    [Fact]
    public void NegativePriceIsRejected() =>
        Assert.Throws<ArgumentOutOfRangeException>(() => new Product("BAD", "Bad", -1));
}
