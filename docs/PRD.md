# Product Requirements Document: Periwinklers Millwork Estimator
## Version 2.0 - Scope-Based Estimation Architecture

---

## 1. Problem Statement

Current estimating workflows rely on expensive, rigid software (Innergy) or manual "gut checks." This leads to opaque bidding. We need a tool that ingests architectural drawings and outputs a transparent, mathematically verifiable Bill of Materials (BOM).

**Gap Analysis Finding (v1.0 → v2.0):** The initial POC extracted material tags but produced estimates 100x lower than reality ($2k vs $200k). The root cause is treating material tags as discrete items rather than as components of **valued scope items** with quantities, labor, and complexity multipliers.

---

## 2. User Stories

### Core Stories (v1.0)
- **As an Estimator**, I want to upload a multi-page PDF so that the system automatically identifies which pages are Plans, Elevations, or Schedules.
- **As an Estimator**, I want to define a scale (e.g., 1/4" = 1'-0") on a floor plan and "trace" a wall to get an exact Linear Footage (LF).
- **As a Project Manager**, I want the system to read the "Finish Schedule" (e.g., WD-1 = Ash Gray Leathered) and automatically apply that material cost to the measured LF.
- **As a User**, I want to flag "High Risk" items (like Curved Bars) for manual review.

### New Stories (v2.0)
- **As an Estimator**, I want the system to extract scope descriptions from Construction Scope sheets (A0.4) so I understand WHAT work is being done, not just what materials are specified.
- **As an Estimator**, I want the system to extract dimensions from Interior Elevation sheets (A8.x) so I get actual LINEAR FEET for each millwork element.
- **As an Estimator**, I want materials grouped into **Scope Items** (e.g., "Bar Die Walls") that match how I bid work, not as a flat list of tags.
- **As a Project Manager**, I want estimates broken into **risk tiers** (Base, Upper, Specialty) so I can present options to clients.
- **As an Estimator**, I want labor multipliers applied automatically (2.5-3.0x for millwork) so the estimate reflects installed cost, not just material cost.

---

## 3. Technical Specifications

### 3.1 PDF Ingestion Module

**Library:** `pdf-parse` (Node.js) for text extraction. Future: `pdf.js` for visual parsing.

**Multi-Sheet Extraction Requirements:**

| Sheet Type | Example | Data Extracted |
|------------|---------|----------------|
| Finish Schedule | ID1.0 (Page 20) | Material tags, manufacturers, product names |
| Construction Scope | A0.4 (Page 5) | Room names, SF areas, scope descriptions |
| Interior Elevations | A8.0-A8.3 (Pages 16-19) | Dimension strings, elevation names |
| Floor Plans | A3.0 (Page 9) | Room layouts, wall lengths |

### 3.2 Data Structure (The "Brain") - REVISED

The application must map extracted data to this **hierarchical schema**:

```typescript
// Level 1: Scope Item (Bid Line Item)
interface ScopeItem {
  id: string;                    // "scope-001"
  name: string;                  // "Bar Die Walls"
  category: ScopeCategory;       // "base" | "upper" | "specialty"
  location: string;              // "Front Bar + Back Bar"
  
  // Quantity from elevations/plans
  quantity: number;              // 120
  unit: "LF" | "SF" | "EA";      // "LF"
  
  // Materials applied to this scope
  materials: MaterialApplication[];
  
  // Pricing
  baseCostPerUnit: number;       // $250/LF (material only)
  laborMultiplier: number;       // 2.5x
  complexityMultiplier: number;  // 1.2x for curved sections
  
  // Calculated
  materialCost: number;          // $30,000
  laborCost: number;             // $45,000
  totalCost: number;             // $90,000 (with overhead/profit)
  
  // Risk flags
  riskFlags: string[];           // ["CURVED", "MATCH_EXISTING"]
  requiresAlternate: boolean;    // true if specialty
}

// Level 2: Material Application (Tag + Location + Quantity)
interface MaterialApplication {
  tag: string;                   // "WD-1"
  item: string;                  // "Wood Paneling"
  manufacturer: string;          // "Custom"
  productName: string;           // "Cherry Veneer"
  
  // Where this material is applied
  location: string;              // "Front Bar Die Wall"
  sourceSheet: string;           // "A8.0"
  
  // Quantity at this location
  quantity: number;              // 45
  unit: "LF" | "SF" | "EA";      // "LF"
}

// Level 3: Risk Tier Classification
type ScopeCategory = "base" | "upper" | "specialty";

interface EstimateSummary {
  projectName: string;
  baseMilwork: ScopeItem[];      // Lump sum items
  upperMillwork: ScopeItem[];    // Line items
  specialtyMillwork: ScopeItem[]; // Alternates
  
  baseTotalLow: number;          // $125,000
  baseTotalHigh: number;         // $150,000
  fullBuildOutLow: number;       // $198,000
  fullBuildOutHigh: number;      // $274,000
}
```

### 3.3 Pricing Engine

**Material Rates ($/LF or $/SF):**

| Scope Type | Material $/LF | Installed $/LF | Notes |
|------------|---------------|----------------|-------|
| Bar Die Wall (standard) | $100 | $300 | 3.0x labor |
| Bar Die Wall (curved) | $150 | $450 | 3.0x labor + 1.5x complexity |
| Back Bar Cabinetry | $200 | $600 | 3.0x labor |
| Server Station | $150 | $400 | 2.7x labor |
| Trim & Casing | $25 | $75 | 3.0x labor |
| Overhead Displays | $250 | $700 | 2.8x labor |

**Complexity Multipliers:**

| Condition | Multiplier | Detection Keywords |
|-----------|------------|-------------------|
| Standard | 1.0x | (default) |
| Curved/Radius | 1.5x | "radius", "curved", "arc" |
| Exterior/Marine | 1.3x | "exterior", "marine", "weather" |
| Fire-Rated | 1.2x | "fire", "rated", "FR-" |
| Match Existing | 1.4x | "match existing", "to match" |

**Overhead & Profit:**

| Component | Percentage |
|-----------|------------|
| Material | 35% |
| Labor | 45% |
| Overhead | 12% |
| Profit | 8% |

### 3.4 Success Metrics

**POC (v1.0) - ACHIEVED:**
- Extract Finish Schedule from Page 20 with 95%+ accuracy ✓

**MVP (v2.0) - TARGET:**
- Extract scope items from all 21 pages
- Generate estimate within 20% of colleague baseline ($198k-$274k)
- Correctly classify items into Base/Upper/Specialty tiers
- Flag all risk items (Curved, Match Existing, Exterior)

**Production (v3.0) - FUTURE:**
- Visual dimension extraction from elevation drawings
- Interactive scale calibration for floor plans
- Integration with pricing database
- Historical project comparison

---

## 4. Implementation Phases

### Phase 1: Multi-Sheet Parsing (Current Sprint)
1. Parse ALL 21 pages of PDF
2. Identify sheet types by title block
3. Extract text from Construction Scope (A0.4)
4. Extract dimension patterns from Elevations (A8.x)

### Phase 2: Scope Item Templates
1. Define scope item templates for common millwork packages
2. Map material tags to scope items by location keywords
3. Aggregate quantities across locations

### Phase 3: Pricing Engine
1. Implement $/LF and $/SF rate tables
2. Apply labor multipliers by scope type
3. Apply complexity multipliers by risk keywords
4. Calculate totals by risk tier

### Phase 4: Validation
1. Test against Moon 2.0 PDF
2. Compare to colleague estimate
3. Iterate on extraction rules
4. Document accuracy metrics

---

## 5. Appendix: Moon 2.0 Validation Targets

| Scope Item | Target Low | Target High | Source |
|------------|------------|-------------|--------|
| Bar Die Walls | $35,000 | $42,000 | Colleague estimate |
| Back Bar Cabinetry | $48,000 | $56,000 | Colleague estimate |
| Server Stations | $16,000 | $20,000 | Colleague estimate |
| Office Millwork | $6,500 | $8,500 | Colleague estimate |
| Trim & Casing | $8,500 | $10,500 | Colleague estimate |
| **Base Total** | **$114,500** | **$137,000** | Colleague estimate |
| Overhead Displays | $25,000 | $31,000 | Colleague estimate |
| Column Wraps | $17,500 | $21,500 | Colleague estimate |
| Feature Walls | $12,500 | $15,500 | Colleague estimate |
| Liquor Displays | $10,000 | $13,000 | Colleague estimate |
| **Upper Total** | **$65,000** | **$81,000** | Colleague estimate |
| Curved Bar Section | $38,000 | $46,000 | Colleague estimate |
| Barn Door | $8,500 | $10,500 | Colleague estimate |
| Exterior Elements | $14,500 | $17,500 | Colleague estimate |
| Custom Niches | $7,500 | $9,500 | Colleague estimate |
| **Specialty Total** | **$68,500** | **$83,500** | Colleague estimate |
| **GRAND TOTAL** | **$198,000** | **$274,000** | Colleague estimate |
