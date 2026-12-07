import assert from "node:assert/strict";
import { test } from "node:test";
import { CatalogService, InMemoryProductRepository, ProductNotFound, product } from "../catalog/index.ts";
import { InMemoryOrderRepository, InvalidOrder, OrdersService, type OrderLine } from "./index.ts";

function buildService(): OrdersService {
  const catalog = new CatalogService(
    new InMemoryProductRepository([product("TEA-001", "Green tea", 450), product("MUG-002", "Mug", 1200)]),
  );
  let n = 0;
  return new OrdersService(catalog, new InMemoryOrderRepository(), () => `ord-${++n}`);
}

const totals: Array<[string, OrderLine[], number]> = [
  ["single line", [{ sku: "TEA-001", quantity: 1 }], 450],
  ["quantity multiplies", [{ sku: "TEA-001", quantity: 3 }], 1350],
  ["lines add up", [{ sku: "TEA-001", quantity: 2 }, { sku: "MUG-002", quantity: 1 }], 2100],
];

for (const [name, lines, expected] of totals) {
  test(`total: ${name}`, () => {
    assert.equal(buildService().placeOrder(lines).totalMinor, expected);
  });
}

test("a placed order is stored and retrievable", () => {
  const service = buildService();
  const order = service.placeOrder([{ sku: "TEA-001", quantity: 1 }]);
  assert.equal(order.id, "ord-1");
  assert.deepEqual(service.getOrder("ord-1"), order);
});

const rejections: Array<[string, OrderLine[], new (...args: never[]) => Error]> = [
  ["empty order", [], InvalidOrder],
  ["zero quantity", [{ sku: "TEA-001", quantity: 0 }], InvalidOrder],
  ["fractional quantity", [{ sku: "TEA-001", quantity: 1.5 }], InvalidOrder],
  ["unknown product", [{ sku: "NOPE", quantity: 1 }], ProductNotFound],
];

for (const [name, lines, error] of rejections) {
  test(`rejects: ${name}`, () => {
    const service = buildService();
    assert.throws(() => service.placeOrder(lines), error);
    assert.equal(service.getOrder("ord-1"), undefined, "a rejected order must not be stored");
  });
}
