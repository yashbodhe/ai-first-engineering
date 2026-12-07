package com.example.app;

import com.example.app.modules.catalog.CatalogModule;
import com.example.app.modules.catalog.CatalogService;
import com.example.app.modules.catalog.Product;
import com.example.app.modules.orders.OrdersModule;
import com.example.app.modules.orders.OrdersService;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;

/** Composition root: the only place that chooses adapters and wires modules together. */
public final class Composition {
    private Composition() {}

    public static OrdersService buildOrders() {
        CatalogService catalog = CatalogModule.inMemory(List.of(
                new Product("TEA-001", "Green tea", 450),
                new Product("MUG-002", "Ceramic mug", 1200)));
        AtomicInteger counter = new AtomicInteger();
        return OrdersModule.inMemory(catalog, () -> "ord-" + counter.incrementAndGet());
    }
}
