// R02 Checkweigher - classify each box when the scale reports a stable weight
// R02 Trieuse pondérale - classement de chaque boîte sur poids stable
IF I_Box_At_Scale AND NOT CW_BoxPrev THEN
    CW_Pending := 1;
END_IF;
CW_BoxPrev := I_Box_At_Scale;

IF CW_Pending AND I_Scale_Stable THEN
    CW_Net_g := I_Scale_Gross_g - CW_Tare_g;
    IF CW_Net_g < (CW_Target_g - CW_TolNeg_g) THEN
        CW_Result := 2;                         // underweight - reject
        CW_Reject_Count := CW_Reject_Count + 1;
    ELSIF CW_Net_g > (CW_Target_g + CW_TolPos_g) THEN
        CW_Result := 3;                         // overweight / give-away - reject
        CW_Reject_Count := CW_Reject_Count + 1;
    ELSE
        CW_Result := 1;                         // accepted
        CW_Good_Count := CW_Good_Count + 1;
    END_IF;
    IF CW_Result <> 1 THEN
        CW_Reject_Request := 1;                 // pulse handled in ladder R03
    END_IF;
    CW_Pending := 0;
END_IF;
