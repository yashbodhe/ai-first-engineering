using System;

namespace App.Modules.Catalog;

public sealed class ProductNotFoundException(string sku) : Exception($"product not found: {sku}")
{
    public string Sku { get; } = sku;
}
