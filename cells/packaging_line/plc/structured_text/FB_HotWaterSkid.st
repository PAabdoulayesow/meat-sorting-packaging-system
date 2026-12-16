(* =====================================================================
   FB_HotWaterSkid  -  P&ID-002: TIC-201 PID loop, LIC-203 fill, trips
   Implements control narrative section 3 and the C&E rows 6-9.
   On Studio 5000 use the PIDE instruction instead of the PI below;
   on CCW use the IPIDController block; on TIA use PID_Compact.
   Analog scaling: 4-20 mA raw counts already scaled to engineering units.
   ===================================================================== *)
FUNCTION_BLOCK FB_HotWaterSkid
VAR_INPUT
    xEnable      : BOOL;          (* skid start from HMI *)
    rTT201       : REAL;          (* °C, TT-201 control sensor *)
    rTT202       : REAL;          (* °C, TSHH-202 independent sensor *)
    rLT203       : REAL;          (* %, tank level *)
    xTT201Bad    : BOOL;          (* <3.8 mA or >20.5 mA (NAMUR NE43) *)
    xPumpRunning : BOOL;
    xReset       : BOOL;          (* trip reset from HMI, after cause cleared *)
    rSP          : REAL := 82.0;  (* °C *)
    rKp          : REAL := 2.0;   (* %/°C *)
    rTi          : REAL := 120.0; (* s *)
    rCycle       : REAL := 0.1;   (* s, task period *)
END_VAR
VAR_OUTPUT
    rTV201       : REAL;          (* % open, 4-20 mA output, fail-closed valve *)
    xXV202_Open  : BOOL;          (* steam shutdown valve, de-energise to close *)
    xLV203_Open  : BOOL;          (* cold water fill *)
    xP201_Run    : BOOL;
    xTripHH      : BOOL;          (* latched *)
    xTripLL      : BOOL;          (* latched *)
    xAlarmDev    : BOOL;          (* |PV-SP| > 5 °C for 5 min *)
END_VAR
VAR
    rErr, rInt   : REAL;
    tonDev       : TON;
    tonPumpFb    : TON;
END_VAR

(* ---- shutdown keys (latched until reset with cause gone) ---- *)
IF rTT202 >= 95.0 THEN xTripHH := TRUE; END_IF;
IF rLT203 <= 10.0 THEN xTripLL := TRUE; END_IF;
IF xReset AND rTT202 < 90.0 AND rLT203 > 20.0 THEN
    xTripHH := FALSE;
    xTripLL := FALSE;
END_IF;

(* ---- level control, on/off with hysteresis 60-80 % ---- *)
IF rLT203 < 60.0 THEN xLV203_Open := TRUE;
ELSIF rLT203 > 80.0 THEN xLV203_Open := FALSE;
END_IF;

(* ---- pump ---- *)
xP201_Run := xEnable AND NOT xTripLL;
tonPumpFb(IN := xP201_Run AND NOT xPumpRunning, PT := T#5S);

(* ---- temperature PI with anti-windup ---- *)
xXV202_Open := xEnable AND NOT xTripHH AND NOT xTripLL AND NOT xTT201Bad;
IF xXV202_Open THEN
    rErr := rSP - rTT201;
    rInt := rInt + rKp * rErr * rCycle / rTi;
    IF rInt > 100.0 THEN rInt := 100.0; ELSIF rInt < 0.0 THEN rInt := 0.0; END_IF;
    rTV201 := rKp * rErr + rInt;
    IF rTV201 > 100.0 THEN rTV201 := 100.0; ELSIF rTV201 < 0.0 THEN rTV201 := 0.0; END_IF;
ELSE
    rTV201 := 0.0;           (* valve to fail position, integrator reset *)
    rInt := 0.0;
END_IF;

(* ---- deviation alarm: water not hot enough = sterilizers not effective (HACCP) ---- *)
tonDev(IN := xEnable AND ABS(rTT201 - rSP) > 5.0, PT := T#5M);
xAlarmDev := tonDev.Q;
END_FUNCTION_BLOCK
