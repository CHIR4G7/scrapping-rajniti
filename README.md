# Election Commission Data Scraping System

This system provides a comprehensive solution for scraping candidate data from the Election Commission of India's affidavit website with flexible filter combinations.

## 📁 Files Overview

### Core Scripts
- **`pyy.py`** - Main scraping script (your existing script)
- **`dropdown_scraper.py`** - Scrapes all dropdown menu options
- **`filter_generator.py`** - Generates and processes filter combinations
- **`config_manager.py`** - Manages filter configurations

### Generated Files
- **`scraped_data/`** - Directory containing scraped dropdown options
- **`filter_combinations.json`** - Configuration file for filter combinations
- **`scraping_results_*/`** - Output directories for scraping results

## 🚀 Quick Start

### Step 1: Scrape Available Options
First, discover what options are available in each dropdown:

```bash
python3 dropdown_scraper.py
```

This will create:
- `scraped_data/dropdown_options_TIMESTAMP.json` - All available options
- `scraped_data/dropdown_options_TIMESTAMP.csv` - Options in CSV format
- `scraped_data/filter_combinations_template_TIMESTAMP.json` - Template for combinations

### Step 2: Create Filter Combinations

#### Option A: Use the Configuration Manager (Recommended)
```bash
python3 config_manager.py
```

Choose from the menu:
1. Create basic combinations
2. Generate from scraped data
3. Convert JSON to CSV for editing
4. Convert CSV back to JSON
5. Validate combinations

#### Option B: Manual Creation
Create a `filter_combinations.json` file:

```json
{
  "description": "My filter combinations",
  "combinations": [
    {
      "name": "Bihar AGIAON - General Election",
      "filters": {
        "election": "Assembly GEN-BYE-Election-OCT-NOV-2025",
        "election_type": "AC - GENERAL",
        "state": "Bihar",
        "phase": "1",
        "constituency": "AGIAON"
      },
      "enabled": true,
      "description": "Test combination"
    }
  ]
}
```

### Step 3: Run Bulk Scraping
```bash
python3 filter_generator.py
```

This will:
- Read your filter combinations
- Generate a batch scraping script
- Create organized output directories
- Process each enabled combination

## 📋 Detailed Usage

### Dropdown Scraper (`dropdown_scraper.py`)

**Purpose**: Discover all available options in dropdown menus

**Features**:
- Scrapes basic dropdown options
- Discovers state-dependent options (phases, constituencies)
- Saves data in multiple formats (JSON, CSV)
- Creates filter combination templates

**Output**:
```
scraped_data/
├── dropdown_options_20251015_143022.json    # Complete data
├── dropdown_options_20251015_143022.csv     # CSV format
└── filter_combinations_template_20251015_143022.json  # Template
```

### Filter Generator (`filter_generator.py`)

**Purpose**: Process filter combinations and generate batch scraping scripts

**Features**:
- Reads filter combinations from JSON
- Expands combinations with multiple values
- Generates batch processing scripts
- Creates organized output structure

**Configuration Format**:
```json
{
  "combinations": [
    {
      "name": "Combination Name",
      "filters": {
        "election": "Election Name",
        "election_type": "AC - GENERAL",
        "state": "State Name",
        "phase": "1",
        "constituency": "Constituency Name"
      },
      "enabled": true,
      "description": "Description"
    }
  ]
}
```

### Configuration Manager (`config_manager.py`)

**Purpose**: Helper tool for managing filter configurations

**Features**:
1. **Create Basic Combinations**: Generates template combinations
2. **Generate from Scraped Data**: Uses actual scraped options
3. **JSON ↔ CSV Conversion**: Edit combinations in Excel/Sheets
4. **Validation**: Check configuration file format

## 💡 Advanced Usage

### Bulk Processing Strategies

#### 1. All Constituencies in a State
```json
{
  "name": "All Bihar Constituencies",
  "filters": {
    "election": "Assembly GEN-BYE-Election-OCT-NOV-2025",
    "election_type": "AC - GENERAL",
    "state": "Bihar",
    "phase": "1",
    "constituency": ["AGIAON", "ALAMNAGAR", "ALAULI", "..."]
  },
  "enabled": true
}
```

#### 2. Multiple States, Same Parameters
```json
{
  "name": "Multiple States",
  "filters": {
    "election": "Assembly GEN-BYE-Election-OCT-NOV-2025",
    "election_type": "AC - GENERAL",
    "state": ["Bihar", "Uttar Pradesh", "West Bengal"],
    "phase": "1",
    "constituency": "AGIAON"
  },
  "enabled": true
}
```

#### 3. Auto-Generated Combinations
```json
{
  "auto_combinations": {
    "enabled": true,
    "parameters": {
      "elections": ["Assembly GEN-BYE-Election-OCT-NOV-2025"],
      "election_types": ["AC - GENERAL"],
      "states": ["Bihar", "Uttar Pradesh"],
      "phases": ["1", "2"],
      "constituencies": ["AGIAON", "ALAMNAGAR"]
    }
  }
}
```

### CSV Editing Workflow

1. Generate combinations: `python3 config_manager.py` → Option 1 or 2
2. Convert to CSV: `python3 config_manager.py` → Option 3
3. Edit CSV file in Excel/Google Sheets
4. Convert back to JSON: `python3 config_manager.py` → Option 4
5. Run bulk scraping: `python3 filter_generator.py`

## 📊 Output Structure

```
scraping_results_20251015_143022/
├── summary.json                    # Overall summary
├── batch_scraper.py               # Generated batch script
├── Bihar_AGIAON_General/          # Individual combination results
│   ├── combination_config.json
│   └── scraping_result.txt
└── Bihar_ALAMNAGAR_General/
    ├── combination_config.json
    └── scraping_result.txt
```

## 🔧 Customization

### Adding New Filter Fields
To add new filter fields, modify:
1. `dropdown_scraper.py` - Add new dropdown detection
2. `filter_generator.py` - Add field to combination processing
3. `pyy.py` - Add new global variables and selection logic

### Custom Output Formats
Modify the `run_scraping_for_combination()` function in `filter_generator.py` to change output format.

### Error Handling
Each script includes comprehensive error handling and logging. Check output messages for debugging information.

## 📝 Example Workflow

1. **Discover Options**:
   ```bash
   python3 dropdown_scraper.py
   ```

2. **Create Combinations**:
   ```bash
   python3 config_manager.py
   # Choose option 2 (generate from scraped data)
   ```

3. **Edit Combinations** (optional):
   ```bash
   python3 config_manager.py
   # Choose option 3 (JSON to CSV)
   # Edit the CSV file
   # Choose option 4 (CSV to JSON)
   ```

4. **Run Bulk Scraping**:
   ```bash
   python3 filter_generator.py
   ```

5. **Execute Batch Script** (for actual scraping):
   ```bash
   python3 scraping_results_*/batch_scraper.py
   ```

## 🚨 Important Notes

- **Rate Limiting**: The scripts include delays between requests to avoid overwhelming the server
- **Error Recovery**: Each combination is processed independently - one failure won't stop others
- **Data Validation**: Use the configuration manager to validate your combinations before running
- **Backup**: Keep backups of your filter combinations and scraped data

## 🔍 Troubleshooting

**Issue**: "No enabled combinations found"
- **Solution**: Check your `filter_combinations.json` and ensure `"enabled": true` for desired combinations

**Issue**: "Scraped options file not found"
- **Solution**: Run `dropdown_scraper.py` first to discover available options

**Issue**: "Invalid filter values"
- **Solution**: Use `config_manager.py` option 5 to validate your combinations file

**Issue**: Browser automation fails
- **Solution**: Ensure Chrome and selenium are properly installed: `pip3 install selenium webdriver-manager`
