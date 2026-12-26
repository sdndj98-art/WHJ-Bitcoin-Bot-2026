import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from office import paper_bridge


class PaperBridgeDecisionTests(unittest.TestCase):
    def _run_bridge(self, agents):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            agents_path = root / "agents.json"
            snapshot_path = root / "snapshot.json"
            ledger_path = root / "ledger.json"
            report_path = root / "report.json"
            agents_path.write_text(json.dumps(agents), encoding="utf-8")
            snapshot_path.write_text(json.dumps({
                "multi_asset_paper": {
                    "live_orders_enabled": False,
                    "orders_submitted": False,
                    "markets_scanned": [],
                    "strategy_diagnostics": {},
                }
            }), encoding="utf-8")
            ledger_path.write_text(json.dumps({
                "mode": "PAPER_ONLY",
                "live_trading_enabled": False,
                "initial_cash_usd": 100.0,
                "cash_usd": 100.0,
                "positions": {},
                "closed_trades": [],
            }), encoding="utf-8")
            with (
                patch.object(paper_bridge, "AGENTS_PATH", agents_path),
                patch.object(paper_bridge, "SNAPSHOT_PATH", snapshot_path),
                patch.object(paper_bridge, "LEDGER_PATH", ledger_path),
                patch.object(paper_bridge, "REPORT_PATH", report_path),
                redirect_stdout(StringIO()),
            ):
                paper_bridge.main()
            return json.loads(report_path.read_text(encoding="utf-8"))

    def _agents(self, **extra):
        result = {
            "mode": "PAPER_ONLY",
            "live_trading_enabled": False,
            "portfolio_status": "PAPER_RUNNING",
            "agents": [{"name": name, "metrics": {}} for name in
                       ("SCANNER", "RUG CHECK", "SIZER", "EXECUTOR", "LOGGER", "EQUITY")],
        }
        result.update(extra)
        return result

    def test_reads_portfolio_decision_from_unified_decision(self):
        report = self._run_bridge(self._agents(
            unified_decision={"portfolio_decision": "HOLD"}
        ))
        self.assertEqual(report["six_agent_office"]["portfolio_decision"], "HOLD")
        self.assertFalse(report["live_trading_enabled"])
        self.assertFalse(report["orders_submitted"])

    def test_preserves_legacy_top_level_decision_fallback(self):
        report = self._run_bridge(self._agents(portfolio_decision="WATCH"))
        self.assertEqual(report["six_agent_office"]["portfolio_decision"], "WATCH")

    def test_unknown_when_no_decision_is_published(self):
        report = self._run_bridge(self._agents())
        self.assertEqual(report["six_agent_office"]["portfolio_decision"], "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
