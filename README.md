# Periwinklers Millwork Estimator (PME)

A purpose-built internal web application to replace legacy estimating software (Innergy). The system ingests architectural PDF sets and uses AI/Computer Vision to generate quantitative Bill of Materials (BOM) based on first-principles analysis.

## Project Status

**Phase:** MVP Development  
**Status:** 🟢 Active

## Features

### Current (POC Complete)
- [x] PDF table extraction using `pdfplumber`
- [x] Finish Schedule parsing (Tag, Item, Manufacturer, Product Name)
- [x] CSV export of extracted data
- [x] Data cleaning and validation

### MVP (In Progress)
- [ ] Web interface for PDF upload
- [ ] Multi-sheet parsing (Plans, Elevations, Schedules)
- [ ] Material tag cross-referencing
- [ ] BOM generation with cost lookup
- [ ] Risk keyword detection

### Future
- [ ] Interactive PDF tracing for Linear Foot measurements
- [ ] Scale detection and calibration
- [ ] Material library database
- [ ] Bid history and versioning

## Tech Stack

- **Backend:** Python (FastAPI)
- **PDF Processing:** pdfplumber, OpenCV (future)
- **Frontend:** React/Next.js
- **Database:** PostgreSQL (future)

## Quick Start

```bash
# Install dependencies
pip install pdfplumber

# Run POC script
python scripts/moon_parser_poc.py
```

## Project Structure

```
periwinklers-estimator/
├── README.md
├── docs/
│   ├── PRD.md                          # Product Requirements Document
│   ├── extraction-logic-moon-2.0.md    # Extraction logic map
│   └── moon-2-0-colleague-estimate.md  # Baseline comparison data
├── scripts/
│   └── moon_parser_poc.py              # POC extraction script
├── data/
│   └── samples/                        # Sample PDF files
└── output/
    └── moon_finish_schedule.csv        # Extracted data
```

## Ground Truth: Moon 2.0

The "Moon 2.0 Permit Set" PDF is used as the validation dataset. Key sheets:
- **Sheet A3.0** (Page 9): Floor Plans - Linear Foot takeoffs
- **Sheet A8.0** (Page 16): Elevations - Heights and cabinet counts
- **Sheet ID1.0** (Page 20): Schedules - Material definitions

## Documentation

- [Product Requirements Document](docs/PRD.md)
- [Extraction Logic Map](docs/extraction-logic-moon-2.0.md)
- [Baseline Estimate](docs/moon-2-0-colleague-estimate.md)

## License

Internal use only - Periwinklers Millwork

---

*Last updated: January 7, 2026*
