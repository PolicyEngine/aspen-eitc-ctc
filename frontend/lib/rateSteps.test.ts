import { describe, expect, it } from "vitest";
import { rateSteps } from "./rateSteps";

const data = {
  income_range: [0, 500, 1000, 1500],
  baseline_mtr: [0.1, 1.2, 0.5, 0.5],
  reform_mtr: [-3, 0.2, 0.3, 0.3],
};
const nearest = (income: number, xMax: number, response = data) =>
  rateSteps(response, xMax).reduce((a, b) =>
    Math.abs(b.income - income) < Math.abs(a.income - income) ? b : a,
  );

describe("rateSteps", () => {
  it("covers the calculated range from end to end", () => {
    expect(rateSteps(data, 1500).map(({ income }) => income)).toEqual([
      0, 250, 750, 1250, 1500,
    ]);
  });

  it("finds the step an income is in", () => {
    expect(nearest(10, 1500)).toMatchObject({ start: 0, end: 500, reform: -2 });
    expect(nearest(510, 1500)).toMatchObject({ start: 500, end: 1000, baseline: 1.2 });
    expect(nearest(990, 1500)).toMatchObject({ start: 500, end: 1000, baseline: 1.2 });
    expect(nearest(1500, 1500)).toMatchObject({ start: 1000, end: 1500, baseline: 0.5 });
  });

  it("keeps a step that the chart's maximum cuts through", () => {
    expect(nearest(1040, 1050)).toMatchObject({ start: 1000, end: 1500 });
    expect(nearest(20, 100)).toMatchObject({ start: 0, end: 500 });
  });

  it("has no rates past the calculated range", () => {
    expect(nearest(1499, 5000).baseline).toBe(0.5);
    expect(nearest(1501, 5000).baseline).toBeNull();
    expect(nearest(4000, 5000).reform).toBeNull();
  });

  it("gives neighboring steps the same shared end", () => {
    const uneven = { ...data, income_range: [0, 500.005, 1000.01, 1500.015] };
    const steps = rateSteps(uneven, 1500.015);
    expect(steps[1].end).toBe(steps[2].start);
    expect(steps[2].end).toBe(steps[3].start);
  });
});
