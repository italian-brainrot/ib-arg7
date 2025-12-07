"""
Module for handling various types of symbol data.
Could represent financial symbols, game entities, protocol messages, etc.
"""

from typing import Dict, List, Any, Optional
import random
import string
from dataclasses import dataclass


@dataclass
class SymbolData:
    """Represents data associated with a symbol."""
    symbol: str
    value: float
    timestamp: float
    metadata: Dict[str, Any]


class SymbolManager:
    """Manages collections of symbols and their data."""
    
    def __init__(self):
        self.symbols: Dict[str, List[SymbolData]] = {}
        self._default_symbols = [
            "AAPL", "GOOGL", "MSFT", "TSLA", "AMZN",
            "EURUSD", "GBPUSD", "USDJPY", "AUDUSD",
            "XBTUSD", "ETHUSD", "ADAUSD",
            "SPX", "NDX", "VIX", "RTY",
            "CL", "GC", "SI", "HG"
        ]
        
    def register_symbol(self, symbol: str) -> None:
        """Register a new symbol."""
        if symbol not in self.symbols:
            self.symbols[symbol] = []
            
    def add_data_point(self, symbol: str, value: float, timestamp: float, 
                      metadata: Optional[Dict[str, Any]] = None) -> None:
        """Add a data point for a symbol."""
        if symbol not in self.symbols:
            self.register_symbol(symbol)
            
        data_point = SymbolData(
            symbol=symbol,
            value=value,
            timestamp=timestamp,
            metadata=metadata or {}
        )
        self.symbols[symbol].append(data_point)
        
    def get_latest(self, symbol: str) -> Optional[SymbolData]:
        """Get the latest data point for a symbol."""
        if symbol in self.symbols and self.symbols[symbol]:
            return self.symbols[symbol][-1]
        return None
        
    def get_symbol_history(self, symbol: str, limit: int = None) -> List[SymbolData]:
        """Get historical data for a symbol."""
        if symbol not in self.symbols:
            return []
        if limit is None:
            return self.symbols[symbol].copy()
        return self.symbols[symbol][-limit:].copy()
        
    def generate_mock_data(self, symbols: List[str], count: int = 100) -> List[Dict[str, Any]]:
        """Generate mock data for testing."""
        mock_data = []
        base_values = {sym: random.uniform(50, 200) for sym in symbols}
        
        for i in range(count):
            for symbol in symbols:
                # Simulate some fluctuation
                fluctuation = random.uniform(-2, 2)
                value = base_values[symbol] + fluctuation
                base_values[symbol] = value  # Update for next iteration
                
                mock_data.append({
                    "symbol": symbol,
                    "value": value,
                    "timestamp": 1609459200 + i,  # Start from Jan 1, 2021
                    "metadata": {
                        "volume": random.randint(1000, 10000),
                        "source": random.choice(["feed1", "feed2", "api"]),
                        "quality": random.uniform(0.8, 1.0)
                    }
                })
                
        return mock_data
        
    def get_symbols(self) -> List[str]:
        """Get list of all registered symbols."""
        return list(self.symbols.keys())