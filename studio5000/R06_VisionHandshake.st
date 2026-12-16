// R06 PLC <-> grading camera handshake with 500 ms timeout
// R06 Échange automate <-> caméra de classement, délai max 500 ms
VIS_Tmr.PRE := 500;
VIS_Tmr.Reset := 0;

CASE VIS_State OF
    0:  // idle: wait for a cut under the camera
        O_Cam_Trigger := 0;
        IF I_Cut_At_Camera AND NOT VIS_PEPrev AND I_Cam_Ready THEN
            VIS_State := 1;
        END_IF;
    1:  // trigger acquisition
        O_Cam_Trigger := 1;
        VIS_State := 2;
    2:  // wait for result or timeout
        IF I_Cam_Result_Valid THEN
            O_Cam_Trigger := 0;
            SRT_Next_Lane := I_Cam_Grade;
            IF SRT_Next_Lane < 0 OR SRT_Next_Lane > 4 THEN
                SRT_Next_Lane := 0;
            END_IF;
            VIS_Good_Reads := VIS_Good_Reads + 1;
            VIS_State := 0;
        ELSIF VIS_Tmr.DN THEN
            O_Cam_Trigger := 0;
            SRT_Next_Lane := 0;                 // no-read: product to end-of-line rework
            VIS_No_Reads := VIS_No_Reads + 1;
            VIS_State := 0;
        END_IF;
END_CASE;

VIS_Tmr.TimerEnable := (VIS_State = 2);
TONR(VIS_Tmr);
VIS_PEPrev := I_Cut_At_Camera;
