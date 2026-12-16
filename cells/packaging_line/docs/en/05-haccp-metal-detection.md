# 05 — Metal detection as a HACCP Critical Control Point

## 1. Why it matters
Under the CFIA Safe Food for Canadians Regulations, a plant must control physical hazards. Metal from equipment wear (knife tips, screens, bearings, wire) is controlled at the metal detector: it is a **Critical Control Point (CCP)**. The automation must make it impossible for a detected pack to reach the customer silently.

## 2. Control-system requirements implemented
| # | Requirement | Implementation |
|---|---|---|
| R1 | Every detected pack is rejected | Encoder-tracked FIFO, reject fires at measured distance |
| R2 | A reject that does not happen stops the line | Confirm photo-eye within a pulse window, otherwise latched fault |
| R3 | Detector failure stops the line | NC healthy signal (wire break = fault) |
| R4 | Reject cannot work without air | Air pressure switch in permissives |
| R5 | Rejected product cannot be put back | Locked reject bin; bin-full sensor stops the line |
| R6 | Only authorised people restart after a CCP fault | Keyed reset (QA / maintenance) |
| R7 | Records exist | Every reject and fault logged with timestamp in the historian |
| R8 | Periodic verification | Test with Fe, non-Fe and stainless test pieces at the frequency of the HACCP plan; result recorded (`md_verification` table) |

## 3. Verification test procedure (per HACCP plan)
1. Pass the ferrous test piece **in a pack**, in the least sensitive position (centre of the aperture).
2. Confirm: detected → rejected → confirmed in bin.
3. Repeat for non-ferrous and stainless steel.
4. Record time, operator, test-piece sizes, result.
5. **If any test fails**: stop the line, hold all product since the last good test, notify QA, record the corrective action.

## 4. Deviation handling example
> 09:40 test OK — 10:40 stainless test FAILED.
> Corrective action: all product packed 09:40–10:40 on hold and re-inspected through a verified detector; detector re-learned for the product; root cause recorded (product effect changed after recipe switch).
