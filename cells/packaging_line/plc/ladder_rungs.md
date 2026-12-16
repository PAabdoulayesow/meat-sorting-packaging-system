# Ladder rungs (to draw in CCW / Studio 5000 / Machine Expert / TIA LAD)

Permissives and the seal-in below are the **classic ladder version** (useful for manual/jog mode and to show ladder skills). In automatic mode the line is driven by `FB_PackML_Line` (doc 13); Rung 0 then feeds its `xFault` input.
Maintenance troubleshoots in ladder, so keep permissives visible as rungs on every platform.
Notation: `XIC` = examine if closed (NO contact), `XIO` = examine if open (NC contact), `OTE` = output, `OTL/OTU` = latch/unlatch.

```
Rung 0  Permissive
|--[XIC I_EStopOK]--[XIC I_StopPB]--[XIC I_VFD_Ready]--[XIO I_VFD_Fault]--[XIO MD_LineStop]--[XIO VFD_NoFeedback]--( Permissive )--|

Rung 1  Start / stop seal-in
|--+--[XIC I_StartPB]--+--[XIC Permissive]--[XIO SCADA_Stop]--------------------( RunLatch )--|
|  +--[XIC SCADA_Start]-+                                                                        |
|  +--[XIC RunLatch]----+                                                                        |

Rung 2  Drive run
|--[XIC RunLatch]--------------------------------------------------------------( O_VFD_Run )--|

Rung 3  Run feedback supervision
|--[XIC O_VFD_Run]--[XIO I_VFD_Running]--------------------------[TON T_VFDfb 3.0 s]---------|
|--[XIC T_VFDfb.DN]------------------------------------------------------( OTL VFD_NoFeedback )--|
|--[XIC Fault_Reset]-----------------------------------------------------( OTU VFD_NoFeedback )--|

Rung 4  Stack light
|--[XIC LineFaulted]-----------------------------------------------------------( O_Beacon_Red )--|
|--[XIC RunLatch]--[XIO LineFaulted]-------------------------------------------( O_Beacon_Green )--|
```

In CCW the same rungs use `DIRECT_CONTACT` / `REVERSE_CONTACT` / `DIRECT_COIL` and a `TON` block.
Screenshot each rung in online mode (green = energised) into `media/ladder_*.png`.
