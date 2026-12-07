package com.example.app.modules.catalog.adapters;

import com.example.app.modules.catalog.Product;
import com.example.app.modules.catalog.ProductRepository;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.function.Function;
import java.util.stream.Collectors;

public final class InMemoryProductRepository implements ProductRepository {
    private final Map<String, Product> bySku;

    public InMemoryProductRepository(List<Product> products) {
        this.bySku = products.stream().collect(Collectors.toUnmodifiableMap(Product::sku, Function.identity()));
    }

    @Override
    public Optional<Product> get(String sku) {
        return Optional.ofNullable(bySku.get(sku));
    }
}
