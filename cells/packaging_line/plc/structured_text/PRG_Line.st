(* =====================================================================
   PRG_Line  -  main program: line sequence, permissives, SCADA interface
   I/O names follow docs/03-io-list.md. SCADA registers follow
   line_sim/register_map.py (Modbus TCP) or the EtherNet/IP tag table.
   ===================================================================== *)
PROGRAM PRG_Line
VAR
    (* field inputs *)
    I_EStopOK        : BOOL;   (* safety relay status, NC chain healthy *)
    I_StartPB        : BOOL;
    I_StopPB         : BOOL;   (* NC push button: FALSE = stop pressed *)
    I_DriveFault     : ARRAY[0..3] OF BOOL;  (* 0 labeller, 1 MD conv, 2 CW belt, 3 infeed *)
    I_DriveRunning   : ARRAY[0..3] OF BOOL;  (* run feedback *)
    I_PalletizerFull : BOOL;
    I_PE_WeighIn     : BOOL;
    I_Encoder        : BOOL;
    I_MD_Detect      : BOOL;
    I_MD_Healthy     : BOOL;
    I_AirOK          : BOOL;
    I_RejConfirm_MD  : BOOL;
    I_RejConfirm_W   : BOOL;
    I_BinFull        : BOOL;
    I_KeyReset       : BOOL;
    (* data from scale indicator *)
    diScaleGross_g   : DINT;
    xScaleNewSample  : BOOL;
    (* field outputs *)
    O_DriveRun       : ARRAY[0..3] OF BOOL;
    O_RejectMD       : BOOL;
    O_RejectWeight   : BOOL;
    O_Beacon_Red     : BOOL;
    O_Beacon_Amber   : BOOL;
    O_Beacon_Green   : BOOL;
    O_PrintTrigger   : BOOL;   (* to label printer applicator *)
    (* SCADA interface *)
    wCmd             : WORD;   (* HR20: bit0 start,1 stop,2 reset,3 hold,4 unhold,5 abort,6 clear *)
    iPackMLState     : INT;    (* HR13 *)
    iSeqStep         : INT;    (* HR14 *)
    iRecipeSelect    : INT;    (* HR21 *)
    uHeartbeat       : UINT;   (* HR0 *)
    iLineState       : INT;    (* HR1: 0 stopped, 1 running, 2 faulted *)
    wAlarms          : WORD;   (* HR2 *)
    diCntAccept, diCntRejW : DINT;
    (* recipe parameters (loaded from recipe table) *)
    iMode : INT := 2;  diTare : DINT := 850;  diNom : DINT;  diTol : DINT;
    diMin : DINT := 18000;  diMax : DINT := 32000;
    (* internals *)
    fbCW             : FB_Checkweigher;
    fbMD             : FB_MetalDetectReject;
    fbSeq            : FB_PackML_Line;
    iCmd             : INT;
    xFault           : BOOL;
    rtStartPB        : R_TRIG;
    iUnstableStreak  : INT;
    tpRejW           : TP;
    tpPrint          : TP;
END_VAR

uHeartbeat := uHeartbeat + 1;

(* ---- HMI/SCADA command word -> PackML command (priority: abort, stop first) ---- *)
rtStartPB(CLK := I_StartPB);
iCmd := 0;
IF wCmd.5 THEN iCmd := 8;
ELSIF wCmd.1 OR NOT I_StopPB THEN iCmd := 3;
ELSIF wCmd.3 THEN iCmd := 4;
ELSIF wCmd.4 THEN iCmd := 5;
ELSIF wCmd.6 OR I_KeyReset THEN iCmd := 9;
ELSIF wCmd.2 THEN iCmd := 1;
ELSIF wCmd.0 OR rtStartPB.Q THEN iCmd := 2;
END_IF;

(* ---- abort conditions ---- *)
xFault := NOT I_EStopOK OR fbMD.xLineStop
          OR I_DriveFault[0] OR I_DriveFault[1] OR I_DriveFault[2] OR I_DriveFault[3];

(* ---- command-driven sequence ---- *)
fbSeq(iCmd := iCmd, xFault := xFault, axFeedback := I_DriveRunning, xBlocked := I_PalletizerFull);
O_DriveRun := fbSeq.axRun;
iPackMLState := fbSeq.iState;
iSeqStep := fbSeq.iStep;

(* ---- checkweigher ---- *)
fbCW(xNewSample := xScaleNewSample, diGross_g := diScaleGross_g, xBoxOnBelt := I_PE_WeighIn,
     iMode := iMode, diTare_g := diTare, diNominal_g := diNom, diTol_g := diTol,
     diMin_g := diMin, diMax_g := diMax);
IF fbCW.xDone THEN
    IF fbCW.iResult = 1 THEN
        diCntAccept := diCntAccept + 1;
    ELSE
        diCntRejW := diCntRejW + 1;
    END_IF;
    IF fbCW.iResult = 4 THEN iUnstableStreak := iUnstableStreak + 1; ELSE iUnstableStreak := 0; END_IF;
END_IF;
tpRejW(IN := fbCW.xDone AND fbCW.iResult <> 1, PT := T#300MS);
O_RejectWeight := tpRejW.Q;
tpPrint(IN := fbCW.xDone AND fbCW.iResult = 1, PT := T#200MS);
O_PrintTrigger := tpPrint.Q;   (* label data (GS1-128) sent to printer over Ethernet *)

(* ---- metal detector CCP ---- *)
fbMD(xEncoderPulse := I_Encoder, xDetect := I_MD_Detect, xMD_Healthy := I_MD_Healthy,
     xAirOK := I_AirOK, xRejectConfirm := I_RejConfirm_MD, xBinFull := I_BinFull,
     xKeyReset := I_KeyReset OR wCmd.6);
O_RejectMD := fbMD.xFireReject;

(* ---- alarm word for SCADA (bit map = register_map.ALARM_BITS) ---- *)
wAlarms := 0;
wAlarms.0 := fbMD.iFaultCode = 1;
wAlarms.1 := fbMD.iFaultCode = 3;
wAlarms.2 := iUnstableStreak >= 3;
wAlarms.3 := I_BinFull;
wAlarms.4 := NOT I_EStopOK;
wAlarms.6 := fbSeq.iState = 5;
wAlarms.7 := fbSeq.iState = 9 AND fbSeq.iAbortCode >= 2;

(* ---- state + stack light ---- *)
IF fbSeq.iState = 8 OR fbSeq.iState = 9 THEN
    iLineState := 2;
ELSIF fbSeq.iState = 6 OR fbSeq.iState = 5 THEN
    iLineState := 1;
ELSE
    iLineState := 0;
END_IF;
O_Beacon_Red := iLineState = 2;
O_Beacon_Amber := wAlarms <> 0 AND iLineState <> 2;
O_Beacon_Green := iLineState = 1;

wCmd := 0;   (* SCADA commands are one-shot *)
END_PROGRAM
