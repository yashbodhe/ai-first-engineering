// Composition root: the only place that chooses concrete adapters and wires modules together.
import { CatalogService, InMemoryProductRepository, product } from "./modules/catalog/index.ts";
import { InMemoryOrderRepository, OrdersService } from "./modules/orders/index.ts";

export function buildApp(): OrdersService {
  const catalog = new CatalogService(
    new InMemoryProductRepository([product("TEA-001", "Green tea", 450), product("MUG-002", "Ceramic mug", 1200)]),
  );
  let n = 0;
  return new OrdersService(catalog, new InMemoryOrderRepository(), () => `ord-${++n}`);
}

if (import.meta.main) {
  const order = buildApp().placeOrder([
    { sku: "TEA-001", quantity: 2 },
    { sku: "MUG-002", quantity: 1 },
  ]);
  console.log(`${order.id}: total ${order.totalMinor} minor units`);
}
