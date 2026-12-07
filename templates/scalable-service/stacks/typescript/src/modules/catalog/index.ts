// catalog public API. Other modules import from here only.
export { InMemoryProductRepository } from "./adapters/memory.ts";
export { CatalogService } from "./service.ts";
export { CatalogError, ProductNotFound, product } from "./domain/model.ts";
export type { Product, ProductRepository } from "./domain/model.ts";
