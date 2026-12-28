import { describe, expect, it } from "vitest";
import { rateSteps } from "./rateSteps";

const data = {
  income_range: [0, 500, 1000, 1500],
  baseline_mtr: [0.1, 1.2, 0.5, 0.5],
  reform_mtr: [-3, 0.2, 0.3, 0.3],
};

describe("rateSteps", () => {
  it("puts each rate in the middle of the step it is for", () => {
    expect(rateSteps(data, 1500)).toEqual([
      { income: 250, baseline: 0.1, reform: -2 },
      { income: 750, baseline: 1.2, reform: 0.2 },
      { income: 1250, baseline: 0.5, reform: 0.3 },
    ]);
  });

  it("keeps only the steps that end within the chart", () => {
    expect(rateSteps(data, 1000).map(({ income }) => income)).toEqual([250, 750]);
  });
});
