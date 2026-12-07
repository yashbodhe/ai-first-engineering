package com.example.app.modules.orders;

import com.example.app.modules.catalog.CatalogService;
import com.example.app.modules.orders.domain.Pricing;
import java.util.List;
import java.util.Optional;
import java.util.function.Supplier;

public final class OrdersService {
    private final CatalogService catalog;
    private final OrderRepository orders;
    private final Supplier<String> nextId;

    public OrdersService(CatalogService catalog, OrderRepository orders, Supplier<String> nextId) {
        this.catalog = catalog;
        this.orders = orders;
        this.nextId = nextId;
    }

    public Order placeOrder(List<OrderLine> lines) {
        List<PricedLine> priced = Pricing.priceLines(lines, sku -> catalog.getProduct(sku).unitPriceMinor());
        Order order = new Order(nextId.get(), priced);
        orders.save(order);
        return order;
    }

    public Optional<Order> getOrder(String orderId) {
        return orders.get(orderId);
    }
}
