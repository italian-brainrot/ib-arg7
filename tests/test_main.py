import unittest
from src.core.engine import Engine, ProcessingResult
from src.core.state import StateManager
from src.processors.transformer import DataTransformer
from src.utils.helpers import normalize_data, encode_symbol, calculate_checksum


class TestEngine(unittest.TestCase):
    
    def test_engine_creation(self):
        config = {"mode": "batch"}
        engine = Engine(config)
        self.assertIsNotNone(engine)
        self.assertEqual(engine.mode.value, "batch")
        
    def test_process_item(self):
        config = {"mode": "batch", "transforms": ["normalize"]}
        engine = Engine(config)
        result = engine.process_item([1, 2, 3, 4, 5])
        self.assertIsInstance(result, ProcessingResult)
        self.assertIsNotNone(result.data)
        
    def test_submit_and_get_state(self):
        config = {"mode": "stream"}
        engine = Engine(config)
        engine.submit([1, 2, 3])
        state = engine.get_state()
        self.assertIn("buffer_size", state)
        self.assertEqual(state["buffer_size"], 1)


class TestStateManager(unittest.TestCase):
    
    def test_state_update(self):
        sm = StateManager()
        sm.update({"test": "data"})
        state = sm.get_state()
        self.assertIn("current_data", state)
        
    def test_history_tracking(self):
        sm = StateManager()
        sm.update({"test": "data1"})
        sm.update({"test": "data2"})
        history = sm.get_history(limit=2)
        self.assertEqual(len(history), 2)


class TestDataTransformer(unittest.TestCase):
    
    def test_normalize_transform(self):
        transformer = DataTransformer()
        result = transformer._normalize([0, 5, 10])
        expected = [0.0, 0.5, 1.0]
        self.assertEqual(result, expected)
        
    def test_scale_transform(self):
        transformer = DataTransformer()
        result = transformer._scale([1, 2, 3], factor=2.0)
        expected = [2.0, 4.0, 6.0]
        self.assertEqual(result, expected)
        
    def test_encode_transform(self):
        transformer = DataTransformer()
        result = transformer._encode("test", encoding_type="base64")
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)


class TestHelpers(unittest.TestCase):
    
    def test_normalize_data(self):
        result = normalize_data([0, 5, 10])
        self.assertEqual(result, [0.0, 0.5, 1.0])
        
    def test_encode_symbol(self):
        result = encode_symbol("test")
        self.assertIsInstance(result, str)
        self.assertEqual(len(result), 16)
        
    def test_calculate_checksum(self):
        result = calculate_checksum("test")
        self.assertIsInstance(result, str)
        self.assertEqual(len(result), 8)


if __name__ == "__main__":
    unittest.main()