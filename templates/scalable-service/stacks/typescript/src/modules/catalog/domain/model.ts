export class CatalogError extends Error {}

export class ProductNotFound extends CatalogError {
  readonly sku: string;

  constructor(sku: string) {
    super(`product not found: ${sku}`);
    this.sku = sku;
  }
}

export interface Product {
  readonly sku: string;
  readonly name: string;
  readonly unitPriceMinor: number;
}

export function product(sku: string, name: string, unitPriceMinor: number): Product {
  if (!Number.isSafeInteger(unitPriceMinor) || unitPriceMinor < 0) {
    throw new RangeError(`unitPriceMinor must be a non-negative integer, got ${unitPriceMinor}`);
  }
  return Object.freeze({ sku, name, unitPriceMinor });
}

export interface ProductRepository {
  get(sku: string): Product | undefined;
}
