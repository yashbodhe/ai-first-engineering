package com.example.app.modules.catalog;

public final class CatalogService {
    private final ProductRepository products;

    public CatalogService(ProductRepository products) {
        this.products = products;
    }

    public Product getProduct(String sku) {
        return products.get(sku).orElseThrow(() -> new ProductNotFoundException(sku));
    }
}
