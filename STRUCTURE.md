# Repository Structure

```
Skill_Seekers/
│
├── README.md                      # Main documentation (start here!)
├── QUICKSTART.md                  # Quick start guide (2 paths)
├── CLAUDE.md                      # Project instructions for Claude Code
├── STRUCTURE.md                   # This file
├── LICENSE                        # MIT License
├── .gitignore                     # Git ignore rules
│
├── 🐍 Core Tools
│   ├── doc_scraper.py             # Documentation website scraper (~956 lines)
│   ├── openapi_to_skill.py        # OpenAPI/Swagger converter (~500 lines) ⭐ NEW!
│   ├── enhance_skill.py           # AI enhancement (API-based, ~292 lines)
│   ├── enhance_skill_local.py     # AI enhancement (LOCAL, no API, ~244 lines)
│   ├── package_skill.py           # Skill packaging tool (~78 lines)
│   └── estimate_pages.py          # Page count estimator (~258 lines)
│
├── 🧪 Testing
│   ├── run_tests.py               # Test runner (~229 lines, 71 tests)
│   └── tests/
│       ├── test_config_validation.py
│       ├── test_scraper_features.py
│       └── test_integration.py
│
├── 📁 configs/                    # Preset configurations
│   ├── godot.json
│   ├── react.json
│   ├── vue.json
│   ├── django.json
│   ├── fastapi.json
│   ├── kubernetes.json
│   ├── steam-inventory.json
│   ├── steam-economy.json
│   └── steam-economy-complete.json
│
├── 📚 docs/                       # Detailed documentation
│   ├── CLAUDE.md                  # Technical architecture
│   ├── ENHANCEMENT.md             # AI enhancement guide
│   ├── UPLOAD_GUIDE.md            # How to upload skills
│   ├── USAGE.md                   # Comprehensive usage guide
│   ├── TESTING.md                 # Testing guide
│   └── READY_TO_SHARE.md          # Sharing checklist
│
└── 📦 output/                     # Generated skills (git-ignored)
    ├── {name}_data/               # Scraped raw data (cached, doc_scraper only)
    ├── {name}/                    # Built skill directory
    │   ├── SKILL.md               # Main skill file
    │   ├── references/            # Reference documentation
    │   ├── scripts/               # Helper scripts (user-added)
    │   └── assets/                # Assets/templates (user-added)
    └── {name}.zip                 # Packaged skill (ready to upload)
```

## Key Files

### For Users:
- **README.md** - Complete overview and feature list
- **QUICKSTART.md** - Choose your path (OpenAPI or Docs)
- **configs/** - 9 ready-to-use presets
- **doc_scraper.py** - For documentation websites
- **openapi_to_skill.py** - For REST APIs with OpenAPI/Swagger ⭐ NEW!

### Tools Comparison:

| Tool | Use Case | Speed | Output |
|------|----------|-------|--------|
| `openapi_to_skill.py` | REST APIs (OpenAPI/Swagger) | ~3 seconds | API endpoints with examples |
| `doc_scraper.py` | Documentation sites | 20-40 minutes | Tutorials, guides, concepts |

### For Developers:
- **doc_scraper.py** - Documentation scraper (~956 lines)
- **openapi_to_skill.py** - OpenAPI converter (~500 lines)
- **docs/CLAUDE.md** - Architecture and internals
- **docs/USAGE.md** - Comprehensive usage guide
- **run_tests.py** - Test suite (71 tests)

### For Contributors:
- **LICENSE** - MIT License
- **.gitignore** - What Git ignores
- **docs/READY_TO_SHARE.md** - Distribution guide
- **tests/** - Test suite
