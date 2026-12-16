# Ladder listing - Studio 5000 neutral text / Listing ladder - texte neutre Studio 5000

Program `P01_PackagingLine` - same content as `P01_PackagingLine.L5X`. `XIC` = normally open contact, `XIO` = normally closed contact, `OTE` = coil, `OTL/OTU` = latch/unlatch, `[a,b]` = parallel branch.

## MainRoutine

_Calls all routines_

| Rung | Comment | Logic |
|---|---|---|
| 0 | Main routine: call each machine routine every scan / Appel de chaque routine machine | `JSR(R01_RunControl,0);` |
| 1 |  | `JSR(R02_Checkweigher,0);` |
| 2 |  | `JSR(R03_Reject_CCP,0);` |
| 3 |  | `JSR(R04_Sorter,0);` |
| 4 |  | `JSR(R05_ComboDumper,0);` |
| 5 |  | `JSR(R06_VisionHandshake,0);` |
| 6 |  | `JSR(R07_Alarms,0);` |

## R01_RunControl

_Permissives, start/stop seal-in, VFD run and feedback, stack lights (ladder)_

| Rung | Comment | Logic |
|---|---|---|
| 0 | Permissive: E-stop OK, stop PB not pressed, air OK, VFD ready and not faulted, no CCP line stop, no feedback fault | `XIC(I_EStop_OK)XIC(I_Stop_PB)XIC(I_Air_Pressure_OK)XIC(I_VFD_Ready)XIO(I_VFD_Fault)XIO(MD_LineStop)XIO(VFD_NoFeedback)OTE(Permissive);` |
| 1 | Start/stop seal-in from local push-button or HMI | `[XIC(I_Start_PB),XIC(SCADA_Start),XIC(RunLatch)]XIC(Permissive)XIO(SCADA_Stop)OTE(RunLatch);` |
| 2 | Conveyor VFD run command | `XIC(RunLatch)OTE(O_Conveyor_VFD_Run);` |
| 3 | Run feedback supervision: VFD commanded but no running feedback for 3 s | `XIC(O_Conveyor_VFD_Run)XIO(I_VFD_Running)TON(T_VFD_Feedback,3000,0);` |
| 4 |  | `XIC(T_VFD_Feedback.DN)OTL(VFD_NoFeedback);` |
| 5 | Reset feedback fault from HMI | `XIC(Fault_Reset)OTU(VFD_NoFeedback);` |
| 6 | Stack light red = fault | `XIC(LineFaulted)OTE(O_Beacon_Red);` |
| 7 | Stack light green = running, no fault | `XIC(RunLatch)XIO(LineFaulted)OTE(O_Beacon_Green);` |
| 8 | Stack light amber = stopped, ready | `XIO(RunLatch)XIO(LineFaulted)OTE(O_Beacon_Amber);` |

## R03_Reject_CCP

_Metal detection HACCP CCP, fail-safe reject confirmation, reject pusher (ladder)_

| Rung | Comment | Logic |
|---|---|---|
| 0 | HACCP CCP - metal detection. Detection: count and start tracking the contaminated box | `XIC(I_MD_Detect)ONS(MD_Detect_ONS)OTL(MD_Reject_Pending)ADD(MD_Detect_Count,1,MD_Detect_Count);` |
| 1 | Travel time detector -> reject pusher (set to line speed) | `XIC(MD_Reject_Pending)TON(T_MD_Travel,800,0);` |
| 2 | Box at pusher: fire, then wait for confirmation in the locked reject bin | `XIC(T_MD_Travel.DN)OTL(MD_Fire)OTU(MD_Reject_Pending)OTL(MD_Confirm_Wait);` |
| 3 | Pusher pulse 300 ms | `XIC(MD_Fire)TON(T_MD_Pulse,300,0);` |
| 4 |  | `XIC(T_MD_Pulse.DN)OTU(MD_Fire);` |
| 5 | Weight reject pulse (request from checkweigher ST routine) | `XIC(CW_Reject_Request)TON(T_CW_Pulse,300,0);` |
| 6 |  | `XIC(T_CW_Pulse.DN)OTU(CW_Reject_Request);` |
| 7 | Reject pusher solenoid: metal reject OR weight reject | `[XIC(MD_Fire),XIC(CW_Reject_Request)]OTE(O_Reject_Pusher);` |
| 8 | Confirmation window 1.5 s | `XIC(MD_Confirm_Wait)TON(T_MD_Confirm,1500,0);` |
| 9 | Reject confirmed in bin | `XIC(MD_Confirm_Wait)XIC(I_Reject_Bin_Confirm)OTU(MD_Confirm_Wait)ADD(MD_Reject_Confirmed,1,MD_Reject_Confirmed);` |
| 10 | FAIL-SAFE: reject NOT confirmed -> latch line stop (product may have passed) | `XIC(T_MD_Confirm.DN)OTL(MD_LineStop)OTU(MD_Confirm_Wait);` |
| 11 | FAIL-SAFE: metal detector fault -> latch line stop | `XIO(I_MD_Healthy)OTL(MD_LineStop);` |
| 12 | Reset only when detector healthy and no reject pending (QA must check product first) | `XIC(Fault_Reset)XIC(I_MD_Healthy)XIO(MD_Confirm_Wait)XIO(MD_Reject_Pending)OTU(MD_LineStop);` |

## R05_ComboDumper

_Hydraulic combo dumper sequence with interlocks and watchdog (ladder)_

| Rung | Comment | Logic |
|---|---|---|
| 0 | Hydraulic combo dumper permissive: guard closed, HPU running, E-stop OK, no fault | `XIC(I_DMP_Guard_Closed)XIC(I_HPU_Running)XIC(I_EStop_OK)XIO(DMP_Fault)OTE(DMP_Permit);` |
| 1 | Step 0 -> 10: start when combo present and grinder hopper ready | `XIC(DMP_Permit)EQU(DMP_Step,0)XIC(I_Combo_Present)XIC(I_Hopper_Ready)XIC(I_DMP_Start_PB)MOV(10,DMP_Step);` |
| 2 | Clamp held closed during steps 10 to 40 | `LIM(10,DMP_Step,40)OTE(O_DMP_Clamp_Sol);` |
| 3 | Step 10 -> 20: clamp confirmed | `EQU(DMP_Step,10)XIC(I_DMP_Clamped)MOV(20,DMP_Step);` |
| 4 | Step 20: raise | `EQU(DMP_Step,20)XIC(DMP_Permit)OTE(O_DMP_Raise_Sol);` |
| 5 | Step 20 -> 30: fully raised | `EQU(DMP_Step,20)XIC(I_DMP_Up_LS)MOV(30,DMP_Step);` |
| 6 | Step 30: tip dwell 4 s | `EQU(DMP_Step,30)TON(T_DMP_Dwell,4000,0);` |
| 7 |  | `EQU(DMP_Step,30)XIC(T_DMP_Dwell.DN)MOV(40,DMP_Step);` |
| 8 | Step 40: lower | `EQU(DMP_Step,40)XIC(DMP_Permit)OTE(O_DMP_Lower_Sol);` |
| 9 | Step 40 -> 50: fully lowered | `EQU(DMP_Step,40)XIC(I_DMP_Down_LS)MOV(50,DMP_Step);` |
| 10 | Step 50: unclamp delay, then cycle complete | `EQU(DMP_Step,50)TON(T_DMP_Unclamp,1000,0);` |
| 11 |  | `EQU(DMP_Step,50)XIC(T_DMP_Unclamp.DN)MOV(0,DMP_Step)ADD(DMP_Cycle_Count,1,DMP_Cycle_Count);` |
| 12 | Step watchdog: detect step change | `NEQ(DMP_Step,DMP_Step_Prev)OTE(DMP_Step_Changed);` |
| 13 | Step watchdog: same step longer than 15 s (stuck valve, limit switch, low pressure) | `NEQ(DMP_Step,0)XIO(DMP_Step_Changed)TON(T_DMP_Watchdog,15000,0);` |
| 14 |  | `MOV(DMP_Step,DMP_Step_Prev);` |
| 15 |  | `XIC(T_DMP_Watchdog.DN)OTL(DMP_Fault);` |
| 16 | Guard opened during cycle -> fault (all valves de-energised, load held by valves) | `NEQ(DMP_Step,0)XIO(I_DMP_Guard_Closed)OTL(DMP_Fault);` |
| 17 | Reset at bottom: back to idle (unclamps) | `XIC(Fault_Reset)XIC(I_DMP_Down_LS)XIC(I_DMP_Guard_Closed)OTU(DMP_Fault)MOV(0,DMP_Step);` |
| 18 | Reset when not at bottom: recover by lowering first (step 40) | `XIC(Fault_Reset)XIO(I_DMP_Down_LS)XIC(I_DMP_Guard_Closed)XIC(I_HPU_Running)OTU(DMP_Fault)MOV(40,DMP_Step);` |

## R07_Alarms

_Alarm summary, Alarm_Word for HMI/SCADA, horn (ladder)_

| Rung | Comment | Logic |
|---|---|---|
| 0 | Line fault summary | `[XIO(I_EStop_OK),XIC(MD_LineStop),XIC(VFD_NoFeedback),XIC(I_VFD_Fault),XIC(DMP_Fault),XIO(I_Air_Pressure_OK)]OTE(LineFaulted);` |
| 1 | Alarm_Word bit 0: E-stop | `XIO(I_EStop_OK)OTE(Alarm_Word.0);` |
| 2 | Alarm_Word bit 1: metal detection CCP line stop | `XIC(MD_LineStop)OTE(Alarm_Word.1);` |
| 3 | Alarm_Word bit 2: VFD fault | `XIC(I_VFD_Fault)OTE(Alarm_Word.2);` |
| 4 | Alarm_Word bit 3: VFD no run feedback | `XIC(VFD_NoFeedback)OTE(Alarm_Word.3);` |
| 5 | Alarm_Word bit 4: combo dumper fault | `XIC(DMP_Fault)OTE(Alarm_Word.4);` |
| 6 | Alarm_Word bit 5: low air pressure | `XIO(I_Air_Pressure_OK)OTE(Alarm_Word.5);` |
| 7 | Alarm_Word bit 6: vision no-read (warning) | `XIC(I_Cut_At_Camera)XIO(I_Cam_Ready)OTE(Alarm_Word.6);` |
| 8 | Horn until acknowledged; acknowledge clears when fault clears | `XIC(LineFaulted)XIO(Alarm_Ack)OTE(O_Horn);` |
| 9 |  | `XIO(LineFaulted)OTU(Alarm_Ack);` |
