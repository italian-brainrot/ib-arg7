import json
import pickle
from typing import Dict, Any, List
from enum import Enum


class StatePersistence(Enum):
    MEMORY = "memory"
    FILE = "file"
    DATABASE = "database"


class StateManager:
    """
    Manages the state of the processing system.
    """
    
    def __init__(self, persistence: StatePersistence = StatePersistence.MEMORY):
        self.persistence = persistence
        self._state: Dict[str, Any] = {}
        self._history: List[Dict[str, Any]] = []
        self._max_history = 1000
        
    def update(self, data: Any):
        """Update the state with new data."""
        # Process the data based on its type
        if hasattr(data, 'data') and hasattr(data, 'timestamp') and hasattr(data, 'metrics'):
            # It's a ProcessingResult object
            self._state['last_result'] = {
                'data': data.data,
                'timestamp': data.timestamp,
                'metrics': data.metrics
            }
        else:
            self._state['current_data'] = data
            
        # Add to history
        self._history.append({
            'data': data,
            'timestamp': getattr(data, 'timestamp', None)
        })
        
        # Keep history size manageable
        if len(self._history) > self._max_history:
            self._history = self._history[-self._max_history:]
            
    def get_state(self) -> Dict[str, Any]:
        """Get the current state."""
        return self._state.copy()
        
    def get_history(self, limit: int = None) -> List[Dict[str, Any]]:
        """Get historical state data."""
        if limit is None:
            return self._history.copy()
        return self._history[-limit:].copy()
        
    def save(self, path: str):
        """Save the current state to a file."""
        state_data = {
            'state': self._state,
            'history': self._history
        }
        
        if self.persistence == StatePersistence.FILE:
            with open(path, 'w') as f:
                json.dump(state_data, f)
                
    def restore(self, path: str):
        """Restore the state from a file."""
        if self.persistence == StatePersistence.FILE:
            with open(path, 'r') as f:
                state_data = json.load(f)
                self._state = state_data.get('state', {})
                self._history = state_data.get('history', [])