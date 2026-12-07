package com.example.app;

import com.example.app.modules.orders.Order;
import com.example.app.modules.orders.OrderLine;
import java.util.List;

public final class Main {
    private Main() {}

    public static void main(String[] args) {
        Order order = Composition.buildOrders()
                .placeOrder(List.of(new OrderLine("TEA-001", 2), new OrderLine("MUG-002", 1)));
        System.out.println(order.id() + ": total " + order.totalMinor() + " minor units");
    }
}
