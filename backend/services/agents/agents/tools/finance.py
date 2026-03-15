"""Finance tools — yfinance."""

from agents.base import Tool


class GetStockPriceTool(Tool):
    name = "get_stock_price"
    description = "Get current stock price and change"
    parameters = {
        "type": "object",
        "properties": {"symbol": {"type": "string", "description": "Stock ticker symbol"}},
        "required": ["symbol"],
    }

    def execute(self, symbol: str, **kwargs) -> dict:
        try:
            import yfinance as yf

            ticker = yf.Ticker(symbol)
            info = ticker.info
            return {
                "symbol": symbol.upper(),
                "price": info.get("currentPrice") or info.get("regularMarketPrice"),
                "change": info.get("regularMarketChange"),
                "change_percent": info.get("regularMarketChangePercent"),
                "currency": info.get("currency", "USD"),
                "name": info.get("shortName", symbol),
            }
        except Exception as e:
            return {"symbol": symbol, "error": str(e)}


class GetPortfolioSummaryTool(Tool):
    name = "get_portfolio_summary"
    description = "Get summary for multiple stocks"
    parameters = {
        "type": "object",
        "properties": {"symbols": {"type": "string", "description": "Comma-separated stock symbols"}},
        "required": ["symbols"],
    }

    def execute(self, symbols: str = "", **kwargs) -> dict:
        symbol_list = [s.strip() for s in symbols.split(",") if s.strip()]
        if not symbol_list:
            return {"error": "No symbols provided"}
        stock_tool = GetStockPriceTool()
        results = []
        for sym in symbol_list[:10]:
            results.append(stock_tool.execute(symbol=sym))
        return {"portfolio": results}


TOOLS = [GetStockPriceTool(), GetPortfolioSummaryTool()]


if __name__ == "__main__":
    print("=== Stock Price (AAPL) ===")
    print(GetStockPriceTool().execute(symbol="AAPL"))
    print("\n=== Portfolio (AAPL, MSFT) ===")
    print(GetPortfolioSummaryTool().execute(symbols="AAPL,MSFT"))
