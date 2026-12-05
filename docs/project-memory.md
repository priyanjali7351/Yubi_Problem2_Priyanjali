# Project memory

Updated 2026-12-05 (Asia/Calcutta). This is project-local persistent memory.

## User preferences and authorization

- Yubi Problem 2: Illiquid Asset Valuation & Uncertainty Calibration.
- MVP proving theoretical/functional correctness, not a production platform.
- Use structured, manageable explanations suitable for an ADHD reader.
- Challenge impractical suggestions. Favor evidence, implementability and explainability.
- Module sequence: identify reference data; predefine tests; implement; validate and
  resolve discrepancies; record correctness before moving on.
- Temporary tests/scripts/debugging can remain local; keep minimal durable validation
  needed to reproduce final correctness claims.
- User authorized implementing and validating Phase 1 and requested a parallel
  agent to track decisions and setbacks for later explanation.
- Commit at each meaningful stage locally with the user's Git identity and no
  AI co-author attribution. Do not push.

## Current direction

Question: can previously available peer/market information improve stale daily
corporate-bond prices, and how does prediction reliability change with sparse evidence?

Initial empirical scope: previously observed bonds with stale own-price information.
No promise for never-observed bonds. Evaluate against retained daily transaction-derived
clean prices, not unique true fair value, executable quotes, or intraday fills.

Baseline: carry forward last retained clean price. Proposed first learned estimator:
regularized linear (ridge) correction using lagged own-history and market inputs.
Numerical peer inputs enter through ablation; neither ridge nor peers are proven winners.
Do not average raw peer prices across different coupon structures as a pricing model.

Keep evidence reporting separate from prediction intervals. A data-quality score is not
pricing-accuracy probability. Split conformal gives marginal coverage under exchangeability;
financial time dependence/drift require empirical evaluation, not unconditional guarantees.

Cash-flow pricing/Z-spread inference is conditional on verified contractual metadata.
Do not force it onto a panel lacking required terms or call a YTM spread a Z-spread.
No demonstrated new algorithm; engineering contribution must be supported by ablations.

## Research findings and scope decisions

| Source | Lesson | Decision |
| --- | --- | --- |
| Bloomberg BVAL | Show direct/comparable evidence, freshness, consistency | Keep raw provenance/evidence diagnostics; no invented confidence percentage |
| JPMorgan proxy retrieval | Industry and issuer descriptions aid proxy selection | Numerical peers first; semantic retrieval deferred pending historical joins and labels; paper does not establish final pricing improvement |
| MarketAxess CP+ | Nonexecuted enquiries/quotes may add evidence | Preserve types if supplied; no appropriate public RFQ corpus verified; defer modeling |
| BondDroid | Reprice as information changes | Daily offline replay; no streaming stack |
| Overbond | Execution depends on size/side | Defer: daily aggregates cannot identify individual execution impact |
| ICE | Capacity, impact, liquidation time related | Defer: scenarios without execution evidence are not validated forecasts |

## Dataset evidence already obtained

Strongest candidate: Open Source Bond Asset Pricing (OSBAP), public daily panel.
Publisher: https://openbondassetpricing.com/data/
Host: https://huggingface.co/datasets/OpenBondAssetPricing/CorporateBonds

- Public requests in this chat returned file lists, dataset card, and live row preview
  for configuration `daily_panel`. Full panel NOT downloaded/profiled/validated.
- Dataset card declares CC BY 4.0 and requests research citation. Inspect pinned
  release provenance/terms before redistribution.
- Observed host path: `daily/daily_panel/stage1_daily_panel_2026.parquet`;
  listed size 1,889,077,120 bytes (specific release, not a universal expected size).
- Preview: 32 fields including ID/date, clean/dirty price/accrual, YTM/spread/duration,
  maturity, daily prices/counts/volumes, dealer-side aggregates, industry, age, amount.
- Coupon, principal amount and callability are not in daily output. Detailed ratings
  and some timing/count fields are removed. Eligibility cannot silently be assumed.
- `credit_spread` = YTM minus maturity-matched Treasury yield, NOT Z-spread.
- `prc_bid`/`prc_ask` are dealer-side transaction aggregates, not verified live quotes
  or unexecuted RFQs. Do not mislabel them.
- Cleaned retrospective release includes filters/winsorization. Chronological joins
  do not undo source-level retrospective corrections.
- Missing row does not necessarily mean no trading. Say 'gap between retained
  observations' until source selection is understood.
- Same-day YTM/spread/duration and daily trade summaries can leak same-day target
  price. They are forbidden as beginning-of-day predictive features.

Alternatives: official NSE masters/trade archives exist, but a joined historical sample
was not verified; raw FINRA Enhanced TRACE requires agreements/fees; Federal Reserve
curves exist but have revision/publication-delay caveats.

## Repository and work status

Phase 1 implementation and repeat run are complete. The Python 3.13.5 environment
uses PyArrow 26.0.1, recorded in `requirements-phase1.lock`. On the pinned OSBAP
release the baseline supported 160,511 of 160,701 development labels. MAE 0.5985
overall, rising from 0.4740 for a one-day retained gap to 4.0483 at 91+ days.
No final-test scores were generated. The dirty-price reconciliation flags do not
invalidate the observed clean-price experiment and remain a constraint for
cash-flow work. No learned model or calibrated interval has been evaluated.

Read [Phase 1 results](phase-1-results.md) and the parallel agent's
[engineering log](phase-1-engineering-log.md) before Phase 2.

Read `implementation-roadmap.md` and `phases/01-data-audit-and-baseline.md` next.

## References

- Daily dictionary: https://github.com/Alexander-M-Dickerson/trace-data-pipeline/blob/main/stage1/DATA_DICTIONARY.md
- Monthly dictionary: https://github.com/Alexander-M-Dickerson/trace-data-pipeline/blob/main/stage2/DATA_DICTIONARY.md
- Dataset card: https://huggingface.co/datasets/OpenBondAssetPricing/CorporateBonds/blob/main/README.md
- JPMorgan: https://aclanthology.org/2026.emnlp-industry.23.pdf
- Bloomberg: https://professional.bloomberg.com/products/data/enterprise-catalog/pricing/evaluated-pricing/
- MarketAxess: https://www.marketaxess.com/price/cp-plus
- Overbond: https://overbond.com/platform/bps/investor/liquidity-score
- ICE: https://www.ice.com/fixed-income-data-services/data-and-analytics/pricing-and-analytics/analytics/liquidity
- BondDroid: https://www.broadridge-ir.com/news/news-details/2020/Broadridges-AI-driven-Corporate-Bond-Trading-Platform-LTX-Selects-7-Chord-as-Third-Party-Pricing-Provider/default.aspx
- Conformal: https://arxiv.org/html/2107.07511v6
- Ridge: https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html
- Fed: https://www.federalreserve.gov/data/nominal-yield-curve.htm
- FINRA: https://www.finra.org/sites/default/files/TRACE_Enhanced_Historical_Data.pdf
- NSE: https://www.nseindia.in/all-reports-debt
