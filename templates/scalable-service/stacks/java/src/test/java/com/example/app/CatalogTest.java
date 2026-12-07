package com.example.app;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.example.app.modules.catalog.CatalogModule;
import com.example.app.modules.catalog.CatalogService;
import com.example.app.modules.catalog.Product;
import com.example.app.modules.catalog.ProductNotFoundException;
import java.util.List;
import org.junit.jupiter.api.Test;

class CatalogTest {
    private final CatalogService catalog = CatalogModule.inMemory(List.of(new Product("TEA-001", "Green tea", 450)));

    @Test
    void returnsKnownProduct() {
        assertEquals(450, catalog.getProduct("TEA-001").unitPriceMinor());
    }

    @Test
    void unknownSkuThrowsProductNotFound() {
        ProductNotFoundException error = assertThrows(ProductNotFoundException.class, () -> catalog.getProduct("NOPE"));
        assertEquals("NOPE", error.sku());
    }

    @Test
    void negativePriceIsRejected() {
        assertThrows(IllegalArgumentException.class, () -> new Product("BAD", "Bad", -1));
    }
}
