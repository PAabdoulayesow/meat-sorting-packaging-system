(* =====================================================================
   FB_Checkweigher  -  IEC 61131-3 Structured Text
   Stability check + classification (FIXED or CATCH weight).
   Mirrors line_sim/model.py  (classify + StabilityFilter).

   Platform notes (see docs/02-plc-platforms.md):
   - CODESYS / Schneider Machine Expert / Omron Sysmac: paste as-is.
   - Rockwell CCW (Micro850): create a User-Defined Function Block in ST,
     declare the VAR blocks below in the variables grid, paste the body.
   - Rockwell Studio 5000: Add-On Instruction in ST, same body.
   - Siemens TIA Portal: SCL function block, prefix locals with # if needed.
   Units: grams (DINT), result codes match register_map.py
   ===================================================================== *)
FUNCTION_BLOCK FB_Checkweigher
VAR_INPUT
    xNewSample   : BOOL;   (* pulse each time the scale indicator sends a reading *)
    diGross_g    : DINT;   (* gross weight from indicator (Modbus/EtherNet/IP/analog) *)
    xBoxOnBelt   : BOOL;   (* photo-eye: box fully on the weigh section *)
    iMode        : INT;    (* 1 = FIXED, 2 = CATCH *)
    diTare_g     : DINT;
    diNominal_g  : DINT;
    diTol_g      : DINT;
    diMin_g      : DINT;
    diMax_g      : DINT;
    diBand_g     : DINT := 20;
    iSamples     : INT  := 5;
END_VAR
VAR_OUTPUT
    xDone        : BOOL;   (* one-scan pulse when a decision is made *)
    iResult      : INT;    (* 1 ACCEPT, 2 UNDER, 3 OVER, 4 UNSTABLE *)
    diNet_g      : DINT;
    xStable      : BOOL;
END_VAR
VAR
    aWin         : ARRAY[1..10] OF DINT;
    iCount       : INT;
    i            : INT;
    diMinW, diMaxW : DINT;
    xBoxPrev     : BOOL;
END_VAR

xDone := FALSE;

(* new box arrives: clear the window *)
IF xBoxOnBelt AND NOT xBoxPrev THEN
    iCount := 0;
    xStable := FALSE;
END_IF;

(* collect samples while the box is on the weigh section *)
IF xBoxOnBelt AND xNewSample THEN
    IF iCount < iSamples THEN
        iCount := iCount + 1;
    ELSE
        FOR i := 1 TO iSamples - 1 DO
            aWin[i] := aWin[i + 1];
        END_FOR;
    END_IF;
    aWin[iCount] := diGross_g;

    IF iCount = iSamples THEN
        diMinW := aWin[1];
        diMaxW := aWin[1];
        FOR i := 2 TO iSamples DO
            IF aWin[i] < diMinW THEN diMinW := aWin[i]; END_IF;
            IF aWin[i] > diMaxW THEN diMaxW := aWin[i]; END_IF;
        END_FOR;
        xStable := (diMaxW - diMinW) <= diBand_g;
    END_IF;
END_IF;

(* decision when the box leaves the weigh section *)
IF xBoxPrev AND NOT xBoxOnBelt THEN
    diNet_g := aWin[iCount] - diTare_g;
    IF NOT xStable THEN
        iResult := 4;
    ELSIF iMode = 1 THEN
        IF diNet_g < diNominal_g - diTol_g THEN iResult := 2; ELSE iResult := 1; END_IF;
    ELSIF diNet_g < diMin_g THEN
        iResult := 2;
    ELSIF diNet_g > diMax_g THEN
        iResult := 3;
    ELSE
        iResult := 1;
    END_IF;
    xDone := TRUE;
END_IF;

xBoxPrev := xBoxOnBelt;
END_FUNCTION_BLOCK
