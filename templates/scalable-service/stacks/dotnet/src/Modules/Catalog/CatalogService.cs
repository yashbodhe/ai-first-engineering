namespace App.Modules.Catalog;

public sealed class CatalogService(IProductRepository products)
{
    public Product GetProduct(string sku) => products.Get(sku) ?? throw new ProductNotFoundException(sku);
}
