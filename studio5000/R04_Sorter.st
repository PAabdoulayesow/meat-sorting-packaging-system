// R04 Encoder-tracked sortation - 4 pneumatic diverters (A, AA, AAA, Prime)
// R04 Tri suivi par codeur - 4 déflecteurs pneumatiques
SRT_Delta := I_Encoder_Counts - SRT_EncPrev;
SRT_EncPrev := I_Encoder_Counts;

// New box at induct: store destination lane from vision grade (0 = no-read -> end of line)
IF I_Sort_Induct_PE AND NOT SRT_PEPrev AND SRT_Count < 20 THEN
    SRT_Pos[SRT_Count] := 0;
    SRT_Lane[SRT_Count] := SRT_Next_Lane;
    SRT_Count := SRT_Count + 1;
END_IF;
SRT_PEPrev := I_Sort_Induct_PE;

O_Diverter_1 := 0;
O_Diverter_2 := 0;
O_Diverter_3 := 0;
O_Diverter_4 := 0;

// Move every tracked box and fire its diverter inside the window
IF SRT_Count > 0 THEN
    FOR SRT_i := 0 TO SRT_Count - 1 BY 1 DO
        SRT_Pos[SRT_i] := SRT_Pos[SRT_i] + SRT_Delta;
        SRT_L := SRT_Lane[SRT_i];
        IF SRT_L >= 1 AND SRT_L <= 4 THEN
            IF SRT_Pos[SRT_i] >= SRT_Offset[SRT_L] AND SRT_Pos[SRT_i] < SRT_Offset[SRT_L] + SRT_Window THEN
                CASE SRT_L OF
                    1: O_Diverter_1 := 1;
                    2: O_Diverter_2 := 1;
                    3: O_Diverter_3 := 1;
                    4: O_Diverter_4 := 1;
                END_CASE;
            END_IF;
        END_IF;
    END_FOR;
END_IF;

// Oldest box past the end of the sorter: remove it (shift queue)
IF SRT_Count > 0 THEN
    IF SRT_Pos[0] > SRT_End_Counts THEN
        FOR SRT_i := 0 TO 18 BY 1 DO
            SRT_Pos[SRT_i] := SRT_Pos[SRT_i + 1];
            SRT_Lane[SRT_i] := SRT_Lane[SRT_i + 1];
        END_FOR;
        SRT_Count := SRT_Count - 1;
    END_IF;
END_IF;
