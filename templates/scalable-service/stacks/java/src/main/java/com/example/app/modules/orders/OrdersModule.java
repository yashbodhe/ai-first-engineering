package com.example.app.modules.orders;

import com.example.app.modules.catalog.CatalogService;
import com.example.app.modules.orders.adapters.InMemoryOrderRepository;
import java.util.function.Supplier;

/** Factory for wiring the module; callers never touch the adapters package. */
public final class OrdersModule {
    private OrdersModule() {}

    public static OrdersService inMemory(CatalogService catalog, Supplier<String> nextId) {
        return new OrdersService(catalog, new InMemoryOrderRepository(), nextId);
    }
}
