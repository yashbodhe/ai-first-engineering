package com.example.app.modules.catalog;

import com.example.app.modules.catalog.domain.PriceRules;

public record Product(String sku, String name, long unitPriceMinor) {
    public Product {
        PriceRules.ensureValid(unitPriceMinor);
    }
}
