(* =====================================================================
   FB_Sorter  -  SRT-CV-01 box sortation (CompactLogix SRT-PLC-01, AOI in ST)
   Mirrors plant_sim/sortation.py.
   - SRT-SCN-01 (EtherNet/IP scanner) gives product code on each read.
   - Position tracking with the conveyor encoder (mm), FIFO of 16 boxes.
   - Pneumatic diverters SRT-DV-01..04: 5/2 single-solenoid valves, spring return
     (air loss = diverter retracts = box goes straight to the end lane).
   - Lane photo-eye must confirm the diversion, else MISSORT alarm.
   ===================================================================== *)
FUNCTION_BLOCK FB_Sorter
VAR_INPUT
    xEncPulse     : BOOL;               (* 1 pulse = 5 mm *)
    xReadValid    : BOOL;               (* scanner: new read available (one-shot) *)
    xNoRead       : BOOL;               (* scanner: trigger without decode *)
    iLaneFromRead : INT;                (* routing table result 1..4, 5 = end lane *)
    axLaneEye     : ARRAY[1..4] OF BOOL;
    xAirOK        : BOOL;
    rMmPerPulse   : REAL := 5.0;
    arDivPos      : ARRAY[1..4] OF REAL := [2000.0, 3500.0, 5000.0, 6500.0];
    rWindow       : REAL := 50.0;
    rConfirmMm    : REAL := 400.0;
END_VAR
VAR_OUTPUT
    axDiverter    : ARRAY[1..4] OF BOOL;
    xMissort      : BOOL;
    iMissortLane  : INT;
    diSorted      : DINT;
    diNoReads     : DINT;
    xFifoFull     : BOOL;
END_VAR
VAR
    arPos         : ARRAY[1..16] OF REAL;
    aiLane        : ARRAY[1..16] OF INT;
    axFired       : ARRAY[1..16] OF BOOL;
    arFiredAt     : ARRAY[1..16] OF REAL;
    iN            : INT;
    i, j, L       : INT;
    rtEnc         : R_TRIG;
    rtRead        : R_TRIG;
    atpDiv        : ARRAY[1..4] OF TP;
    axFire        : ARRAY[1..4] OF BOOL;
    xRemove       : BOOL;
END_VAR

rtEnc(CLK := xEncPulse);
rtRead(CLK := xReadValid OR xNoRead);
FOR L := 1 TO 4 DO axFire[L] := FALSE; END_FOR;

(* ---- new box at the scanner ---- *)
IF rtRead.Q THEN
    IF iN < 16 THEN
        iN := iN + 1;
        arPos[iN] := 0.0;
        axFired[iN] := FALSE;
        IF xNoRead THEN aiLane[iN] := 5; diNoReads := diNoReads + 1;
        ELSE aiLane[iN] := iLaneFromRead;
        END_IF;
    ELSE
        xFifoFull := TRUE;                  (* stop infeed: more boxes than tracking slots *)
    END_IF;
END_IF;

(* ---- tracking, firing, confirmation ---- *)
i := 1;
WHILE i <= iN DO
    IF rtEnc.Q THEN arPos[i] := arPos[i] + rMmPerPulse; END_IF;
    L := aiLane[i];
    xRemove := FALSE;
    IF L >= 1 AND L <= 4 AND NOT axFired[i] AND xAirOK
       AND ABS(arPos[i] - arDivPos[L]) <= rWindow THEN
        axFired[i] := TRUE;
        arFiredAt[i] := arPos[i];
        axFire[L] := TRUE;
    END_IF;
    IF axFired[i] AND axLaneEye[L] THEN
        diSorted := diSorted + 1; xRemove := TRUE;
    ELSIF axFired[i] AND (arPos[i] - arFiredAt[i]) > rConfirmMm THEN
        xMissort := TRUE; iMissortLane := L; xRemove := TRUE;
    ELSIF NOT axFired[i] AND arPos[i] > arDivPos[4] + 1000.0 THEN
        xRemove := TRUE;                     (* passed to end lane *)
    END_IF;
    IF xRemove THEN
        FOR j := i TO iN - 1 DO
            arPos[j] := arPos[j + 1]; aiLane[j] := aiLane[j + 1];
            axFired[j] := axFired[j + 1]; arFiredAt[j] := arFiredAt[j + 1];
        END_FOR;
        iN := iN - 1;
    ELSE
        i := i + 1;
    END_IF;
END_WHILE;

(* ---- diverter pulse 400 ms ---- *)
FOR L := 1 TO 4 DO
    atpDiv[L](IN := axFire[L], PT := T#400MS);
    axDiverter[L] := atpDiv[L].Q;
END_FOR;
END_FUNCTION_BLOCK
