"""Dependency-free terminal presentation; all displayed values come from the run."""

import json
import os


def demo_report(report: dict, *, color: bool = False) -> str:
    """Render an auditable, compact research terminal from a computed report."""
    def ink(text, code):
        return f"\x1b[{code}m{text}\x1b[0m" if color and "NO_COLOR" not in os.environ else text

    rule = ink("  " + "-" * 72, "38;5;67")
    lines = ["", ink("  Y U B I   /   Bond evidence lab", "1;38;5;117"),
             "  Illiquid asset valuation | synthetic walkthrough", rule,
             "  Read earlier evidence > estimate > calibrate > evaluate", "",
             ink("  A price with a paper trail", "1;38;5;117")]
    example = report.get("example")
    if example:
        lines += [f"  {example['cusip_id']}  |  as of {example['trd_exctn_dt']}",
                  f"  Last own observation    {example['previous_day']}  ({example['gap_days']} calendar days)",
                  f"  Latest peer evidence    {example['peer_latest_day'] or 'Unavailable'}",
                  f"  Peer contributions      {example['peer_contributions']} across {example['peer_covered_dates']} dates", ""]
        price = example["peer_ridge"]
        if price is not None:
            correction = example.get("peer_correction")
            lines += [f"  Prior clean price       {example['stale']:>10.5f}",
                      f"  Learned correction      {correction:>+10.5f}" if correction is not None
                      else f"  Serving rule            Stale fallback: {example['peer_fallback_reason']}",
                      ink(f"  Served estimate         {price:>10.5f}  points / 100 par", "1;38;5;158")]
            bounds = example["final_test"]["peer_ridge"]
            if bounds["lower"] is not None:
                lines += [f"  Nominal 90% interval    [{bounds['lower']:.5f}, {bounds['upper']:.5f}]"]
        else:
            lines += ["  Abstained: no earlier own observation; no interval issued."]
    overall = report["point"]["overall"]
    intervals = report["intervals"]["overall"]
    lines += ["", rule, ink("  Replay scorecard", "1;38;5;117"),
              "                         Carry forward       Peer + fallback",
              f"  MAE                    {overall['stale']['mae']:>13.5f}       {overall['peer_ridge']['mae']:>15.5f}",
              f"  RMSE                   {overall['stale']['rmse']:>13.5f}       {overall['peer_ridge']['rmse']:>15.5f}",
              f"  Interval coverage      {intervals['stale']['coverage']:>12.1%}       {intervals['peer_ridge']['coverage']:>14.1%}",
              f"  Supported              {overall['peer_ridge']['supported']} / {overall['peer_ridge']['labeled']} labeled cases",
              f"  Stale fallbacks        {intervals['peer_fallback_count']}", "",
              ink("  Synthetic fixture - demonstrates behavior, not market accuracy.", "38;5;221"),
              "  Coverage is measured on this tiny fixture; 90% is not guaranteed.",
              "  Market evidence and long-gap limitations: SUBMISSION.md", rule,
              "  Export complete evidence: --demo --json --output artifacts/demo", ""]
    return "\n".join(lines)


def render_report(report: dict, *, color: bool = False) -> str:
    if report.get("source") == "synthetic_demo":
        return demo_report(report, color=color)
    return json.dumps(report, indent=2, default=str)


def choose_action() -> str | None:
    """A bounded menu: no downloads or final-market replay are launched implicitly."""
    print("\n  Y U B I   /   Bond evidence lab\n")
    print("  [1] Walk through the offline synthetic demo")
    print("  [2] Check implementation status")
    print("  [3] Run the automated test suite")
    print("  [q] Exit\n")
    while True:
        try:
            choice = input("  Choose 1 / 2 / 3 / q: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return None
        if choice in {"1", "2", "3", "q"}:
            return {"1": "demo", "2": "status_only", "3": "tests", "q": None}[choice]
        print("  Enter 1, 2, 3, or q.")
