import type { Order, OrderRepository } from "../domain/model.ts";

export class InMemoryOrderRepository implements OrderRepository {
  readonly #orders = new Map<string, Order>();

  save(order: Order): void {
    this.#orders.set(order.id, order);
  }

  get(orderId: string): Order | undefined {
    return this.#orders.get(orderId);
  }
}
