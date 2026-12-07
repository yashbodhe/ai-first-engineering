package com.example.app.modules.orders;

import java.util.List;

public record Order(String id, List<PricedLine> lines) {
    public Order {
        lines = List.copyOf(lines);
    }

    public long totalMinor() {
        return lines.stream().mapToLong(PricedLine::subtotalMinor).sum();
    }
}
