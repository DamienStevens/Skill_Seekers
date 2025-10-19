# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Skill Seeker is a toolkit with two specialized tools for creating Claude AI skills:

1. **`doc_scraper.py`** - Converts documentation websites into Claude skills by scraping HTML
2. **`openapi_to_skill.py`** - Converts OpenAPI/Swagger specs into API reference skills

Both tools organize content, extract patterns, and package everything into uploadable `.zip` files for Claude.

## Prerequisites

**Python Version:** Python 3.7 or higher

**Required Dependencies:**
```bash
pip3 install requests beautifulsoup4
```

**Optional (for API-based enhancement):**
```bash
pip3 install anthropic
export ANTHROPIC_API_KEY=sk-ant-...
```

## Tool Selection Guide

**Use `openapi_to_skill.py` when:**
- You have an OpenAPI/Swagger specification (swagger.json or openapi.json)
- You need to document a REST API
- The documentation is JavaScript-rendered (Swagger UI, Redoc, etc.)
- Speed is important (3 seconds vs 20-40 minutes)

**Use `doc_scraper.py` when:**
- You have narrative documentation (tutorials, guides, concepts)
- The site has static HTML content
- You need to scrape framework/library documentation (React, Vue, Godot, etc.)

## Core Commands

### OpenAPI/Swagger API Documentation (NEW!)

```bash
# 1. Install dependencies
pip3 install requests

# 2. Convert OpenAPI spec to skill
python3 openapi_to_skill.py \
  --url https://api.example.com/swagger.json \
  --name myapi \
  --description "My API for doing things"

# From local file
python3 openapi_to_skill.py --file swagger.json --name myapi

# Interactive mode
python3 openapi_to_skill.py --interactive

# 3. Package the skill
python3 package_skill.py output/myapi/

# Result: myapi.zip ready to upload (Time: ~3 seconds)
```

**Real Example:**
```bash
# Servosity API with 317 endpoints
python3 openapi_to_skill.py \
  --url https://api.servosity.com/swagger.json \
  --name servosity \
  --description "Servosity backup and disaster recovery API"

python3 package_skill.py output/servosity/
# ✅ Generated in 3 seconds with 33 resource files
```

### Documentation Website Scraping

#### Quick Start - Use a Preset

```bash
# Scrape and build with a preset configuration
python3 doc_scraper.py --config configs/godot.json
python3 doc_scraper.py --config configs/react.json
python3 doc_scraper.py --config configs/vue.json
python3 doc_scraper.py --config configs/django.json
python3 doc_scraper.py --config configs/fastapi.json
```

### First-Time User Workflow (Recommended)

```bash
# 1. Install dependencies (one-time)
pip3 install requests beautifulsoup4

# 2. Estimate page count BEFORE scraping (fast, no data download)
python3 estimate_pages.py configs/godot.json
# Time: ~1-2 minutes, shows estimated total pages and recommended max_pages

# 3. Scrape with local enhancement (uses Claude Code Max, no API key)
python3 doc_scraper.py --config configs/godot.json --enhance-local
# Time: 20-40 minutes scraping + 60 seconds enhancement

# 4. Package the skill
python3 package_skill.py output/godot/

# Result: godot.zip ready to upload to Claude
```

### Interactive Mode

```bash
# Step-by-step configuration wizard
python3 doc_scraper.py --interactive
```

### Quick Mode (Minimal Config)

```bash
# Create skill from any documentation URL
python3 doc_scraper.py --name react --url https://react.dev/ --description "React framework for UIs"
```

### Skip Scraping (Use Cached Data)

```bash
# Fast rebuild using previously scraped data
python3 doc_scraper.py --config configs/godot.json --skip-scrape
# Time: 1-3 minutes (instant rebuild)
```

### Enhancement Options

**LOCAL Enhancement (Recommended - No API Key Required):**
```bash
# During scraping
python3 doc_scraper.py --config configs/react.json --enhance-local

# Standalone after scraping
python3 enhance_skill_local.py output/react/
```

**API Enhancement (Alternative - Requires API Key):**
```bash
# During scraping
python3 doc_scraper.py --config configs/react.json --enhance

# Standalone after scraping
python3 enhance_skill.py output/react/
python3 enhance_skill.py output/react/ --api-key sk-ant-...
```

### Package the Skill

```bash
# Package skill directory into .zip file
python3 package_skill.py output/godot/
# Result: output/godot.zip
```

### Force Re-scrape

```bash
# Delete cached data and re-scrape from scratch
rm -rf output/godot_data/
python3 doc_scraper.py --config configs/godot.json
```

### Estimate Page Count (Before Scraping)

```bash
# Quick estimation - discover up to 100 pages
python3 estimate_pages.py configs/react.json --max-discovery 100
# Time: ~30-60 seconds

# Full estimation - discover up to 1000 pages (default)
python3 estimate_pages.py configs/godot.json
# Time: ~1-2 minutes

# Deep estimation - discover up to 2000 pages
python3 estimate_pages.py configs/vue.json --max-discovery 2000
# Time: ~3-5 minutes

# What it shows:
# - Estimated total pages
# - Recommended max_pages value
# - Estimated scraping time
# - Discovery rate (pages/sec)
```

**Why use estimation:**
- Validates config URL patterns before full scrape
- Helps set optimal `max_pages` value
- Estimates total scraping time
- Fast (only HEAD requests + minimal parsing)
- No data downloaded or stored

## Repository Architecture

### File Structure

```
Skill_Seekers/
├── doc_scraper.py              # Documentation scraper (~956 lines)
├── openapi_to_skill.py         # OpenAPI/Swagger converter (~500 lines) ⭐ NEW!
├── estimate_pages.py           # Page count estimator (~258 lines)
├── enhance_skill.py            # AI enhancement API-based (~292 lines)
├── enhance_skill_local.py      # AI enhancement LOCAL (~244 lines)
├── package_skill.py            # Skill packager (~78 lines)
├── run_tests.py                # Test runner with 71 tests (~229 lines)
├── tests/                      # Test suite
│   ├── test_config_validation.py   # Config validation tests
│   ├── test_scraper_features.py    # Scraper feature tests
│   └── test_integration.py         # Integration tests
├── configs/                    # Preset configurations
│   ├── godot.json
│   ├── react.json
│   ├── vue.json
│   ├── django.json
│   ├── fastapi.json
│   ├── kubernetes.json
│   └── steam-economy-complete.json
├── docs/                       # Documentation
│   ├── CLAUDE.md               # Detailed technical architecture
│   ├── ENHANCEMENT.md          # Enhancement guide
│   ├── UPLOAD_GUIDE.md         # How to upload skills
│   ├── USAGE.md                # Usage guide
│   └── TESTING.md              # Testing guide
└── output/                     # Generated output (git-ignored)
    ├── {name}_data/            # Scraped raw data (cached, doc_scraper only)
    │   ├── pages/*.json        # Individual page data
    │   └── summary.json        # Scraping summary
    └── {name}/                 # Built skill directory
        ├── SKILL.md            # Main skill file
        ├── SKILL.md.backup     # Backup (if enhanced)
        ├── references/         # Categorized documentation
        │   ├── index.md        # All endpoints or pages
        │   ├── authentication.md  # Auth guide (OpenAPI)
        │   ├── users.md        # Resource files (OpenAPI)
        │   ├── getting_started.md # Category files (doc_scraper)
        │   └── ...
        ├── scripts/            # Empty (user scripts)
        └── assets/             # Empty (user assets)
```

### Data Flow - OpenAPI Converter (NEW!)

1. **Fetch Phase** (`load_spec_from_url()` in openapi_to_skill.py):
   - Input: URL to swagger.json or openapi.json
   - Process: Single HTTP GET request
   - Output: Parsed JSON spec in memory

2. **Parse Phase** (`__init__()` in OpenAPIToSkillConverter):
   - Input: OpenAPI/Swagger JSON
   - Process: Extract metadata (title, version, base URL, auth schemes)
   - Output: Structured spec data

3. **Group Phase** (`group_by_resource()` in openapi_to_skill.py):
   - Input: All paths from spec
   - Process: Group endpoints by resource (first path segment)
   - Output: Dictionary mapping resources to endpoints
   - Example: `/backups/`, `/backups/{id}/` → "backups" resource

4. **Generate Phase** (`convert()` in openapi_to_skill.py):
   - Input: Grouped endpoints
   - Process: Generate markdown files for each resource
   - Output:
     - `references/{resource}.md` - One file per resource
     - `references/index.md` - All endpoints listed
     - `references/authentication.md` - Auth guide
     - `SKILL.md` - API overview with quick reference

5. **Package Phase** (package_skill.py):
   - Input: Skill directory
   - Process: Zip all files
   - Output: `{name}.zip`

**Key Differences from doc_scraper.py:**
- ✅ No caching (single request, fast rebuild)
- ✅ No scraping loop (one JSON file)
- ✅ No enhancement needed (complete from spec)
- ✅ Resource-based organization vs topic-based
- ✅ Auto-generated curl examples

### Data Flow - Documentation Scraper

1. **Scrape Phase** (`scrape_all()` in doc_scraper.py:230):
   - Input: Config JSON (name, base_url, selectors, url_patterns, categories)
   - Process: BFS traversal from base_url or start_urls, respecting include/exclude patterns
   - Output: `output/{name}_data/pages/*.json` + `summary.json`

2. **Build Phase** (`build_skill()` in doc_scraper.py:600):
   - Input: Scraped JSON data from `output/{name}_data/`
   - Process: Load pages → Smart categorize → Extract patterns → Generate references
   - Output: `output/{name}/SKILL.md` + `output/{name}/references/*.md`

3. **Enhancement Phase** (optional):
   - Input: Built skill directory with references
   - Process: Claude analyzes references and rewrites SKILL.md
   - Output: Enhanced SKILL.md with real examples and guidance

4. **Package Phase**:
   - Input: Skill directory
   - Process: Zip all files (excluding .backup)
   - Output: `{name}.zip`

### Configuration File Structure

Config files (`configs/*.json`) define scraping behavior:

```json
{
  "name": "godot",
  "description": "When to use this skill",
  "base_url": "https://docs.godotengine.org/en/stable/",
  "selectors": {
    "main_content": "div[role='main']",
    "title": "title",
    "code_blocks": "pre"
  },
  "url_patterns": {
    "include": [],
    "exclude": ["/search.html", "/_static/"]
  },
  "categories": {
    "getting_started": ["introduction", "getting_started"],
    "scripting": ["scripting", "gdscript"],
    "api": ["api", "reference", "class"]
  },
  "rate_limit": 0.5,
  "max_pages": 500
}
```

**Config Parameters:**
- `name`: Skill identifier (output directory name)
- `description`: When Claude should use this skill
- `base_url`: Starting URL for scraping (used for URL validation)
- `start_urls` (optional): Array of specific starting URLs to scrape from. If not provided, uses `base_url`
- `selectors.main_content`: CSS selector for main content (common: `article`, `main`, `div[role="main"]`)
- `selectors.title`: CSS selector for page title
- `selectors.code_blocks`: CSS selector for code samples
- `url_patterns.include`: Only scrape URLs containing these patterns
- `url_patterns.exclude`: Skip URLs containing these patterns
- `categories`: Keyword mapping for categorization
- `rate_limit`: Delay between requests (seconds)
- `max_pages`: Maximum pages to scrape

## Key Features & Implementation

### Auto-Detect Existing Data
Tool checks for `output/{name}_data/` and prompts to reuse, avoiding re-scraping.

### Language Detection
Detects code languages from:
1. CSS class attributes (`language-*`, `lang-*`)
2. Heuristics (keywords like `def`, `const`, `func`, etc.)

See: `detect_language()` in doc_scraper.py:137

### Pattern Extraction
Looks for "Example:", "Pattern:", "Usage:" markers in content and extracts following code blocks (up to 5 per page).

See: `extract_patterns()` in doc_scraper.py:169

### Smart Categorization
- Scores pages against category keywords (3 points for URL match, 2 for title, 1 for content)
- Threshold of 2+ for categorization
- Auto-infers categories from URL segments if none provided
- Falls back to "other" category

See: `smart_categorize()` and `infer_categories()` in doc_scraper.py:321 and doc_scraper.py:364

### Enhanced SKILL.md Generation
Generated with:
- Real code examples from documentation (language-annotated)
- Quick reference patterns extracted from docs
- Common pattern section
- Category file listings

See: `create_enhanced_skill_md()` in doc_scraper.py:465

## Common Workflows

### First Time (With Scraping + Enhancement)

```bash
# 1. Scrape + Build + AI Enhancement (LOCAL, no API key)
python3 doc_scraper.py --config configs/godot.json --enhance-local

# 2. Wait for enhancement terminal to close (~60 seconds)

# 3. Verify quality
cat output/godot/SKILL.md

# 4. Package
python3 package_skill.py output/godot/

# Result: godot.zip ready for Claude
# Time: 20-40 minutes (scraping) + 60 seconds (enhancement)
```

### Using Cached Data (Fast Iteration)

```bash
# 1. Use existing data + Local Enhancement
python3 doc_scraper.py --config configs/godot.json --skip-scrape
python3 enhance_skill_local.py output/godot/

# 2. Package
python3 package_skill.py output/godot/

# Time: 1-3 minutes (build) + 60 seconds (enhancement)
```

### Without Enhancement (Basic)

```bash
# 1. Scrape + Build (no enhancement)
python3 doc_scraper.py --config configs/godot.json

# 2. Package
python3 package_skill.py output/godot/

# Note: SKILL.md will be basic template - enhancement recommended
# Time: 20-40 minutes
```

### Creating a New Framework Config

**Option 1: Interactive**
```bash
python3 doc_scraper.py --interactive
# Follow prompts, it creates the config for you
```

**Option 2: Copy and Modify**
```bash
# Copy a preset
cp configs/react.json configs/myframework.json

# Edit it
nano configs/myframework.json

# Test with limited pages first
# Set "max_pages": 20 in config

# Use it
python3 doc_scraper.py --config configs/myframework.json
```

## Testing

### Running Tests

```bash
# Run all tests (71 tests total)
python3 run_tests.py

# Run with verbose output
python3 run_tests.py --verbose

# Run specific test suite
python3 run_tests.py --suite config      # Config validation tests
python3 run_tests.py --suite features    # Scraper feature tests
python3 run_tests.py --suite integration # Integration tests

# List all available tests
python3 run_tests.py --list

# Stop on first failure
python3 run_tests.py --failfast

# Quiet mode (minimal output)
python3 run_tests.py --quiet
```

**Test Suites:**
- `test_config_validation.py`: Tests for config file validation, URL patterns, selectors
- `test_scraper_features.py`: Tests for content extraction, language detection, categorization
- `test_integration.py`: End-to-end workflow tests

**Test Output:**
- Colored output with ✓/✗ indicators
- Summary with success rate
- Breakdown by test category
- Exit code 0 if all tests pass, 1 otherwise

### Verification

### Finding the Right CSS Selectors

Before creating a config, test selectors with BeautifulSoup:

```python
from bs4 import BeautifulSoup
import requests

url = "https://docs.example.com/page"
soup = BeautifulSoup(requests.get(url).content, 'html.parser')

# Try different selectors
print(soup.select_one('article'))
print(soup.select_one('main'))
print(soup.select_one('div[role="main"]'))
print(soup.select_one('div.content'))

# Test code block selector
print(soup.select('pre code'))
print(soup.select('pre'))
```

### Verify Output Quality

After building, verify the skill quality:

```bash
# Check SKILL.md has real examples
cat output/godot/SKILL.md

# Check category structure
cat output/godot/references/index.md

# List all reference files
ls output/godot/references/

# Check specific category content
cat output/godot/references/getting_started.md

# Verify code samples have language detection
grep -A 3 "```" output/godot/references/*.md | head -20
```

### Test with Limited Pages

For faster testing, edit config to limit pages:

```json
{
  "max_pages": 20  // Test with just 20 pages
}
```

## Troubleshooting

### No Content Extracted
**Problem:** Pages scraped but content is empty

**Solution:** Check `main_content` selector in config. Try:
- `article`
- `main`
- `div[role="main"]`
- `div.content`

Use the BeautifulSoup testing approach above to find the right selector.

### Poor Categorization
**Problem:** Pages not categorized well

**Solution:** Edit `categories` section in config with better keywords specific to the documentation structure. Check URL patterns in scraped data:

```bash
# See what URLs were scraped
cat output/godot_data/summary.json | grep url | head -20
```

### Data Exists But Won't Use It
**Problem:** Tool won't reuse existing data

**Solution:** Force re-scrape:
```bash
rm -rf output/myframework_data/
python3 doc_scraper.py --config configs/myframework.json
```

### Rate Limiting Issues
**Problem:** Getting rate limited or blocked by documentation server

**Solution:** Increase `rate_limit` value in config:
```json
{
  "rate_limit": 1.0  // Change from 0.5 to 1.0 seconds
}
```

### Package Path Error
**Problem:** doc_scraper.py shows wrong package_skill.py path

**Expected output:**
```bash
python3 package_skill.py output/godot/
```

**Not:**
```bash
python3 /mnt/skills/examples/skill-creator/scripts/package_skill.py output/godot/
```

The correct command uses the local `package_skill.py` in the repository root.

## Key Code Locations

### openapi_to_skill.py (NEW!)
- **Load spec**: `load_spec_from_url()` openapi_to_skill.py:448
- **Parse OpenAPI**: `__init__()` openapi_to_skill.py:29
- **Base URL extraction**: `_get_base_url()` openapi_to_skill.py:55
- **Security parsing**: `_parse_security()` openapi_to_skill.py:69
- **Resource extraction**: `_extract_resource_name()` openapi_to_skill.py:88
- **Endpoint grouping**: `group_by_resource()` openapi_to_skill.py:99
- **Parameter formatting**: `_format_parameter()` openapi_to_skill.py:120
- **Curl example generation**: `_generate_curl_example()` openapi_to_skill.py:135
- **Resource file generation**: `generate_resource_file()` openapi_to_skill.py:181
- **Index generation**: `generate_index()` openapi_to_skill.py:274
- **Auth guide generation**: `generate_authentication_guide()` openapi_to_skill.py:295
- **SKILL.md generation**: `generate_skill_md()` openapi_to_skill.py:327
- **Main workflow**: `convert()` openapi_to_skill.py:405

### doc_scraper.py
- **URL validation**: `is_valid_url()` doc_scraper.py:51
- **Content extraction**: `extract_content()` doc_scraper.py:68
- **Language detection**: `detect_language()` doc_scraper.py:137
- **Pattern extraction**: `extract_patterns()` doc_scraper.py:169
- **Scraping loop**: `scrape_all()` doc_scraper.py:230
- **Smart categorization**: `smart_categorize()` doc_scraper.py:321
- **Category inference**: `infer_categories()` doc_scraper.py:364
- **Quick reference generation**: `generate_quick_reference()` doc_scraper.py:392
- **SKILL.md generation**: `create_enhanced_skill_md()` doc_scraper.py:465
- **Build skill**: `build_skill()` doc_scraper.py:600
- **Main workflow**: `main()` doc_scraper.py:810

## Enhancement Details

### LOCAL Enhancement (Recommended)
- Uses your Claude Code Max plan (no API costs)
- Opens new terminal with Claude Code
- Analyzes reference files automatically
- Takes 30-60 seconds
- Quality: 9/10 (comparable to API version)
- Backs up original SKILL.md to SKILL.md.backup

### API Enhancement (Alternative)
- Uses Anthropic API (~$0.15-$0.30 per skill)
- Requires ANTHROPIC_API_KEY
- Same quality as LOCAL
- Faster (no terminal launch)
- Better for automation/CI

**What Enhancement Does:**
1. Reads reference documentation files
2. Analyzes content with Claude
3. Extracts 5-10 best code examples
4. Creates comprehensive quick reference
5. Adds domain-specific key concepts
6. Provides navigation guidance for different skill levels
7. Transforms 75-line templates into 500+ line comprehensive guides

## Performance

### OpenAPI Converter
| Task | Time | Notes |
|------|------|-------|
| Convert OpenAPI | ~3 sec | Single HTTP request |
| Generate docs | <1 sec | All endpoints |
| Packaging | 5-10 sec | Final zip |
| **Total** | **~10 sec** | 300+ endpoints |

### Documentation Scraper
| Task | Time | Notes |
|------|------|-------|
| Scraping | 15-45 min | First time only |
| Building | 1-3 min | Fast! |
| Re-building | <1 min | With --skip-scrape |
| Enhancement (LOCAL) | 30-60 sec | Uses Claude Code Max |
| Enhancement (API) | 20-40 sec | Requires API key |
| Packaging | 5-10 sec | Final zip |

## Additional Documentation

- **[README.md](README.md)** - Complete user documentation
- **[QUICKSTART.md](QUICKSTART.md)** - Get started in 3 steps
- **[docs/CLAUDE.md](docs/CLAUDE.md)** - Detailed technical architecture
- **[docs/ENHANCEMENT.md](docs/ENHANCEMENT.md)** - AI enhancement guide
- **[docs/UPLOAD_GUIDE.md](docs/UPLOAD_GUIDE.md)** - How to upload skills to Claude
- **[STRUCTURE.md](STRUCTURE.md)** - Repository structure

## Notes for Claude Code

- This repository contains **two specialized tools**:
  - `doc_scraper.py` - For documentation websites (~956 lines)
  - `openapi_to_skill.py` - For OpenAPI/Swagger APIs (~500 lines) ⭐ NEW!
- Single-file designs for portability
- Minimal dependencies (requests, beautifulsoup4, optional: anthropic)
- Comprehensive test suite (71 tests) - run with `python3 run_tests.py`
- Output is cached and reusable in `output/` (git-ignored)
- Enhancement is optional for doc_scraper, not needed for openapi_to_skill
- Virtual environment located in `venv/` (git-ignored)

## Troubleshooting - OpenAPI Issues

### JavaScript-Rendered Swagger UI
**Problem:** Documentation site (e.g., `/docs/`) shows Swagger UI but scraping extracts nothing

**Solution:** Use `openapi_to_skill.py` instead of `doc_scraper.py`
- Swagger UIs are SPAs that render via JavaScript
- BeautifulSoup can't execute JavaScript
- The swagger.json/openapi.json is the source of truth
- Find the spec URL (usually `/swagger.json`, `/openapi.json`, or `/docs/swagger.json`)

**Example:**
```bash
# ❌ This won't work (JavaScript-rendered):
python3 doc_scraper.py --url https://api.example.com/docs/

# ✅ This works (fetches swagger.json directly):
python3 openapi_to_skill.py --url https://api.example.com/swagger.json --name myapi
```

### Finding the OpenAPI Spec URL
Try these common paths:
- `https://api.example.com/swagger.json`
- `https://api.example.com/openapi.json`
- `https://api.example.com/docs/swagger.json`
- `https://api.example.com/api/v1/swagger.json`

Or check the Swagger UI page source for the spec URL:
```bash
curl https://api.example.com/docs/ | grep -i swagger | grep -i url
```
