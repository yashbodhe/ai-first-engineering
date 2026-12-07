package com.example.app.modules.orders;

public record PricedLine(String sku, int quantity, long unitPriceMinor) {
    public long subtotalMinor() {
        return quantity * unitPriceMinor;
    }
}
