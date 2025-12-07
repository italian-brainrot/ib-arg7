"""
Command line interface for the Complex Data Processing Framework.
"""

import argparse
import json
from src import create_engine


def main():
    parser = argparse.ArgumentParser(description="Complex Data Processing Framework CLI")
    parser.add_argument("--config", type=str, required=True, 
                        help="Path to configuration file")
    parser.add_argument("--input", type=str, required=True,
                        help="Input data file path")
    parser.add_argument("--output", type=str, required=True,
                        help="Output file path")
    
    args = parser.parse_args()
    
    # Load configuration
    with open(args.config, 'r') as f:
        config = json.load(f)
    
    # Load input data
    with open(args.input, 'r') as f:
        input_data = json.load(f)
    
    # Create and run engine
    engine = create_engine(config)
    
    results = []
    for item in input_data:
        result = engine.process_item(item)
        if result:
            results.append(result.data)
    
    # Save results
    with open(args.output, 'w') as f:
        json.dump(results, f)
    
    print(f"Processed {len(input_data)} items, results saved to {args.output}")


if __name__ == "__main__":
    main()