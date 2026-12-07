package com.example.app.modules.catalog;

public final class ProductNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    private final String sku;

    public ProductNotFoundException(String sku) {
        super("product not found: " + sku);
        this.sku = sku;
    }

    public String sku() {
        return sku;
    }
}
