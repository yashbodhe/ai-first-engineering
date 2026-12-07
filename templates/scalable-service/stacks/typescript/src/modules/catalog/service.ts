import { ProductNotFound, type Product, type ProductRepository } from "./domain/model.ts";

export class CatalogService {
  readonly #products: ProductRepository;

  constructor(products: ProductRepository) {
    this.#products = products;
  }

  getProduct(sku: string): Product {
    const found = this.#products.get(sku);
    if (found === undefined) throw new ProductNotFound(sku);
    return found;
  }
}
