export function findCliffs(
  incomes: number[],
  mtr: number[],
  netIncome: number[],
  xMax: number,
) {
  const cliffs: { start: number; end: number; peakMTR: number; netLoss: number }[] = [];
  let start: number | undefined;
  let peakMTR = 0;

  for (let i = 0; i < incomes.length && incomes[i] <= xMax; i++) {
    const hasVisibleStep = i + 1 < incomes.length && incomes[i + 1] <= xMax;
    if (hasVisibleStep && mtr[i] > 1) {
      start ??= i;
      peakMTR = Math.max(peakMTR, mtr[i]);
    } else if (start !== undefined) {
      cliffs.push({
        start: incomes[start],
        end: incomes[i],
        peakMTR,
        netLoss: netIncome[start] - netIncome[i],
      });
      start = undefined;
      peakMTR = 0;
    }
  }
  return cliffs;
}
