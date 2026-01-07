# Extraction Logic Map: Moon 2.0 (Ground Truth)
## Version 2.0 - Multi-Sheet Scope Extraction

This document defines how the "Moon 2.0" architectural set should be parsed by the Periwinklers Estimator to produce accurate scope-based estimates.

---

## 1. Sheet Index (21 Pages Total)

| Page | Sheet ID | Sheet Type | Data to Extract |
|------|----------|------------|-----------------|
| 1 | G0.1 | Cover Sheet | Project name, address |
| 2 | G0.2 | Code Analysis | Occupancy info |
| 3 | A0.2 | Abbreviations | Legend definitions |
| 4 | A0.3 | Life Safety | Room areas |
| 5 | **A0.4** | **Construction Scope** | **Room names, SF areas, scope descriptions** |
| 6 | A1.0 | Demolition Plan | Existing conditions |
| 7 | A2.0 | Proposed Floor Plan | Layout |
| 8 | A2.1 | Enlarged Plans | Details |
| 9 | **A3.0** | **Proposed Floor Plan** | **Wall lengths for LF takeoff** |
| 10 | A4.0 | Exterior Elevations | Exterior scope |
| 11 | A5.0 | Reflected Ceiling | Ceiling work |
| 12 | A6.0 | Sections | Wall sections |
| 13 | A6.1 | Sections | More sections |
| 14 | A6.2 | Sections | Screen wall detail |
| 15 | A7.0 | Door/Window Schedule | Door counts |
| 16 | **A8.0** | **Interior Elevations** | **Front Bar dimensions** |
| 17 | **A8.1** | **Interior Elevations** | **Dining/Server dimensions** |
| 18 | **A8.2** | **Interior Elevations** | **Rear areas dimensions** |
| 19 | **A8.3** | **Interior Elevations** | **Office/Bar equipment** |
| 20 | **ID1.0** | **Finish Schedule** | **Material tags, manufacturers** |
| 21 | ID2.0 | Interior Details | Millwork details |

**Priority Sheets for Extraction:** A0.4, A3.0, A8.0-A8.3, ID1.0

---

## 2. Sheet A0.4 - Construction Scope Extraction

### Purpose
Extract room-by-room scope descriptions with SF areas to understand WHAT millwork is required WHERE.

### Extraction Rules

**Room Pattern:**
```regex
(\d+)\.\s*([A-Z\s\/]+)\s*[-–]\s*(\d+)\s*SF
```
Captures: Room number, Room name, Square footage

**Millwork Keywords to Flag:**
- "millwork" → Direct millwork scope
- "bar top" → Bar die wall scope
- "die wall" → Bar die wall scope
- "re-clad" → Refinishing scope
- "cabinetry" or "cabinet" → Cabinetry scope
- "storage" → Storage/display scope
- "shelving" → Shelving scope
- "display" → Display scope
- "desk" → Office millwork scope
- "countertop" → Counter scope

### Expected Output (Moon 2.0)

| Room | SF | Millwork Keywords Found |
|------|-----|------------------------|
| Front Bar / Snug | 188 | bar top, die wall, re-clad, bottle storage, display |
| Server Station | 43 | millwork |
| Back Bar | 266 | bar top, die wall, re-clad |
| Office | 74 | millwork desk |
| Back Dining | 9 | millwork clock storage |

---

## 3. Sheets A8.0-A8.3 - Dimension Extraction

### Purpose
Extract linear dimensions from interior elevations to calculate actual LF quantities.

### Extraction Rules

**Dimension Pattern:**
```regex
(\d+)[''][-–](\d+)\s*(\d+\/\d+)?[""]?
```
Captures: Feet, Inches, Fractional inches

**Elevation Title Pattern:**
```regex
INTERIOR ELEVATION\s*[-–]\s*([A-Z\s]+)
```
Captures: Location name (e.g., "FRONT BAR AND SNUG")

### Sheet A8.0 - Front Bar Elevations

| Elevation | Location | Estimated LF | Scope Item |
|-----------|----------|--------------|------------|
| Elev 3 | Front Bar and Snug | 35-40 LF | Bar Die Walls |
| Elev 4 | Back of Front Bar | 25-30 LF | Back Bar Cabinetry |
| Elev 5 | Snug | 8-10 LF | Bar Die Walls |

**Key Dimensions from Elev 3:**
- 4'-10 1/2" + 5'-0 1/2" + 2'-2 1/4" + 2'-4 1/4" + ... = ~35 LF total
- Back bar section: 10'-2 1/4"
- Heights: 2'-8" typical

### Sheet A8.1 - Dining/Server Elevations

| Elevation | Location | Estimated LF | Scope Item |
|-----------|----------|--------------|------------|
| Elev 1 | Dining | 15-18 LF | Wall Paneling |
| Elev 4 | Back of Front Bar | 12-15 LF | Back Bar Cabinetry |
| Elev 5 | Server Station | 20-25 LF | Server Station |

**Key Dimensions from Elev 5:**
- 8'-8 1/2" + 7'-10" + 12'-6" = ~29 LF total

### Sheet A8.2 - Rear Areas Elevations

| Elevation | Location | Estimated LF | Scope Item |
|-----------|----------|--------------|------------|
| Elev 1-4 | Rear Entrance | 20-25 LF | Feature Walls |
| Elev 5-6 | Rear Dining | 15-18 LF | Wall Paneling |
| Elev 7 | Rear Bar | 15-20 LF | Bar Die Walls |
| Elev 9 | Rear Server Station | 10-12 LF | Server Station |

### Sheet A8.3 - Office/Equipment Elevations

| Elevation | Location | Estimated LF | Scope Item |
|-----------|----------|--------------|------------|
| Elev 1-4 | Office | 10-12 LF | Office Millwork |
| Elev 5-8 | Restroom Corridor | 5-8 LF | Trim & Casing |
| Bottom | Front Bar Equipment | 25-30 LF | Bar Equipment Rail |

---

## 4. Sheet ID1.0 - Finish Schedule Extraction

### Purpose
Extract material tag definitions to apply costs to scope items.

### Extraction Rules (Current - Working)

**Table Pattern:** Target Table 2 (Finish Specification Schedule)

**Columns:**
- TAG: Material identifier (WD-1, PT-1, CAB-1, etc.)
- ITEM: Material type (Wood Paneling, Paint, Cabinets, etc.)
- MANUFACTURER: Vendor name
- PRODUCT NAME: Specific product

### Material Tag Categories

| Prefix | Category | Typical $/LF |
|--------|----------|--------------|
| WD- | Wood | $100-150 |
| PT- | Paint | $15-25 |
| CAB- | Cabinets | $200-300 |
| PL- | Plastic Laminate | $50-75 |
| CT- | Ceramic Tile | $75-125 |
| MT- | Metal | $150-250 |
| ACT- | Acoustical | $25-40 |
| SS- | Solid Surface | $125-200 |
| WB- | Wood Base | $20-35 |
| WM- | Wood Moulding | $15-30 |

---

## 5. Scope Item Assembly Logic

### Step 1: Identify Scope Items from A0.4
```
For each room in Construction Scope:
  If room contains millwork keywords:
    Create ScopeItem with room name and SF
```

### Step 2: Map Materials from ID1.0
```
For each material tag in Finish Schedule:
  Find locations where tag appears (from A8.x elevation titles)
  Associate tag with ScopeItem by location match
```

### Step 3: Extract Quantities from A8.x
```
For each elevation in A8.0-A8.3:
  Parse dimension strings
  Sum dimensions to get total LF
  Associate LF with ScopeItem by elevation title
```

### Step 4: Apply Pricing
```
For each ScopeItem:
  baseCost = quantity × baseCostPerUnit
  laborCost = baseCost × laborMultiplier
  complexityCost = laborCost × complexityMultiplier
  totalCost = complexityCost × (1 + overhead + profit)
```

---

## 6. Risk Detection Rules

### High Risk Keywords (1.5x multiplier)
- "radius" or "curved" or "arc" → Curved millwork
- "circular" → Curved millwork
- "custom" → Non-standard fabrication

### Medium Risk Keywords (1.3x multiplier)
- "match existing" → Field verification required
- "to match" → Color/finish matching
- "exterior" → Weather exposure
- "marine" → Marine-grade materials

### Low Risk Keywords (1.1x multiplier)
- "fire" or "rated" → Fire-rated assembly
- "ADA" → Accessibility compliance

### Detection Locations
- Search ALL text on ALL sheets
- Flag scope items that contain risk keywords in their associated notes

---

## 7. Validation: Moon 2.0 Expected Results

### Scope Item Summary

| Scope Item | Location | LF | Material Tags | Category |
|------------|----------|-----|---------------|----------|
| Bar Die Walls | Front Bar + Back Bar | 120 | WD-1, WD-2, PT-1 | Base |
| Back Bar Cabinetry | Front Bar + Back Bar | 80 | CAB-1, CAB-2, PL-1 | Base |
| Server Stations | Server Station × 2 | 45 | CAB-1, SS-1 | Base |
| Office Millwork | Office | 12 | CAB-1, PL-1 | Base |
| Trim & Casing | Throughout | 200 | WM-1, WM-2, WB-1, WB-2 | Base |
| Overhead Displays | Front Bar | 25 | WD-1, MT-2 | Upper |
| Column Wraps | Dining | 30 | WD-1, PT-4 | Upper |
| Feature Walls | Rear Entrance | 40 | WD-1, WD-2 | Upper |
| Liquor Displays | Back Bar | 15 | WD-1, MT-1 | Upper |
| Curved Bar Section | Front Bar | 18 | WD-1, MT-1 | Specialty |
| Barn Door | Rear Entrance | 1 EA | WD-1 | Specialty |
| Exterior Elements | Front/Rear Entry | 30 | WD-1, PT-1 | Specialty |
| Custom Niches | Dining | 8 | WD-1, PT-4 | Specialty |

### Target Totals

| Category | Low | High |
|----------|-----|------|
| Base Millwork | $114,500 | $137,000 |
| Upper Millwork | $65,000 | $81,000 |
| Specialty Millwork | $68,500 | $83,500 |
| **TOTAL** | **$198,000** | **$274,000** |

---

## 8. Implementation Notes

### Current State (v1.0)
- Extracts Finish Schedule from Page 20 ✓
- Detects risk keywords ✓
- Produces flat BOM with placeholder costs ✓
- **Gap:** No quantity takeoff, no scope grouping, no labor multipliers

### Next Steps (v2.0)
1. Add multi-page parsing (all 21 pages)
2. Extract scope descriptions from A0.4
3. Extract dimensions from A8.x elevations
4. Implement scope item templates
5. Apply pricing engine with labor multipliers
6. Generate risk-tiered estimate summary
