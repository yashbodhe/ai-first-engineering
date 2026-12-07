package com.example.app.modules.catalog.domain;

public final class PriceRules {
    private PriceRules() {}

    public static void ensureValid(long unitPriceMinor) {
        if (unitPriceMinor < 0) {
            throw new IllegalArgumentException("unitPriceMinor must be >= 0, got " + unitPriceMinor);
        }
    }
}
