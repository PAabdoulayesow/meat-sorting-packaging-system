(* =====================================================================
   FB_ComboDumper  -  TRM-DMP-01 hydraulic combo bin dumper
   Target: Omron NX1P2 (TRM-PLC-01), Sysmac Studio, ST function block.
   Mirrors plant_sim/dumper.py. Hydraulic circuit: repo 2, drawing HYD-201.
   Valves: Y1 clamp close, Y2 clamp open, Y3 lift up, Y4 lift down
   (4/3 closed-centre, spring centred; counterbalance valve on the lift cylinder
   holds the load when all solenoids are off).
   Steps: 0 idle, 1 clamp, 2 raise, 3 dump, 4 lower, 5 unclamp, 9 stopped
   ===================================================================== *)
FUNCTION_BLOCK FB_ComboDumper
VAR_INPUT
    Start        : BOOL;
    Reset        : BOOL;
    GuardClosed  : BOOL;     (* from safety relay status *)
    BinPresent   : BOOL;
    HpuRunning   : BOOL;
    SystemBar    : REAL;     (* PT-211, HPU outlet *)
    ClampBar     : REAL;     (* PT-212, clamp line *)
    LsDown       : BOOL;
    LsUp         : BOOL;
END_VAR
VAR_OUTPUT
    Y1_ClampClose : BOOL;
    Y2_ClampOpen  : BOOL;
    Y3_LiftUp     : BOOL;
    Y4_LiftDown   : BOOL;
    Step          : INT;
    FaultCode     : INT;     (* 1 guard, 2 HPU/pressure, 3 clamp pressure, 4 timeout *)
END_VAR
VAR
    StepTimer    : TON;
    DumpTimer    : TON;
    Moving       : BOOL;
    PrevStep     : INT;
END_VAR

Y1_ClampClose := FALSE; Y2_ClampOpen := FALSE; Y3_LiftUp := FALSE; Y4_LiftDown := FALSE;
Moving := (Step >= 1) AND (Step <= 5);

(* ---- interlocks during motion -> stop, valves centre, load held ---- *)
IF Moving THEN
    IF NOT GuardClosed THEN FaultCode := 1; Step := 9;
    ELSIF NOT HpuRunning OR SystemBar < 100.0 THEN FaultCode := 2; Step := 9;
    ELSIF (Step >= 2 AND Step <= 4) AND ClampBar < 80.0 THEN FaultCode := 3; Step := 9;
    ELSIF StepTimer.Q THEN FaultCode := 4; Step := 9;
    END_IF;
END_IF;

StepTimer(IN := (Step = PrevStep) AND Moving, PT := T#15S);
PrevStep := Step;

CASE Step OF
0:  IF Start AND GuardClosed AND BinPresent AND HpuRunning AND LsDown AND SystemBar >= 100.0 THEN
        Step := 1;
    END_IF;
1:  Y1_ClampClose := TRUE;
    IF ClampBar >= 80.0 THEN Step := 2; END_IF;
2:  Y1_ClampClose := TRUE; Y3_LiftUp := TRUE;
    IF LsUp THEN Step := 3; END_IF;
3:  Y1_ClampClose := TRUE;
    DumpTimer(IN := TRUE, PT := T#3S);
    IF DumpTimer.Q THEN DumpTimer(IN := FALSE); Step := 4; END_IF;
4:  Y1_ClampClose := TRUE; Y4_LiftDown := TRUE;
    IF LsDown THEN Step := 5; END_IF;
5:  Y2_ClampOpen := TRUE;
    IF ClampBar < 5.0 THEN Step := 0; END_IF;
9:  IF Reset AND GuardClosed AND HpuRunning THEN
        FaultCode := 0;
        IF LsDown THEN Step := 0; ELSE Step := 4; END_IF;   (* lower the bin first *)
    END_IF;
END_CASE;
END_FUNCTION_BLOCK
