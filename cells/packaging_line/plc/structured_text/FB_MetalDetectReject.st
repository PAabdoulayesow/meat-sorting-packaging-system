(* =====================================================================
   FB_MetalDetectReject  -  HACCP Critical Control Point logic
   Encoder-tracked reject + reject confirmation + fail-safe monitoring.
   Mirrors MetalDetectorReject in line_sim/model.py.

   Fail-safe design rules applied:
   - xMD_Healthy is wired NORMALLY CLOSED: broken wire / power loss = fault.
   - Reject actuator air pressure switch monitored (xAirOK).
   - If a fired reject is not confirmed inside the window -> line stop,
     latched fault, keyed reset by QA/maintenance only (xKeyReset).
   - FIFO holds up to 8 contaminated packs between detector and reject.
   ===================================================================== *)
FUNCTION_BLOCK FB_MetalDetectReject
VAR_INPUT
    xEncoderPulse  : BOOL;   (* conveyor encoder / prox on sprocket *)
    xDetect        : BOOL;   (* metal detector reject output *)
    xMD_Healthy    : BOOL;   (* NC healthy relay from detector *)
    xAirOK         : BOOL;   (* reject air pressure switch *)
    xRejectConfirm : BOOL;   (* photo-eye in the reject bin chute *)
    xBinFull       : BOOL;   (* bin full sensor *)
    xKeyReset      : BOOL;   (* key switch, QA/maintenance *)
    diDistance     : DINT := 400;  (* pulses detector -> reject *)
    diConfirmWin   : DINT := 150;  (* pulses allowed for confirmation *)
END_VAR
VAR_OUTPUT
    xFireReject    : BOOL;   (* to reject solenoid (one-shot, stretched by TP below) *)
    xLineStop      : BOOL;   (* to line permissive chain *)
    iFaultCode     : INT;    (* 0 ok, 1 MD unhealthy, 2 air low, 3 not confirmed, 4 bin full, 5 FIFO overflow *)
    diRejectCount  : DINT;
END_VAR
VAR
    diPos          : DINT;
    aDetPos        : ARRAY[1..8] OF DINT;
    iDetN          : INT;
    aFirePos       : ARRAY[1..8] OF DINT;
    iFireN         : INT;
    i              : INT;
    rtPulse        : R_TRIG;
    rtDetect       : R_TRIG;
    rtConfirm      : R_TRIG;
    tpSolenoid     : TP;
    xFireCmd       : BOOL;
END_VAR

rtPulse(CLK := xEncoderPulse);
rtDetect(CLK := xDetect);
rtConfirm(CLK := xRejectConfirm);
xFireCmd := FALSE;

(* ---- latched faults (fail-safe) ---- *)
IF iFaultCode = 0 THEN
    IF NOT xMD_Healthy THEN iFaultCode := 1;
    ELSIF NOT xAirOK THEN iFaultCode := 2;
    ELSIF xBinFull THEN iFaultCode := 4;
    END_IF;
END_IF;

IF iFaultCode = 0 THEN
    IF rtPulse.Q THEN diPos := diPos + 1; END_IF;

    (* record position of every detection *)
    IF rtDetect.Q THEN
        IF iDetN < 8 THEN
            iDetN := iDetN + 1;
            aDetPos[iDetN] := diPos;
        ELSE
            iFaultCode := 5;
        END_IF;
    END_IF;

    (* oldest contaminated pack reaches the reject device *)
    IF iDetN > 0 AND (diPos - aDetPos[1]) >= diDistance THEN
        FOR i := 1 TO 7 DO aDetPos[i] := aDetPos[i + 1]; END_FOR;
        iDetN := iDetN - 1;
        xFireCmd := TRUE;
        diRejectCount := diRejectCount + 1;
        IF iFireN < 8 THEN
            iFireN := iFireN + 1;
            aFirePos[iFireN] := diPos;
        END_IF;
    END_IF;

    (* confirmation *)
    IF rtConfirm.Q AND iFireN > 0 THEN
        FOR i := 1 TO 7 DO aFirePos[i] := aFirePos[i + 1]; END_FOR;
        iFireN := iFireN - 1;
    END_IF;
    IF iFireN > 0 AND (diPos - aFirePos[1]) > diConfirmWin THEN
        iFaultCode := 3;
    END_IF;
END_IF;

(* ---- keyed reset clears tracking: line must be emptied/checked before restart ---- *)
IF xKeyReset AND iFaultCode <> 0 AND xMD_Healthy AND xAirOK AND NOT xBinFull THEN
    iFaultCode := 0;
    iDetN := 0;
    iFireN := 0;
END_IF;

tpSolenoid(IN := xFireCmd, PT := T#300MS);
xFireReject := tpSolenoid.Q;
xLineStop := iFaultCode <> 0;
END_FUNCTION_BLOCK
