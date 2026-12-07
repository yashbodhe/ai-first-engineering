import assert from "node:assert/strict";
import { test } from "node:test";
import { CatalogService, InMemoryProductRepository, ProductNotFound, product } from "./index.ts";

const catalog = new CatalogService(new InMemoryProductRepository([product("TEA-001", "Green tea", 450)]));

test("returns a known product", () => {
  assert.equal(catalog.getProduct("TEA-001").unitPriceMinor, 450);
});

test("unknown sku throws ProductNotFound", () => {
  assert.throws(() => catalog.getProduct("NOPE"), (err: unknown) => err instanceof ProductNotFound && err.sku === "NOPE");
});

test("rejects negative and fractional prices", () => {
  for (const bad of [-1, 4.5]) {
    assert.throws(() => product("BAD", "Bad", bad), RangeError, `price ${bad}`);
  }
});
