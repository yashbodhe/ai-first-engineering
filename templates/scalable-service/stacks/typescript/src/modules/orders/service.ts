import type { CatalogService } from "../catalog/index.ts";
import type { Order, OrderLine, OrderRepository } from "./domain/model.ts";
import { priceLines } from "./domain/pricing.ts";

export class OrdersService {
  readonly #catalog: CatalogService;
  readonly #orders: OrderRepository;
  readonly #nextId: () => string;

  constructor(catalog: CatalogService, orders: OrderRepository, nextId: () => string) {
    this.#catalog = catalog;
    this.#orders = orders;
    this.#nextId = nextId;
  }

  placeOrder(lines: readonly OrderLine[]): Order {
    const priced = priceLines(lines, (sku) => this.#catalog.getProduct(sku).unitPriceMinor);
    const order: Order = Object.freeze({
      id: this.#nextId(),
      lines: priced,
      totalMinor: priced.reduce((sum, line) => sum + line.subtotalMinor, 0),
    });
    this.#orders.save(order);
    return order;
  }

  getOrder(orderId: string): Order | undefined {
    return this.#orders.get(orderId);
  }
}
