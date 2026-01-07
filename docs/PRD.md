# Product Requirements Document: Periwinklers Millwork Estimator

## 1. Problem Statement
Current estimating workflows rely on expensive, rigid software (Innergy) or manual "gut checks." This leads to opaque bidding. We need a tool that ingests architectural drawings and outputs a transparent, mathematically verifiable Bill of Materials (BOM).

## 2. User Stories
- **As an Estimator**, I want to upload a multi-page PDF so that the system automatically identifies which pages are Plans, Elevations, or Schedules.
- **As an Estimator**, I want to define a scale (e.g., 1/4" = 1'-0") on a floor plan and "trace" a wall to get an exact Linear Footage (LF).
- **As a Project Manager**, I want the system to read the "Finish Schedule" (e.g., WD-1 = Ash Gray Leathered) and automatically apply that material cost to the measured LF.
- **As a User**, I want to flag "High Risk" items (like Curved Bars) for manual review.

## 3. Technical Specifications
### 3.1 PDF Ingestion Module
- **Library:** `pdfplumber` (Python) for text/table extraction. `OpenCV` (Future) for visual line detection.
- **Requirement:** Must handle standard architectural fonts and vector lines.

### 3.2 Data Structure (The "Brain")
The application must map extracted data to this schema:
- **Scope Item:** (e.g., "Front Bar Die Wall")
  - `Source`: Sheet Ref (e.g., A3.0)
  - `Quantity`: Float (e.g., 42.5)
  - `Unit`: Enum (LF, SF, EA)
  - `Material_Ref`: String (e.g., "WD-1")
  - `Complexity_Factor`: Float (1.0 = Standard, 1.5 = Radius/Complex)

### 3.3 Success Metric (POC)
The system effectively ingests the "Moon 2.0" PDF and outputs a CSV file listing the Finish Schedule items (Tag, Description, Manufacturer) with 95%+ accuracy.