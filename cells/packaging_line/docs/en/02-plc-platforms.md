# 02 — PLC platforms found in Canadian food plants and how to practise on each

The control logic is written once in portable IEC 61131-3 Structured Text
(`plc/structured_text/`) and ported to each platform below.

## 1. What you will meet on the plant floor

| Platform | Where you see it | Typical network | Software |
|---|---|---|---|
| **Rockwell / Allen-Bradley ControlLogix, CompactLogix** | Most North American plants, main lines, utilities | EtherNet/IP (CIP), DLR ring | Studio 5000 Logix Designer |
| **Allen-Bradley Micro800 (Micro820/850/870)** | Small machines, skids, conveyors | EtherNet/IP, Modbus TCP/RTU | Connected Components Workbench (CCW) — free |
| **Allen-Bradley SLC 500 / PLC-5 (legacy)** | Older lines still running in meat plants | DH+, DH-485, RS-232 (DF1), EtherNet/IP via module | RSLogix 500 / RSLogix 5 |
| **Siemens S7-1200 / S7-1500 (S7-300/400 legacy)** | European OEM machines (packaging, slicers, thermoformers) | Profinet, Profibus | TIA Portal + PLCSIM |
| **Omron NX/NJ, CP1** | Packaging machines, labellers, vision | EtherNet/IP, EtherCAT | Sysmac Studio, CX-Programmer |
| **Schneider Modicon M221 / M241 / M580** | Water/wastewater, utilities, smaller OEMs | Modbus TCP/RTU | EcoStruxure Machine Expert |
| **CODESYS-based** (Beckhoff, WAGO, many OEMs) | OEM machines | EtherCAT, Modbus, OPC UA | CODESYS |

## 2. Software you can use for free (or trial) to test and take screenshots

| Tool | Cost | What to do with it in this project |
|---|---|---|
| **Rockwell CCW Standard + Micro800 simulator** | Free | Main path: build the Micro850 project, ladder + ST, run it in the simulator, screenshot online mode |
| **RSLinx Classic Lite** | Free | Browse EtherNet/IP devices, understand the RSLinx path used by Studio 5000 |
| **Schneider EcoStruxure Machine Expert – Basic** | Free | M221 version in ladder with built-in simulator, Modbus mapping |
| **CODESYS Development System + Control Win** | Free (soft PLC runs in demo mode with time limit) | Run the ST code as-is, Modbus TCP slave, trend and visualisation |
| **Siemens TIA Portal + PLCSIM** | Trial licence | S7-1200 version in SCL / LAD, Profinet configuration screenshots |
| **Ignition (Inductive Automation)** | Free trial that resets / Maker Edition for personal use | SCADA screens, alarm pipeline, historian, connect to the Python PLC simulator over Modbus TCP |
| **Modbus Poll / QModMaster** | Trial / free | Read and write the register map by hand |
| **Wireshark** | Free | Capture Modbus TCP (port 502) and EtherNet/IP (44818, 2222) frames |
| **UaExpert** | Free | Browse an OPC UA server (Ignition or CODESYS) |

> Check each vendor's site for the current version and licence terms before installing.

## 3. Porting notes

### Rockwell CCW (Micro850) — recommended first
- Create *User-Defined Function Blocks* in Structured Text; declare inputs/outputs/locals in the variables grid (CCW does not accept the textual `VAR` block), then paste the body.
- `wCmd.0` bit access: use `wCmd AND 1` or declare BOOL variables mapped from Modbus.
- Map the Modbus TCP server: *Controller → Modbus Mapping*, assign `uHeartbeat`, `iLineState`, `wAlarms`… to holding registers 400001+ in the same order as `register_map.py`.
- Write the start/stop/permissive rungs in **ladder** (see `plc/ladder_rungs.md`) — maintenance staff troubleshoot in ladder.

### Rockwell Studio 5000 (ControlLogix / CompactLogix)
- Each FB becomes an **Add-On Instruction (AOI)** with ST logic; I/O in a UDT `UDT_PackLine`.
- SCADA reads controller tags directly over EtherNet/IP — no register map needed.
- Scale indicator with EtherNet/IP option: add it to the I/O tree as a Generic Ethernet Module (assembly instances from the indicator manual).

### Siemens TIA Portal
- FBs become SCL function blocks; `R_TRIG`, `TP`, `TON` exist as IEC timers (instance DBs).
- Profinet device names must match the hardware config; Modbus TCP uses `MB_SERVER`.

### Schneider Machine Expert – Basic (M221)
- Ladder only on M221: rewrite logic as rungs; %MW registers are directly the Modbus TCP holding registers.

### CODESYS
- Paste the `.st` files unchanged. Add a Modbus TCP Slave Device, map the variables, test with the Python SCADA client.

## 4. Legacy systems (important for maintenance interviews)
Meat plants still run SLC 500 and PLC-5. Be ready to explain: file-based addressing (`N7:0`, `B3:0/1`, `T4:0.DN`), going online with RSLinx through DH+ or serial, forcing I/O (and why it is dangerous), saving the online program before any edit, and migration paths to CompactLogix.
