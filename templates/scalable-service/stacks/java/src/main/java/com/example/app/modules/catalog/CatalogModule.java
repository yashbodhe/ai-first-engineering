package com.example.app.modules.catalog;

import com.example.app.modules.catalog.adapters.InMemoryProductRepository;
import java.util.List;

/** Factory for wiring the module; callers never touch the adapters package. */
public final class CatalogModule {
    private CatalogModule() {}

    public static CatalogService inMemory(List<Product> products) {
        return new CatalogService(new InMemoryProductRepository(products));
    }
}
