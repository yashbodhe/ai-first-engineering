package com.example.app.modules.catalog;

import java.util.Optional;

public interface ProductRepository {
    Optional<Product> get(String sku);
}
