#!/usr/bin/env python3
"""
Configuration Manager for Election Commission Scraping

This script helps manage filter combinations and provides utilities
for creating and editing scraping configurations.
"""

import json
import csv
import os
from datetime import datetime

def create_basic_combinations():
    """Create basic filter combinations for common scenarios."""
    return {
        "description": "Basic filter combinations for Election Commission scraping",
        "created_at": datetime.now().isoformat(),
        "combinations": [
            # Single constituency examples
            {
                "name": "Bihar AGIAON - Assembly General 2025",
                "filters": {
                    "election": "Assembly GEN-BYE-Election-OCT-NOV-2025",
                    "election_type": "AC - GENERAL",
                    "state": "Bihar",
                    "phase": "1",
                    "constituency": "AGIAON"
                },
                "enabled": True,
                "description": "Single constituency example"
            },
            {
                "name": "Bihar ALAMNAGAR - Assembly General 2025",
                "filters": {
                    "election": "Assembly GEN-BYE-Election-OCT-NOV-2025",
                    "election_type": "AC - GENERAL",
                    "state": "Bihar",
                    "phase": "1",
                    "constituency": "ALAMNAGAR"
                },
                "enabled": False,
                "description": "Another constituency example"
            },
            # Multiple election types
            {
                "name": "Bihar AGIAON - Assembly Bye-Election",
                "filters": {
                    "election": "Assembly BYE-Election-May-June-2025",
                    "election_type": "AC - BYE",
                    "state": "Bihar",
                    "phase": "1",
                    "constituency": "AGIAON"
                },
                "enabled": False,
                "description": "Bye-election example"
            }
        ],
        
        # Bulk processing configurations
        "bulk_configurations": [
            {
                "name": "All Bihar Constituencies - Phase 1",
                "description": "Process all constituencies in Bihar for Phase 1",
                "base_filters": {
                    "election": "Assembly GEN-BYE-Election-OCT-NOV-2025",
                    "election_type": "AC - GENERAL",
                    "state": "Bihar",
                    "phase": "1"
                },
                "variable_field": "constituency",
                "variable_values": [
                    "AGIAON", "ALAMNAGAR", "ALAULI", "ALINAGAR", "AMARPUR",
                    "ARARIA", "ARRAH", "ARWAL", "ATRI", "AURANGABAD"
                ],
                "enabled": False
            },
            {
                "name": "Multiple States - Same Election",
                "description": "Process same constituency name across multiple states",
                "base_filters": {
                    "election": "Assembly GEN-BYE-Election-OCT-NOV-2025",
                    "election_type": "AC - GENERAL",
                    "phase": "1",
                    "constituency": "AGIAON"
                },
                "variable_field": "state",
                "variable_values": ["Bihar", "Uttar Pradesh", "West Bengal"],
                "enabled": False
            }
        ]
    }

def load_scraped_options(json_file):
    """Load scraped dropdown options from JSON file."""
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        print(f"Scraped options file not found: {json_file}")
        return None

def generate_combinations_from_scraped_data(scraped_data):
    """Generate filter combinations using actual scraped dropdown options."""
    if not scraped_data:
        return create_basic_combinations()
    
    basic_dropdowns = scraped_data.get('basic_dropdowns', {}).get('dropdowns', {})
    
    combinations = {
        "description": "Auto-generated combinations from scraped data",
        "generated_at": datetime.now().isoformat(),
        "source_data": "scraped_dropdown_options.json",
        "combinations": []
    }
    
    # Get available options
    elections = [opt['text'] for opt in basic_dropdowns.get('Election', {}).get('options', [])]
    election_types = [opt['text'] for opt in basic_dropdowns.get('Election Type', {}).get('options', [])]
    states = [opt['text'] for opt in basic_dropdowns.get('State', {}).get('options', [])]
    phases = [opt['text'] for opt in basic_dropdowns.get('Phase', {}).get('options', [])]
    
    # Create sample combinations
    sample_states = states[:3] if states else ["Bihar"]  # First 3 states
    sample_elections = elections[:2] if elections else ["Assembly GEN-BYE-Election-OCT-NOV-2025"]
    
    for election in sample_elections:
        for state in sample_states:
            for election_type in election_types[:1]:  # Just first election type
                for phase in phases[:1]:  # Just first phase
                    combo = {
                        "name": f"{state} - {election_type} - Phase {phase}",
                        "filters": {
                            "election": election,
                            "election_type": election_type,
                            "state": state,
                            "phase": phase,
                            "constituency": "AGIAON"  # Default constituency
                        },
                        "enabled": False,  # Disabled by default
                        "description": f"Auto-generated for {state} in {election}"
                    }
                    combinations['combinations'].append(combo)
    
    return combinations

def create_csv_from_combinations(combinations, output_file):
    """Create a CSV file from combinations for easy editing."""
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        # Header
        writer.writerow([
            'Name', 'Enabled', 'Election', 'Election_Type', 'State', 
            'Phase', 'Constituency', 'Description'
        ])
        
        # Data rows
        for combo in combinations.get('combinations', []):
            filters = combo['filters']
            writer.writerow([
                combo['name'],
                combo.get('enabled', False),
                filters.get('election', ''),
                filters.get('election_type', ''),
                filters.get('state', ''),
                filters.get('phase', ''),
                filters.get('constituency', ''),
                combo.get('description', '')
            ])
    
    print(f"✓ CSV file created: {output_file}")

def load_csv_combinations(csv_file):
    """Load combinations from CSV file."""
    combinations = {
        "description": f"Loaded from CSV: {csv_file}",
        "loaded_at": datetime.now().isoformat(),
        "combinations": []
    }
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                combo = {
                    "name": row['Name'],
                    "enabled": row['Enabled'].lower() in ['true', '1', 'yes'],
                    "filters": {
                        "election": row['Election'],
                        "election_type": row['Election_Type'],
                        "state": row['State'],
                        "phase": row['Phase'],
                        "constituency": row['Constituency']
                    },
                    "description": row.get('Description', '')
                }
                combinations['combinations'].append(combo)
        
        print(f"✓ Loaded {len(combinations['combinations'])} combinations from CSV")
        return combinations
        
    except FileNotFoundError:
        print(f"CSV file not found: {csv_file}")
        return None

def main():
    """Main configuration management interface."""
    print("Election Commission Scraping - Configuration Manager")
    print("=" * 60)
    
    print("\nOptions:")
    print("1. Create basic filter combinations")
    print("2. Generate combinations from scraped data")
    print("3. Convert JSON to CSV for editing")
    print("4. Convert CSV back to JSON")
    print("5. Validate combinations file")
    
    choice = input("\nEnter your choice (1-5): ").strip()
    
    if choice == "1":
        # Create basic combinations
        combinations = create_basic_combinations()
        output_file = "filter_combinations_basic.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(combinations, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Basic combinations created: {output_file}")
        
        # Also create CSV version
        csv_file = "filter_combinations_basic.csv"
        create_csv_from_combinations(combinations, csv_file)
    
    elif choice == "2":
        # Generate from scraped data
        scraped_file = input("Enter scraped data JSON file path (or press Enter for default): ").strip()
        if not scraped_file:
            # Look for the most recent scraped data file
            data_dir = "scraped_data"
            if os.path.exists(data_dir):
                json_files = [f for f in os.listdir(data_dir) if f.startswith('dropdown_options_') and f.endswith('.json')]
                if json_files:
                    scraped_file = os.path.join(data_dir, sorted(json_files)[-1])
                    print(f"Using most recent scraped data: {scraped_file}")
        
        scraped_data = load_scraped_options(scraped_file) if scraped_file else None
        combinations = generate_combinations_from_scraped_data(scraped_data)
        
        output_file = "filter_combinations_from_scraped.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(combinations, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Combinations generated from scraped data: {output_file}")
    
    elif choice == "3":
        # JSON to CSV
        json_file = input("Enter JSON file path: ").strip()
        if os.path.exists(json_file):
            with open(json_file, 'r', encoding='utf-8') as f:
                combinations = json.load(f)
            
            csv_file = json_file.replace('.json', '.csv')
            create_csv_from_combinations(combinations, csv_file)
        else:
            print("File not found!")
    
    elif choice == "4":
        # CSV to JSON
        csv_file = input("Enter CSV file path: ").strip()
        combinations = load_csv_combinations(csv_file)
        
        if combinations:
            json_file = csv_file.replace('.csv', '_from_csv.json')
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(combinations, f, indent=2, ensure_ascii=False)
            print(f"✓ JSON file created: {json_file}")
    
    elif choice == "5":
        # Validate combinations
        json_file = input("Enter combinations JSON file path: ").strip()
        if os.path.exists(json_file):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                combinations = data.get('combinations', [])
                enabled_count = sum(1 for c in combinations if c.get('enabled', False))
                
                print(f"✓ Valid JSON file")
                print(f"  Total combinations: {len(combinations)}")
                print(f"  Enabled combinations: {enabled_count}")
                print(f"  Disabled combinations: {len(combinations) - enabled_count}")
                
                # Check for required fields
                for i, combo in enumerate(combinations):
                    required_fields = ['name', 'filters']
                    missing = [field for field in required_fields if field not in combo]
                    if missing:
                        print(f"  ⚠ Combination {i+1} missing fields: {missing}")
                
            except json.JSONDecodeError as e:
                print(f"✗ Invalid JSON: {e}")
        else:
            print("File not found!")
    
    else:
        print("Invalid choice!")

if __name__ == "__main__":
    main()
