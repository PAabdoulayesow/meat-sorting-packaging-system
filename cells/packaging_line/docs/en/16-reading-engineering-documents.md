# 16 — Reading engineering input documents (quick reference)

## 1. Which document answers which question
| Question on the plant floor | Document |
|---|---|
| What should this machine do, in which order? | Control narrative |
| Where is this valve/instrument and what is it connected to? | P&ID |
| What trips the line / the steam, and how is it reset? | Cause & effect (shutdown key) |
| Which breaker feeds this motor? What do I lock out? | Single line diagram, then schematics |
| Which terminal / wire? | Electrical schematics, loop diagrams, terminal lists |
| Which IP / switch port? | Network drawing, port map |
| What signal and range? | I/O list, instrument index, datasheet |

## 2. P&ID — ISA-5.1 tag letters
First letter = measured variable; next letters = function.

| Letter | 1st position | Following |
|---|---|---|
| T | Temperature | Transmitter |
| P | Pressure | — |
| L | Level | Low (alarm/switch) |
| F | Flow | — |
| Z | Position | — |
| X | Unclassified (on/off valve) | — |
| I | — | Indicator |
| C | — | Controller |
| S | — | Switch |
| A | — | Alarm |
| H / L | — | High / Low (HH, LL = high-high, low-low) |
| V | — | Valve |
| Y | — | Relay / solenoid / compute |

Examples: **TIC-201** = temperature indicating controller, loop 201. **TSHH-202** = temperature switch high-high. **LSLL-203** = level switch low-low. **XV-202** = on/off valve. **TV-201** = temperature control valve. **ZS-102** = position switch.

Bubble: plain circle = field instrument; circle in square = PLC/DCS function shown on HMI. Dashed line = electrical signal; solid heavy = process pipe.

Valve fail position: FC = fail closed, FO = fail open. Always check it — it decides what happens on air or power loss.

## 3. Cause & effect matrix
Read across a row: one cause → all marked effects. Read down a column: everything that can produce this effect. "L" = latched. Use it during troubleshooting: "why did the steam valve close?" → look down the XV-202 column.

## 4. Single line diagram
One line represents three phases. Follow from the source down: main breaker → bus (MCC) → feeder breaker → drive → motor. The SLD tells you **where to isolate** before LOTO; the schematic tells you which terminals.

## 5. Control narrative
Read it before the code. When the code and the narrative disagree, raise it — one of them is wrong, and the narrative is the reference agreed with operations.

## 6. Exercise
Using P&ID-002 and the C&E matrix: TT-201 shows 70 °C, TV-201 is at 100 %, XV-202 is closed. What is happening? → A trip (row 8 or 9) is latched; TV-201 output is forced to 0 % by the program in that case, so 100 % means the valve positioner or the output card should be checked.
