import type { Product, ProductRepository } from "../domain/model.ts";

export class InMemoryProductRepository implements ProductRepository {
  readonly #bySku: Map<string, Product>;

  constructor(products: Iterable<Product> = []) {
    this.#bySku = new Map([...products].map((p) => [p.sku, p]));
  }

  get(sku: string): Product | undefined {
    return this.#bySku.get(sku);
  }
}
