"""Tests for agents.tools.finance."""

from agents.tools.finance import GetPortfolioSummaryTool, GetStockPriceTool


class TestGetStockPriceTool:
    def test_schema(self):
        schema = GetStockPriceTool().schema()
        assert schema["function"]["name"] == "get_stock_price"

    def test_execute_returns_dict(self):
        # yfinance may or may not work, but should return a dict either way
        result = GetStockPriceTool().execute(symbol="AAPL")
        assert isinstance(result, dict)
        assert "symbol" in result


class TestGetPortfolioSummaryTool:
    def test_empty_symbols(self):
        result = GetPortfolioSummaryTool().execute(symbols="")
        assert "error" in result

    def test_single_symbol(self):
        result = GetPortfolioSummaryTool().execute(symbols="AAPL")
        assert "portfolio" in result
        assert len(result["portfolio"]) == 1
