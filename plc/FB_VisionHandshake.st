(* =====================================================================
   FB_VisionHandshake  -  PLC <-> camera handshake (FAB-VIS-01, PK1-VIS-01)
   Typical EtherNet/IP (or Profinet) smart-camera / vision PC interface:
     PLC -> camera : Trigger, PieceID
     camera -> PLC : Ready, Busy, ResultValid, Pass, ResultCode, Value1/2 (area, marbling)
   Rules: trigger only when Ready; result accepted only when ResultValid AND same PieceID;
   timeout -> result = "no measurement" -> product goes to manual lane (never guessed).
   ===================================================================== *)
FUNCTION_BLOCK FB_VisionHandshake
VAR_INPUT
    xPartAtCamera : BOOL;        (* photo-eye at camera *)
    diPieceID     : DINT;        (* from tracking *)
    xCamReady     : BOOL;
    xCamBusy      : BOOL;
    xResultValid  : BOOL;
    diResultID    : DINT;        (* camera echoes the PieceID *)
    xCamPass      : BOOL;
    iCamCode      : INT;         (* grade code or reject reason *)
    tTimeout      : TIME := T#500MS;
END_VAR
VAR_OUTPUT
    xTrigger      : BOOL;
    xDone         : BOOL;        (* one-scan pulse *)
    xPass         : BOOL;
    iCode         : INT;         (* 0..n from camera, -1 = timeout / mismatch *)
    diTimeouts    : DINT;
END_VAR
VAR
    rtPart        : R_TRIG;
    iStep         : INT;
    tonWait       : TON;
END_VAR

xDone := FALSE;
rtPart(CLK := xPartAtCamera);

CASE iStep OF
0:  IF rtPart.Q THEN
        IF xCamReady THEN xTrigger := TRUE; iStep := 1;
        ELSE xDone := TRUE; xPass := FALSE; iCode := -1; diTimeouts := diTimeouts + 1;
        END_IF;
    END_IF;
1:  IF xCamBusy OR xResultValid THEN xTrigger := FALSE; iStep := 2;
    ELSIF tonWait.Q THEN                       (* camera never acknowledged the trigger *)
        xPass := FALSE; iCode := -1; xDone := TRUE; diTimeouts := diTimeouts + 1; iStep := 0;
    END_IF;
2:  IF xResultValid AND diResultID = diPieceID THEN
        xPass := xCamPass; iCode := iCamCode; xDone := TRUE; iStep := 0;
    ELSIF tonWait.Q OR (xResultValid AND diResultID <> diPieceID) THEN
        xPass := FALSE; iCode := -1; xDone := TRUE; diTimeouts := diTimeouts + 1; iStep := 0;
    END_IF;
END_CASE;

tonWait(IN := iStep <> 0, PT := tTimeout);
IF iStep = 0 THEN xTrigger := FALSE; END_IF;
END_FUNCTION_BLOCK
