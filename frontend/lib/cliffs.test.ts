import { expect, test } from "vitest";

import { findCliffs } from "./cliffs";

test("a cliff still open at the last earnings point closes there", () => {
  const cliffs = findCliffs(
    [0, 100, 200, 300],
    [0, 0.5, 1.2, 1.2],
    [50, 150, 200, 180],
    300,
  );

  expect(cliffs).toEqual([{ start: 200, end: 300, peakMTR: 1.2, netLoss: 20 }]);
});

test("only visible steps count toward a cliff's peak and loss", () => {
  const cliffs = findCliffs(
    [0, 100, 200, 300],
    [1.1, 1.2, 1.5, 1.5],
    [100, 90, 70, 20],
    250,
  );

  expect(cliffs).toEqual([{ start: 0, end: 200, peakMTR: 1.2, netLoss: 30 }]);
});
