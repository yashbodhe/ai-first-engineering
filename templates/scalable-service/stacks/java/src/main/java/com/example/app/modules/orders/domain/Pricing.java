package com.example.app.modules.orders.domain;

import com.example.app.modules.orders.InvalidOrderException;
import com.example.app.modules.orders.OrderLine;
import com.example.app.modules.orders.PricedLine;
import java.util.ArrayList;
import java.util.List;
import java.util.function.ToLongFunction;

/** Pure pricing logic: no I/O, no clock, no randomness. */
public final class Pricing {
    private Pricing() {}

    public static List<PricedLine> priceLines(List<OrderLine> lines, ToLongFunction<String> unitPriceOf) {
        if (lines.isEmpty()) {
            throw new InvalidOrderException("an order needs at least one line");
        }
        List<PricedLine> priced = new ArrayList<>(lines.size());
        for (OrderLine line : lines) {
            if (line.quantity() <= 0) {
                throw new InvalidOrderException(
                        "quantity must be > 0 for " + line.sku() + ", got " + line.quantity());
            }
            priced.add(new PricedLine(line.sku(), line.quantity(), unitPriceOf.applyAsLong(line.sku())));
        }
        return List.copyOf(priced);
    }
}
