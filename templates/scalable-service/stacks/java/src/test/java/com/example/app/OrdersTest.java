package com.example.app;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.example.app.modules.catalog.CatalogModule;
import com.example.app.modules.catalog.Product;
import com.example.app.modules.catalog.ProductNotFoundException;
import com.example.app.modules.orders.InvalidOrderException;
import com.example.app.modules.orders.Order;
import com.example.app.modules.orders.OrderLine;
import com.example.app.modules.orders.OrdersModule;
import com.example.app.modules.orders.OrdersService;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;

class OrdersTest {
    private static OrdersService buildService() {
        var catalog = CatalogModule.inMemory(List.of(
                new Product("TEA-001", "Green tea", 450),
                new Product("MUG-002", "Mug", 1200)));
        var counter = new AtomicInteger();
        return OrdersModule.inMemory(catalog, () -> "ord-" + counter.incrementAndGet());
    }

    static Stream<Arguments> totals() {
        return Stream.of(
                Arguments.of("single line", List.of(new OrderLine("TEA-001", 1)), 450L),
                Arguments.of("quantity multiplies", List.of(new OrderLine("TEA-001", 3)), 1350L),
                Arguments.of("lines add up", List.of(new OrderLine("TEA-001", 2), new OrderLine("MUG-002", 1)), 2100L));
    }

    @ParameterizedTest(name = "{0}")
    @MethodSource("totals")
    void computesTotal(String name, List<OrderLine> lines, long expected) {
        assertEquals(expected, buildService().placeOrder(lines).totalMinor(), name);
    }

    @Test
    void placedOrderIsStoredAndRetrievable() {
        OrdersService service = buildService();
        Order order = service.placeOrder(List.of(new OrderLine("TEA-001", 1)));
        assertEquals("ord-1", order.id());
        assertEquals(order, service.getOrder("ord-1").orElseThrow());
    }

    static Stream<Arguments> rejections() {
        return Stream.of(
                Arguments.of("empty order", List.of(), InvalidOrderException.class),
                Arguments.of("zero quantity", List.of(new OrderLine("TEA-001", 0)), InvalidOrderException.class),
                Arguments.of("negative quantity", List.of(new OrderLine("TEA-001", -2)), InvalidOrderException.class),
                Arguments.of("unknown product", List.of(new OrderLine("NOPE", 1)), ProductNotFoundException.class));
    }

    @ParameterizedTest(name = "{0}")
    @MethodSource("rejections")
    void rejectsInvalidOrders(String name, List<OrderLine> lines, Class<? extends RuntimeException> error) {
        OrdersService service = buildService();
        assertThrows(error, () -> service.placeOrder(lines), name);
        assertTrue(service.getOrder("ord-1").isEmpty(), "a rejected order must not be stored");
    }

    @Test
    void compositionRootWiresTheApp() {
        Order order = Composition.buildOrders()
                .placeOrder(List.of(new OrderLine("TEA-001", 2), new OrderLine("MUG-002", 1)));
        assertEquals(2100, order.totalMinor());
    }
}
