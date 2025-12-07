import numpy as np
from typing import List, Dict, Tuple, Optional, Any
from enum import Enum
import time
import threading
import queue
import logging
from dataclasses import dataclass
from .state import StateManager
from ..utils.helpers import normalize_data, encode_symbol, decode_symbol
from ..processors.transformer import DataTransformer


class ProcessingMode(Enum):
    STREAM = "stream"
    BATCH = "batch"
    REAL_TIME = "real_time"


@dataclass
class ProcessingResult:
    data: Any
    timestamp: float
    metrics: Dict[str, float]


class Engine:
    """
    Core processing engine that handles data transformation and state management.
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.state_manager = StateManager()
        self.transformer = DataTransformer()
        self.mode = ProcessingMode(config.get("mode", "stream"))
        self.buffer = queue.Queue()
        self._running = False
        self._thread = None
        
        # Initialize processing parameters
        self.symbols = config.get("symbols", [])
        self.window_size = config.get("window_size", 100)
        self.threshold = config.get("threshold", 0.5)
        
        # Metrics tracking
        self.metrics = {
            "processed_items": 0,
            "errors": 0,
            "throughput": 0.0
        }
        
    def start(self):
        """Start the processing engine."""
        self._running = True
        self._thread = threading.Thread(target=self._run)
        self._thread.start()
        
    def stop(self):
        """Stop the processing engine."""
        self._running = False
        if self._thread:
            self._thread.join()
            
    def _run(self):
        """Main processing loop."""
        while self._running:
            try:
                if not self.buffer.empty():
                    item = self.buffer.get(timeout=0.1)
                    result = self.process_item(item)
                    if result:
                        self.state_manager.update(result)
                        self.metrics["processed_items"] += 1
                else:
                    time.sleep(0.01)  # Small delay to prevent busy waiting
            except queue.Empty:
                continue
            except Exception as e:
                logging.error(f"Error in processing loop: {e}")
                self.metrics["errors"] += 1
                
    def process_item(self, item: Any) -> Optional[ProcessingResult]:
        """Process a single item through the pipeline."""
        start_time = time.time()
        
        # Normalize the incoming data
        normalized = normalize_data(item)
        
        # Apply transformations
        transformed = self.transformer.transform(normalized, self.config)
        
        # Apply windowing if needed
        if self.mode == ProcessingMode.BATCH:
            windowed = self._apply_window(transformed)
        else:
            windowed = transformed
            
        # Apply thresholding
        processed = self._apply_threshold(windowed)
        
        # Encode the result
        encoded_result = encode_symbol(processed)
        
        end_time = time.time()
        
        # Calculate throughput
        duration = end_time - start_time
        if duration > 0:
            self.metrics["throughput"] = 1.0 / duration
            
        return ProcessingResult(
            data=encoded_result,
            timestamp=end_time,
            metrics={
                "processing_time": duration,
                "input_size": len(str(item)) if hasattr(item, '__len__') else len(str(item)),
                "output_size": len(str(encoded_result))
            }
        )
    
    def _apply_window(self, data: Any) -> Any:
        """Apply windowing function to data."""
        if isinstance(data, (list, np.ndarray)):
            if len(data) > self.window_size:
                return data[-self.window_size:]
        return data
        
    def _apply_threshold(self, data: Any) -> Any:
        """Apply thresholding function to data."""
        if isinstance(data, (list, np.ndarray)):
            thresholded = [x if abs(x) > self.threshold else 0 for x in data]
            return type(data)(thresholded)
        elif isinstance(data, dict):
            return {k: v if abs(v) > self.threshold else 0 for k, v in data.items() if isinstance(v, (int, float))}
        return data if abs(data) > self.threshold else 0 if isinstance(data, (int, float)) else data
        
    def submit(self, item: Any):
        """Submit an item for processing."""
        self.buffer.put(item)
        
    def get_state(self) -> Dict[str, Any]:
        """Get current engine state."""
        return {
            "metrics": self.metrics,
            "config": self.config,
            "buffer_size": self.buffer.qsize(),
            "symbols": self.symbols,
            "running": self._running
        }