# 04 — Communication architecture

## 1. Network diagram

Full drawing: [`drawings/NET-001_network.svg`](../drawings/NET-001_network.svg). Design rationale: [14-network-design.md](14-network-design.md).

```mermaid
flowchart TB
    subgraph L3["Level 3 – Plant / IT (VLAN 30)"]
        SQL[(SQL historian)]
        MES[MES / ERP - production orders]
    end
    subgraph L2["Level 2 – Supervision (VLAN 20, 192.168.20.0/24)"]
        SCADA[Ignition SCADA server<br/>192.168.20.10]
        HMI[Line HMI PanelView / KTP<br/>192.168.10.20]
    end
    subgraph L1["Level 1 – Control (VLAN 10, 192.168.10.0/24)"]
        SW{{Managed industrial switch<br/>Stratix / Scalance / Moxa}}
        PLC[Line PLC<br/>192.168.10.10]
        VFD[VFD infeed<br/>192.168.10.31]
        IND[Weight indicator<br/>192.168.10.40]
        PRN[Label printer<br/>192.168.10.50]
    end
    MD[Metal detector] -- hardwired 24 VDC --> PLC
    PLC --- SW
    VFD --- SW
    IND --- SW
    PRN --- SW
    HMI --- SW
    SW -- firewall / routed --- SCADA
    SCADA -- SQL --> SQL
    MES -- OPC UA / SQL --> SCADA
```

## 2. Which protocol for which link

| Link | Protocol | Port | Why |
|---|---|---|---|
| PLC ↔ VFD | EtherNet/IP (Rockwell) / Profinet (Siemens) / Modbus TCP | 44818 + 2222 UDP / Profinet RT / 502 | Cyclic I/O, fast and deterministic |
| PLC ↔ weight indicator | EtherNet/IP or Modbus TCP; Modbus RTU (RS-485) or serial ASCII on older units | 502 / serial | Most indicators offer option cards for these |
| PLC ↔ metal detector | **Hardwired** 24 VDC | — | Safety-critical CCP signals must not depend on a network |
| PLC → label printer | Raw TCP socket, ZPL | 9100 | Printer language |
| SCADA ↔ PLC | EtherNet/IP driver, Modbus TCP, or OPC UA | 44818 / 502 / 4840 | Polling tags for screens, alarms, history |
| SCADA ↔ historian | SQL (ODBC/JDBC) | 1433 (SQL Server) | Reports, traceability |
| Legacy SLC 500 / PLC-5 | DH+, DH-485, DF1 serial | — | Bridged through a ControlLogix gateway or protocol converter |

## 3. Physical layer
- **RJ45 Cat5e/Cat6 shielded (STP)** inside panels; industrial-rated cable in trays.
- **M12 D-coded** (100 Mbit) or IP69K RJ45 connectors in washdown zones — standard RJ45 is not sealed.
- Max 100 m per copper segment; fibre between buildings or near large VFDs/motors.
- Star topology for simple lines; **Device Level Ring (DLR)** or MRP (Profinet) for redundancy.
- RS-485 (Modbus RTU): twisted pair, daisy chain (no star), 120 Ω termination at both ends, common reference wire.
- Managed switch features to know: VLANs, IGMP snooping (needed for EtherNet/IP multicast I/O), port mirroring (for Wireshark).

## 4. IP addressing plan
| Range | Use |
|---|---|
| 192.168.10.1 | Gateway / firewall |
| .10–.19 | PLCs |
| .20–.29 | HMIs |
| .30–.39 | Drives |
| .40–.49 | Scales / indicators |
| .50–.59 | Printers, vision, barcode scanners |
| .100–.199 | Maintenance laptops (static, documented) |

Always document IP, subnet mask, MAC and firmware of each device in the asset register (doc 07).

## 5. Modbus TCP register map (PLC simulator / Micro850 / CODESYS)
Unit ID 1. 0-based holding register address (Modbus "4xxxx" = address + 40001).

| HR | 4xxxx | Tag | R/W | Description |
|---|---|---|---|---|
| 0 | 40001 | HEARTBEAT | R | +1 each PLC scan; SCADA raises COMM_STALE if frozen |
| 1 | 40002 | LINE_STATE | R | 0 stopped, 1 running, 2 faulted |
| 2 | 40003 | ALARM_WORD | R | bit 0 MD fault, 1 reject not confirmed, 2 weigh unstable, 3 bin full, 4 E-stop, 5 MD test due, 6 downstream blocked, 7 sequence abort |
| 3 | 40004 | LAST_RESULT | R | 1 accept, 2 under, 3 over, 4 unstable |
| 4–5 | 40005–6 | LAST_NET | R | net g, 32-bit, high word first |
| 6 | 40007 | RECIPE_ACTIVE | R | |
| 7 | 40008 | CNT_ACCEPT | R | |
| 8 | 40009 | CNT_REJ_WEIGHT | R | |
| 9 | 40010 | CNT_REJ_METAL | R | |
| 10 | 40011 | MD_STATE | R | 0 run, 1 reject pending, 2 fault |
| 11 | 40012 | LAST_SERIAL | R | label serial |
| 12 | 40013 | SPEED_BPM_X10 | R | boxes/min × 10 |
| 13 | 40014 | PACKML_STATE | R | PackML state number (doc 13) |
| 14 | 40015 | SEQ_STEP | R | step inside Starting/Unholding (0–4) |
| 15 | 40016 | MOTOR_BITS | R | bit0 labeller, bit1 MD conveyor, bit2 weigh belt, bit3 infeed |
| 20 | 40021 | CMD_WORD | W | bit 0 start, 1 stop, 2 reset, 3 hold, 4 unhold, 5 abort, 6 clear (one-shot, PLC clears it) |
| 21 | 40022 | RECIPE_SELECT | W | accepted only when stopped |

**Common pitfalls** (good interview material): off-by-one between 0- and 1-based addressing; word order (big/little endian) on 32-bit values; unit ID mismatch; polling too fast; writing to a register the PLC overwrites every scan.

## 6. Packet capture exercise (Wireshark)
1. Run the simulator on port 502 (`--port 502`, admin rights) or decode port 5020 as Modbus/TCP (*Analyze → Decode As*).
2. Filter `mbtcp`. Identify function code 03 (read holding registers) and 06 (write single register).
3. Screenshot a write of `CMD_WORD = 4` (reset) then `= 1` (start) and the next read showing `PACKML_STATE = 6` → `media/wireshark_modbus.png`.

## 7. Cybersecurity basics (ISA/IEC 62443)
Control network isolated from office network; no direct internet; SCADA in its own zone behind a firewall; remote access only through a managed gateway; default passwords changed; PLC key switch in RUN (not REM) in production; backups of every program version.
