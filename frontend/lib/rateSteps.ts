import type { HouseholdImpactResponse } from './types';

interface RatePoint {
  income: number;
  /** The earnings step the rates are for, both ends as calculated. */
  start?: number;
  end?: number;
  baseline: number | null;
  reform: number | null;
}

const clamp = (rate: number) => Math.max(-2, Math.min(2, rate));

/**
 * The points of the rate chart, for a line of type "step". Each earnings step
 * has a point in its middle, so the line changes where one step ends and the
 * next begins, and the point nearest the pointer belongs to the step the
 * pointer is in. The first and last steps also have a point at their outer
 * end. A step that reaches past xMax is kept whole: the chart clips it. Past
 * the last calculated earnings there are no rates. (The response's last rate
 * repeats the one before it and has no step.)
 */
export function rateSteps(
  { income_range, baseline_mtr, reform_mtr }: Pick<
    HouseholdImpactResponse,
    'income_range' | 'baseline_mtr' | 'reform_mtr'
  >,
  xMax: number,
): RatePoint[] {
  const steps = income_range
    .slice(0, -1)
    .map((start, i) => ({
      income: (start + income_range[i + 1]) / 2,
      start,
      end: income_range[i + 1],
      baseline: clamp(baseline_mtr[i]),
      reform: clamp(reform_mtr[i]),
    }))
    .filter(({ start }) => start < xMax);
  if (steps.length === 0) return [];

  const first = steps[0];
  const last = steps[steps.length - 1];
  const points: RatePoint[] = [
    { ...first, income: first.start },
    ...steps,
    { ...last, income: last.end },
  ];
  if (last.end < xMax) {
    const justPast = last.end + (last.end - last.start) / 1000;
    points.push(
      { income: justPast, baseline: null, reform: null },
      { income: xMax, baseline: null, reform: null },
    );
  }
  return points;
}
