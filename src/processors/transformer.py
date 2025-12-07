from typing import List, Dict, Any, Union
import numpy as np
import hashlib
import base64
from ..utils.helpers import encode_symbol


class DataTransformer:
    """
    Applies transformations to data based on configuration.
    """
    
    def __init__(self):
        self.transformations = {
            'normalize': self._normalize,
            'scale': self._scale,
            'filter': self._filter,
            'aggregate': self._aggregate,
            'encode': self._encode,
            'window': self._window,
            'fft': self._fft,
            'diff': self._difference
        }
        
    def transform(self, data: Any, config: Dict[str, Any]) -> Any:
        """Apply transformations based on config."""
        result = data
        
        # Apply transformations in sequence
        for transform_name in config.get('transforms', []):
            if transform_name in self.transformations:
                transform_func = self.transformations[transform_name]
                params = config.get(f"{transform_name}_params", {})
                result = transform_func(result, **params)
                
        return result
        
    def _normalize(self, data: Any, **kwargs) -> Any:
        """Normalize numerical data."""
        if isinstance(data, (list, tuple)):
            arr = np.array(data)
            if arr.size > 0:
                min_val = np.min(arr)
                max_val = np.max(arr)
                if max_val != min_val:
                    normalized = (arr - min_val) / (max_val - min_val)
                    return normalized.tolist() if isinstance(data, list) else tuple(normalized.tolist())
        elif isinstance(data, np.ndarray):
            if data.size > 0:
                min_val = np.min(data)
                max_val = np.max(data)
                if max_val != min_val:
                    return (data - min_val) / (max_val - min_val)
        return data
        
    def _scale(self, data: Any, factor: float = 1.0, **kwargs) -> Any:
        """Scale numerical data by a factor."""
        if isinstance(data, (list, tuple)):
            scaled = [x * factor for x in data]
            return scaled if isinstance(data, list) else tuple(scaled)
        elif isinstance(data, np.ndarray):
            return data * factor
        elif isinstance(data, (int, float)):
            return data * factor
        return data
        
    def _filter(self, data: Any, threshold: float = 0.5, **kwargs) -> Any:
        """Filter values based on threshold."""
        if isinstance(data, (list, tuple)):
            filtered = [x for x in data if abs(x) > threshold if isinstance(x, (int, float))]
            return filtered if isinstance(data, list) else tuple(filtered)
        elif isinstance(data, dict):
            return {k: v for k, v in data.items() if abs(v) > threshold if isinstance(v, (int, float))}
        elif isinstance(data, (int, float)):
            return data if abs(data) > threshold else 0
        return data
        
    def _aggregate(self, data: Any, method: str = 'sum', **kwargs) -> Any:
        """Aggregate data using specified method."""
        if isinstance(data, (list, tuple)) and data:
            if method == 'sum':
                return sum(x for x in data if isinstance(x, (int, float)))
            elif method == 'mean':
                return sum(x for x in data if isinstance(x, (int, float))) / len(data)
            elif method == 'max':
                return max(x for x in data if isinstance(x, (int, float)))
            elif method == 'min':
                return min(x for x in data if isinstance(x, (int, float)))
        return data
        
    def _encode(self, data: Any, encoding_type: str = 'base64', **kwargs) -> Any:
        """Encode data using specified encoding."""
        if encoding_type == 'base64':
            if isinstance(data, str):
                return base64.b64encode(data.encode()).decode()
            elif isinstance(data, bytes):
                return base64.b64encode(data).decode()
            else:
                return base64.b64encode(str(data).encode()).decode()
        elif encoding_type == 'hash':
            return hashlib.md5(str(data).encode()).hexdigest()
        return data
        
    def _window(self, data: Any, size: int = 10, **kwargs) -> Any:
        """Apply a sliding window to the data."""
        if isinstance(data, (list, tuple)) and len(data) > size:
            start_idx = max(0, len(data) - size)
            return data[start_idx:]
        return data
        
    def _fft(self, data: Any, **kwargs) -> Any:
        """Apply Fast Fourier Transform to numerical data."""
        if isinstance(data, (list, tuple)):
            arr = np.array(data)
            if arr.size > 0:
                fft_result = np.fft.fft(arr)
                return np.abs(fft_result).tolist()
        elif isinstance(data, np.ndarray) and data.size > 0:
            fft_result = np.fft.fft(data)
            return np.abs(fft_result)
        return data
        
    def _difference(self, data: Any, **kwargs) -> Any:
        """Calculate differences between consecutive elements."""
        if isinstance(data, (list, tuple)) and len(data) > 1:
            if all(isinstance(x, (int, float)) for x in data):
                diff = [data[i+1] - data[i] for i in range(len(data)-1)]
                return diff if isinstance(data, list) else tuple(diff)
        return data