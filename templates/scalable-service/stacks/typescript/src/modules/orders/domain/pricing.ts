// Pure pricing logic: no I/O, no clock, no randomness.
import { InvalidOrder, type OrderLine, type PricedLine } from "./model.ts";

export function priceLines(lines: readonly OrderLine[], unitPriceOf: (sku: string) => number): PricedLine[] {
  if (lines.length === 0) throw new InvalidOrder("an order needs at least one line");
  return lines.map((line) => {
    if (!Number.isSafeInteger(line.quantity) || line.quantity <= 0) {
      throw new InvalidOrder(`quantity must be a positive integer for ${line.sku}, got ${line.quantity}`);
    }
    const unitPriceMinor = unitPriceOf(line.sku);
    return { ...line, unitPriceMinor, subtotalMinor: unitPriceMinor * line.quantity };
  });
}
