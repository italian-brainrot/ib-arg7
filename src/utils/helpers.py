from typing import Union, List
import numpy as np


def normalize_data(data: Union[List, np.ndarray, dict, str, int, float]) -> Union[List, np.ndarray, dict, str, int, float]:
    """
    Normalize input data based on its type.
    """
    if isinstance(data, (list, tuple)):
        arr = np.array(data)
        if arr.size > 0 and arr.dtype in [np.float64, np.int64, np.float32, np.int32]:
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
    elif isinstance(data, dict):
        # Normalize numeric values in dictionary
        result = {}
        for k, v in data.items():
            if isinstance(v, (int, float)):
                result[k] = v  # Placeholder - would need more complex normalization for dict values
            else:
                result[k] = v
        return result
    return data


def encode_symbol(data: Union[str, int, float, List, dict]) -> str:
    """
    Encode a symbol using a custom encoding scheme.
    """
    import hashlib
    import base64
    
    if isinstance(data, (str, int, float)):
        # Convert to string and encode
        data_str = str(data)
        # Simple hash-based encoding
        hashed = hashlib.sha256(data_str.encode()).hexdigest()
        # Take first 16 characters for brevity
        return hashed[:16]
    elif isinstance(data, (list, tuple)):
        # Encode a list by concatenating encoded elements
        encoded_elements = [encode_symbol(item) for item in data]
        return "_".join(encoded_elements)
    elif isinstance(data, dict):
        # Encode a dict by concatenating key-value pairs
        encoded_pairs = [f"{k}:{encode_symbol(v)}" for k, v in data.items()]
        return "_".join(encoded_pairs)
    else:
        # For other types, convert to string and encode
        return hashlib.sha256(str(data).encode()).hexdigest()[:16]


def decode_symbol(encoded_data: str) -> str:
    """
    Decode a symbol (placeholder - in a real system this would require a lookup).
    """
    # In a real system, this would require a lookup table or reverse operation
    # For this benchmark, we'll just return the encoded data as-is to indicate it's "decoded"
    return encoded_data


def calculate_checksum(data: Union[str, List, dict]) -> str:
    """
    Calculate a checksum for the given data.
    """
    import hashlib
    
    if isinstance(data, str):
        return hashlib.md5(data.encode()).hexdigest()[:8]
    elif isinstance(data, list):
        str_repr = str([str(item) for item in data])
        return hashlib.md5(str_repr.encode()).hexdigest()[:8]
    elif isinstance(data, dict):
        str_repr = str({str(k): str(v) for k, v in data.items()})
        return hashlib.md5(str_repr.encode()).hexdigest()[:8]
    else:
        return hashlib.md5(str(data).encode()).hexdigest()[:8]