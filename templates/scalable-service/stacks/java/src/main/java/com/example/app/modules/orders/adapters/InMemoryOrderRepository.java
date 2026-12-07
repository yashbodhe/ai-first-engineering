package com.example.app.modules.orders.adapters;

import com.example.app.modules.orders.Order;
import com.example.app.modules.orders.OrderRepository;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

public final class InMemoryOrderRepository implements OrderRepository {
    private final Map<String, Order> orders = new HashMap<>();

    @Override
    public void save(Order order) {
        orders.put(order.id(), order);
    }

    @Override
    public Optional<Order> get(String orderId) {
        return Optional.ofNullable(orders.get(orderId));
    }
}
