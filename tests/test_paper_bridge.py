import unittest

from office.paper_bridge import portfolio_decision_from_agents


class PaperBridgeDecisionTests(unittest.TestCase):
    def test_reads_current_nested_unified_decision(self):
        agents = {"unified_decision": {"portfolio_decision": "HOLD"}}
        self.assertEqual(portfolio_decision_from_agents(agents), "HOLD")

    def test_nested_decision_takes_precedence_over_legacy_field(self):
        agents = {
            "portfolio_decision": "UNKNOWN",
            "unified_decision": {"portfolio_decision": "HOLD"},
        }
        self.assertEqual(portfolio_decision_from_agents(agents), "HOLD")

    def test_supports_legacy_top_level_schema(self):
        self.assertEqual(
            portfolio_decision_from_agents({"portfolio_decision": "APPROVE"}),
            "APPROVE",
        )

    def test_missing_or_malformed_decision_fails_closed(self):
        self.assertEqual(portfolio_decision_from_agents({}), "UNKNOWN")
        self.assertEqual(
            portfolio_decision_from_agents({"unified_decision": {"portfolio_decision": None}}),
            "UNKNOWN",
        )
        self.assertEqual(portfolio_decision_from_agents(None), "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
