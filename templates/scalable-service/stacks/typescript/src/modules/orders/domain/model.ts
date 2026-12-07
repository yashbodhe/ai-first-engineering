export class OrdersError extends Error {}

export class InvalidOrder extends OrdersError {}

export interface OrderLine {
  readonly sku: string;
  readonly quantity: number;
}

export interface PricedLine extends OrderLine {
  readonly unitPriceMinor: number;
  readonly subtotalMinor: number;
}

export interface Order {
  readonly id: string;
  readonly lines: readonly PricedLine[];
  readonly totalMinor: number;
}

export interface OrderRepository {
  save(order: Order): void;
  get(orderId: string): Order | undefined;
}
