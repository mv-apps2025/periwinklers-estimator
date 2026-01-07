# Extraction Logic Map: Moon 2.0 (Ground Truth)

This document defines how the "Moon 2.0" architectural set should be parsed by the Periwinklers Estimator.

## 1. Sheet Indexing (The "Where")
The system must identify sheet types based on the Title Block (Bottom Right Corner):
- **Floor Plans:** Sheet A3.0 ("Proposed Floor Plan") [Ref: PDF Pg 9]. Used for Linear Foot (LF) takeoffs.
- **Elevations:** Sheet A8.0 ("Interior Elevations") [Ref: PDF Pg 16]. Used for Vertical Height and Cabinetry Counts.
- **Schedules:** Sheet ID1.0 ("Interior Design General Notes and Schedules") [Ref: PDF Pg 20]. Used for Material Definitions.

## 2. Logic Example: "Front Bar Die Wall"
To estimate the "Front Bar Die Wall", the code must execute this flow:
1. **Locate:** Find "Front Bar" on Sheet A3.0 [Ref: PDF Pg 9].
2. **Measure:** Trace the die wall line on A3.0. -> *Result: ~42 LF*.
3. **Cross-Reference:** Find "Front Bar" on Sheet A8.0, Detail 3 [Ref: PDF Pg 16]. Confirm Height (~42").
4. **Identify Material:** Read Note/Tag on A8.0. -> *Result: "WD-1"* (Wood Paneling).
5. **Lookup Cost:** Search Sheet ID1.0 (Schedule) for "WD-1". -> *Result: "Ash Gray Leathered"* [Ref: PDF Pg 20].

## 3. Logic Example: "Back Bar Base Cabinetry"
1. **Locate:** Find "Back Bar" on A8.0, Detail 4 [Ref: PDF Pg 17].
2. **Count:** Identify door/drawer distinct units. -> *Result: Count Base Units*.
3. **Identify Material:** Read Finish Tag "PL-1" on A8.0.
4. **Lookup Cost:** Search Sheet ID1.0 for "PL-1". -> *Result: "Black Velvet" (Plastic Laminate)* [Ref: PDF Pg 20].

## 4. Risk Detection (Specialty Items)
The system must keyword-search for high-risk terms found in notes:
- "Radius" or "Circular" (Found on Sheet A3.0 regarding Bar Top) -> **Flag: 1.5x Labor Multiplier**.
- "Match Existing" (Found on Sheet A2.1) -> **Flag: Field Verification Required**.