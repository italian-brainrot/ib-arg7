"""
Main module for the benchmark repository.
This serves as the entry point for the application.
"""

from .core.engine import Engine
from .core.state import StateManager
from .processors.transformer import DataTransformer
from .utils.helpers import normalize_data, encode_symbol, calculate_checksum
from .utils.symbols import SymbolManager, SymbolData


def create_engine(config):
    """
    Factory function to create an engine with the given configuration.
    """
    return Engine(config)


def process_batch(data_list, config):
    """
    Process a batch of data items.
    """
    engine = Engine(config)
    results = []
    
    for item in data_list:
        result = engine.process_item(item)
        if result:
            results.append(result)
    
    return results


# Example usage patterns
if __name__ == "__main__":
    # Sample configuration
    sample_config = {
        "mode": "batch",
        "symbols": ["AAPL", "GOOGL", "MSFT"],
        "window_size": 50,
        "threshold": 0.1,
        "transforms": ["normalize", "scale", "encode"],
        "scale_params": {"factor": 2.0}
    }
    
    # Create and start engine
    engine = Engine(sample_config)
    
    # Sample data
    sample_data = [
        [1, 2, 3, 4, 5],
        [10, 20, 30, 40, 50],
        [1.5, 2.5, 3.5, 4.5, 5.5]
    ]
    
    # Process data
    for item in sample_data:
        engine.submit(item)
    
    # Wait briefly for processing
    import time
    time.sleep(0.5)
    
    # Get results
    print("Engine State:", engine.get_state())