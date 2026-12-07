namespace App.Modules.Catalog;

public interface IProductRepository
{
    Product? Get(string sku);
}
