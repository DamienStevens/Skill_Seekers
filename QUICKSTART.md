# Quick Start Guide

## 🚀 Choose Your Path

### Path 1: Documentation Website → Skill
For frameworks, libraries, game engines (React, Vue, Godot, etc.)
**Time:** 20-40 minutes | **Tool:** `doc_scraper.py`

### Path 2: OpenAPI/Swagger → API Skill (NEW!)
For REST APIs with OpenAPI specs (most modern APIs)
**Time:** 3 seconds | **Tool:** `openapi_to_skill.py`

---

## 🔌 Path 1: OpenAPI/Swagger (Fastest!)

### 3 Steps for APIs

#### Step 1: Install Dependencies
```bash
pip3 install requests
```

#### Step 2: Convert OpenAPI Spec
```bash
# From URL
python3 openapi_to_skill.py \
  --url https://api.example.com/swagger.json \
  --name myapi \
  --description "My API"

# From file
python3 openapi_to_skill.py \
  --file swagger.json \
  --name myapi

# Interactive
python3 openapi_to_skill.py --interactive
```

#### Step 3: Package
```bash
python3 package_skill.py output/myapi/
```

**Done!** You have `myapi.zip` with complete API documentation.

**Real Example:**
```bash
# Servosity API (317 endpoints)
python3 openapi_to_skill.py \
  --url https://api.servosity.com/swagger.json \
  --name servosity

python3 package_skill.py output/servosity/
# ✅ 317 endpoints documented in 3 seconds!
```

---

## 📚 Path 2: Documentation Website

### 4 Steps for Documentation Sites

#### Step 1: Install Dependencies

```bash
pip3 install requests beautifulsoup4
```

#### Step 2: Run the Tool

**Option A: Use a Preset (Easiest)**
```bash
python3 doc_scraper.py --config configs/godot.json
```

**Option B: Interactive Mode**
```bash
python3 doc_scraper.py --interactive
```

**Option C: Quick Command**
```bash
python3 doc_scraper.py --name react --url https://react.dev/
```

#### Step 3: Enhance SKILL.md (Recommended)

```bash
# LOCAL enhancement (no API key, uses Claude Code Max)
python3 enhance_skill_local.py output/godot/
```

**This takes 60 seconds and dramatically improves the SKILL.md quality!**

#### Step 4: Package the Skill

```bash
python3 package_skill.py output/godot/
```

**Done!** You now have `godot.zip` ready to use.

---

## 📋 Available Presets

```bash
# Godot Engine
python3 doc_scraper.py --config configs/godot.json

# React
python3 doc_scraper.py --config configs/react.json

# Vue.js
python3 doc_scraper.py --config configs/vue.json

# Django
python3 doc_scraper.py --config configs/django.json

# FastAPI
python3 doc_scraper.py --config configs/fastapi.json
```

---

## ⚡ Using Existing Data (Fast!)

If you already scraped once:

```bash
python3 doc_scraper.py --config configs/godot.json

# When prompted:
✓ Found existing data: 245 pages
Use existing data? (y/n): y

# Builds in seconds!
```

Or use `--skip-scrape`:
```bash
python3 doc_scraper.py --config configs/godot.json --skip-scrape
```

---

## 🎯 Complete Example (Recommended Workflow)

```bash
# 1. Install (once)
pip3 install requests beautifulsoup4

# 2. Scrape React docs with LOCAL enhancement
python3 doc_scraper.py --config configs/react.json --enhance-local
# Wait 15-30 minutes (scraping) + 60 seconds (enhancement)

# 3. Package
python3 package_skill.py output/react/

# 4. Use react.zip in Claude!
```

**Alternative: Enhancement after scraping**
```bash
# 2a. Scrape only (no enhancement)
python3 doc_scraper.py --config configs/react.json

# 2b. Enhance later
python3 enhance_skill_local.py output/react/

# 3. Package
python3 package_skill.py output/react/
```

---

## 💡 Pro Tips

### Test with Small Pages First
Edit config file:
```json
{
  "max_pages": 20  // Test with just 20 pages
}
```

### Rebuild Instantly
```bash
# After first scrape, you can rebuild instantly:
python3 doc_scraper.py --config configs/react.json --skip-scrape
```

### Create Custom Config
```bash
# Copy a preset
cp configs/react.json configs/myframework.json

# Edit it
nano configs/myframework.json

# Use it
python3 doc_scraper.py --config configs/myframework.json
```

---

## 📁 What You Get

```
output/
├── godot_data/          # Raw scraped data (reusable!)
└── godot/               # The skill
    ├── SKILL.md        # With real code examples!
    └── references/     # Organized docs
```

---

## ❓ Need Help?

See **README.md** for:
- Complete documentation
- Config file structure
- Troubleshooting
- Advanced usage

---

## 🎮 Let's Go!

```bash
# Godot
python3 doc_scraper.py --config configs/godot.json

# Or interactive
python3 doc_scraper.py --interactive
```

That's it! 🚀
