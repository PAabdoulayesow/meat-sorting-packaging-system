# Tag list / Liste des variables

All tags are program-scope in `P01_PackagingLine`. Field I/O tags (`I_`, `O_`) are BOOL/DINT/REAL so the program runs without hardware (Logix Emulate / Echo); on a real controller, convert them to alias tags of the module I/O (e.g. `Local:1:I.Pt00.Data`).

| Tag | Type | Description |
|---|---|---|
| `I_EStop_OK` | BOOL | E-stop safety relay healthy (1 = OK) |
| `I_Stop_PB` | BOOL | Stop push-button, NC contact (1 = not pressed) |
| `I_Start_PB` | BOOL | Start push-button, NO contact |
| `I_Air_Pressure_OK` | BOOL | Compressed air pressure switch (pneumatics) |
| `I_VFD_Ready` | BOOL | Conveyor VFD ready |
| `I_VFD_Fault` | BOOL | Conveyor VFD fault |
| `I_VFD_Running` | BOOL | Conveyor VFD running feedback |
| `I_Box_At_Scale` | BOOL | Photo-eye: box on checkweigher |
| `I_Scale_Stable` | BOOL | Checkweigher: weight stable |
| `I_Scale_Gross_g` | REAL | Checkweigher gross weight (g) |
| `I_MD_Detect` | BOOL | Metal detector: contaminant detected |
| `I_MD_Healthy` | BOOL | Metal detector healthy / no fault (fail-safe) |
| `I_Reject_Bin_Confirm` | BOOL | Photo-eye in locked reject bin (reject confirmation) |
| `I_Encoder_Counts` | DINT | Sortation conveyor encoder (counts) |
| `I_Sort_Induct_PE` | BOOL | Photo-eye at sorter induct |
| `I_Cut_At_Camera` | BOOL | Photo-eye: cut under grading camera |
| `I_Cam_Ready` | BOOL | Vision system ready |
| `I_Cam_Result_Valid` | BOOL | Vision result valid |
| `I_Cam_Grade` | DINT | Vision grade: 1=A 2=AA 3=AAA 4=Prime 0=no-read |
| `I_DMP_Guard_Closed` | BOOL | Combo dumper guard / light curtain clear |
| `I_HPU_Running` | BOOL | Hydraulic power unit running |
| `I_Combo_Present` | BOOL | Combo bin in dumper cradle |
| `I_Hopper_Ready` | BOOL | Grinder hopper not full |
| `I_DMP_Start_PB` | BOOL | Dumper start push-button |
| `I_DMP_Clamped` | BOOL | Dumper clamp closed limit switch |
| `I_DMP_Up_LS` | BOOL | Dumper fully raised limit switch |
| `I_DMP_Down_LS` | BOOL | Dumper fully lowered limit switch |
| `O_Conveyor_VFD_Run` | BOOL | Run command to conveyor VFD |
| `O_Reject_Pusher` | BOOL | Pneumatic reject pusher solenoid |
| `O_Diverter_1` | BOOL | Pneumatic diverter lane 1 (A) |
| `O_Diverter_2` | BOOL | Pneumatic diverter lane 2 (AA) |
| `O_Diverter_3` | BOOL | Pneumatic diverter lane 3 (AAA) |
| `O_Diverter_4` | BOOL | Pneumatic diverter lane 4 (Prime) |
| `O_Cam_Trigger` | BOOL | Vision trigger |
| `O_DMP_Clamp_Sol` | BOOL | Hydraulic clamp solenoid |
| `O_DMP_Raise_Sol` | BOOL | Hydraulic raise solenoid |
| `O_DMP_Lower_Sol` | BOOL | Hydraulic lower solenoid |
| `O_Beacon_Red` | BOOL | Stack light red |
| `O_Beacon_Amber` | BOOL | Stack light amber |
| `O_Beacon_Green` | BOOL | Stack light green |
| `O_Horn` | BOOL | Alarm horn |
| `SCADA_Start` | BOOL | HMI start command |
| `SCADA_Stop` | BOOL | HMI stop command |
| `Fault_Reset` | BOOL | HMI fault reset |
| `Alarm_Ack` | BOOL | HMI alarm acknowledge (silences horn) |
| `Alarm_Word` | DINT | Alarm bits for HMI/SCADA (see R07) |
| `Permissive` | BOOL | All start conditions OK |
| `RunLatch` | BOOL | Line running (seal-in) |
| `VFD_NoFeedback` | BOOL | Latched: VFD commanded but no run feedback |
| `LineFaulted` | BOOL | Any line fault active |
| `T_VFD_Feedback` | TIMER | VFD run feedback supervision 3 s |
| `CW_BoxPrev` | BOOL | Edge memory box at scale |
| `CW_Pending` | BOOL | Box waiting for stable weight |
| `CW_Net_g` | REAL | Net weight (g) |
| `CW_Tare_g` | REAL | Box tare (g) |
| `CW_Target_g` | REAL | Target net weight (g) |
| `CW_TolNeg_g` | REAL | Allowed under-weight (g) |
| `CW_TolPos_g` | REAL | Allowed over-weight / give-away limit (g) |
| `CW_Result` | DINT | 1=accepted 2=underweight 3=overweight |
| `CW_Reject_Request` | BOOL | Checkweigher reject request |
| `CW_Good_Count` | DINT | Accepted boxes |
| `CW_Reject_Count` | DINT | Weight rejects |
| `T_CW_Pulse` | TIMER | Reject pusher pulse for weight reject |
| `MD_Detect_ONS` | BOOL | One-shot storage |
| `MD_Reject_Pending` | BOOL | Contaminated box travelling to pusher |
| `MD_Fire` | BOOL | Metal reject pusher firing |
| `MD_Confirm_Wait` | BOOL | Waiting for reject bin confirmation |
| `MD_LineStop` | BOOL | Latched CCP line stop (reject not confirmed or MD fault) |
| `MD_Detect_Count` | DINT | Metal detections |
| `MD_Reject_Confirmed` | DINT | Confirmed metal rejects |
| `T_MD_Travel` | TIMER | Travel time detector -> pusher |
| `T_MD_Pulse` | TIMER | Pusher pulse |
| `T_MD_Confirm` | TIMER | Reject confirmation window |
| `SRT_EncPrev` | DINT | Encoder value previous scan |
| `SRT_Delta` | DINT | Encoder counts this scan |
| `SRT_PEPrev` | BOOL | Edge memory induct PE |
| `SRT_Count` | DINT | Boxes being tracked |
| `SRT_Pos` | DINT[20] | Tracked box position (counts from induct) |
| `SRT_Lane` | DINT[20] | Tracked box destination lane |
| `SRT_Offset` | DINT[5] | Diverter position per lane (counts), index 1..4 |
| `SRT_Window` | DINT | Diverter fire window (counts) |
| `SRT_End_Counts` | DINT | End of sorter (counts) - remove from tracking |
| `SRT_Next_Lane` | DINT | Lane for next box (from vision grade) |
| `SRT_i` | DINT | Loop index |
| `SRT_L` | DINT | Lane of current box |
| `VIS_State` | DINT | 0=idle 1=trigger 2=wait result |
| `VIS_PEPrev` | BOOL | Edge memory camera PE |
| `VIS_Tmr` | FBD_TIMER | Vision result timeout 500 ms |
| `VIS_Good_Reads` | DINT | Valid vision results |
| `VIS_No_Reads` | DINT | Vision timeouts / no-reads |
| `DMP_Permit` | BOOL | Dumper permissive |
| `DMP_Fault` | BOOL | Latched dumper fault |
| `DMP_Step` | DINT | Sequence step 0/10/20/30/40/50 |
| `DMP_Step_Prev` | DINT | Step previous scan |
| `DMP_Step_Changed` | BOOL | Step changed this scan |
| `DMP_Cycle_Count` | DINT | Completed dump cycles |
| `T_DMP_Dwell` | TIMER | Tip dwell 4 s |
| `T_DMP_Unclamp` | TIMER | Unclamp delay 1 s |
| `T_DMP_Watchdog` | TIMER | Step watchdog 15 s |
