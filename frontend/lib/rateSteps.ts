import type { HouseholdImpactResponse } from './types';

const clamp = (rate: number) => Math.max(-2, Math.min(2, rate));

/**
 * One point per step in earnings, in the middle of the step its rates are
 * for. A step line then changes at the steps' ends, and the point nearest
 * the pointer is the step the pointer is in. The last rate of the response
 * repeats the one before it, so it has no step.
 */
export function rateSteps(
  { income_range, baseline_mtr, reform_mtr }: Pick<
    HouseholdImpactResponse,
    'income_range' | 'baseline_mtr' | 'reform_mtr'
  >,
  xMax: number,
) {
  return income_range
    .slice(0, -1)
    .map((start, i) => ({
      income: (start + income_range[i + 1]) / 2,
      end: income_range[i + 1],
      baseline: clamp(baseline_mtr[i]),
      reform: clamp(reform_mtr[i]),
    }))
    .filter(({ end }) => end <= xMax)
    .map(({ income, baseline, reform }) => ({ income, baseline, reform }));
}
