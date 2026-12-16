(* =====================================================================
   FB_PackML_Line  -  command-driven line sequence (PackML / ISA-TR88.00.02)
   Mirrors line_sim/packml.py. One instance per line.

   Commands (iCmd): 1 Reset, 2 Start, 3 Stop, 4 Hold, 5 Unhold, 8 Abort, 9 Clear
   States  (iState): 1 Clearing, 2 Stopped, 3 Starting, 4 Idle, 5 Suspended,
                     6 Execute, 7 Stopping, 8 Aborting, 9 Aborted, 10 Holding,
                     11 Held, 12 Unholding, 15 Resetting
   Drives: index 0 labeller, 1 MD conveyor, 2 checkweigher belt, 3 infeed.
   Start downstream first, stop infeed first.
   ===================================================================== *)
FUNCTION_BLOCK FB_PackML_Line
VAR_INPUT
    iCmd        : INT;                    (* one-shot command from HMI/SCADA *)
    xFault      : BOOL;                   (* E-stop, MD CCP fault, drive fault *)
    axFeedback  : ARRAY[0..3] OF BOOL;    (* drive running feedback *)
    xBlocked    : BOOL;                   (* palletizer full *)
    tStepDelay  : TIME := T#1S;
    tFbTimeout  : TIME := T#3S;
    tEmptyLine  : TIME := T#5S;           (* time for the last box to leave the line *)
END_VAR
VAR_OUTPUT
    iState      : INT := 2;
    iStep       : INT;
    axRun       : ARRAY[0..3] OF BOOL;    (* run commands to the drives *)
    iAbortCode  : INT;                    (* 0 none, 1 fault, 2 operator, 10..13 feedback drive n *)
END_VAR
VAR
    tonState    : TON;                    (* time in current state/step *)
    xNewState   : BOOL;
    iNext       : INT;
    i           : INT;
END_VAR

(* ---- abort from any state ---- *)
IF xFault AND iState <> 8 AND iState <> 9 AND iState <> 1 THEN
    iNext := 8; iAbortCode := 1;
ELSIF iCmd = 8 AND iState <> 8 AND iState <> 9 THEN
    iNext := 8; iAbortCode := 2;
ELSE
    iNext := iState;
END_IF;

tonState(IN := NOT xNewState, PT := T#1H);
xNewState := FALSE;

IF iNext = iState THEN
    CASE iState OF
    8:  (* ABORTING: everything off at once *)
        FOR i := 0 TO 3 DO axRun[i] := FALSE; END_FOR;
        iNext := 9;
    9:  (* ABORTED *)
        IF iCmd = 9 AND NOT xFault THEN iNext := 1; END_IF;
    1:  (* CLEARING *)
        iAbortCode := 0; iNext := 2;
    2:  (* STOPPED *)
        IF iCmd = 1 THEN iNext := 15; END_IF;
    15: (* RESETTING: home pushers, zero scale *)
        IF tonState.ET >= tStepDelay THEN iNext := 4; END_IF;
    4:  (* IDLE *)
        IF iCmd = 2 THEN iNext := 3; ELSIF iCmd = 3 THEN iNext := 7; END_IF;
    3, 12: (* STARTING / UNHOLDING: drives one by one, downstream first *)
        IF iStep < 4 THEN
            axRun[iStep] := TRUE;
            IF axFeedback[iStep] AND tonState.ET >= tStepDelay THEN
                iStep := iStep + 1;
                xNewState := TRUE;                 (* restart step timer *)
            ELSIF tonState.ET >= tFbTimeout THEN
                iAbortCode := 10 + iStep;
                iNext := 8;
            END_IF;
        ELSE
            iNext := 6;
        END_IF;
    6:  (* EXECUTE *)
        IF iCmd = 3 THEN iNext := 7;
        ELSIF iCmd = 4 THEN iNext := 10;
        ELSIF xBlocked THEN axRun[3] := FALSE; iNext := 5;
        ELSIF NOT (axFeedback[0] AND axFeedback[1] AND axFeedback[2] AND axFeedback[3]) THEN
            iAbortCode := 3; iNext := 8;
        END_IF;
    5:  (* SUSPENDED: downstream blocked *)
        IF iCmd = 3 THEN iNext := 7;
        ELSIF NOT xBlocked THEN axRun[3] := TRUE; iNext := 6;
        END_IF;
    10: (* HOLDING: stop infeed, let line empty *)
        axRun[3] := FALSE;
        IF tonState.ET >= tEmptyLine THEN
            FOR i := 0 TO 3 DO axRun[i] := FALSE; END_FOR;
            iNext := 11;
        END_IF;
    11: (* HELD *)
        IF iCmd = 5 THEN iNext := 12; ELSIF iCmd = 3 THEN iNext := 7; END_IF;
    7:  (* STOPPING: infeed first, then the rest when empty *)
        axRun[3] := FALSE;
        IF tonState.ET >= tEmptyLine THEN
            FOR i := 0 TO 3 DO axRun[i] := FALSE; END_FOR;
            iNext := 2;
        END_IF;
    END_CASE;
END_IF;

IF iNext <> iState THEN
    iState := iNext;
    iStep := 0;
    xNewState := TRUE;                             (* resets tonState next scan *)
END_IF;
END_FUNCTION_BLOCK
