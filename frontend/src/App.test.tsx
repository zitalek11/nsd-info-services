import { describe, expect, it } from "vitest";
import { ROUTE_SMOKE } from "./testRoutes";

describe("routes", () => {
  it("has home and product paths", () => {
    expect(ROUTE_SMOKE).toContain("/");
    expect(ROUTE_SMOKE).toContain("/cki");
    expect(ROUTE_SMOKE).toContain("/cki/financial-statements");
    expect(ROUTE_SMOKE).toContain("/valuation/fair-value");
    expect(ROUTE_SMOKE).toContain("/pif/quotes");
  });
});
