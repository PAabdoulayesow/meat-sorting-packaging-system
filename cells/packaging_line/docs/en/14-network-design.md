# 14 — Network and architecture design

Drawing: [NET-001](../drawings/NET-001_network.svg). Protocol details: doc 04.

## 1. Requirements
| ID | Requirement |
|---|---|
| N1 | Control traffic isolated from plant IT (no broadcast storms, no office PC on the control VLAN) |
| N2 | SCADA keeps working if the plant network fails; the line keeps running if SCADA fails |
| N3 | CCP signals (metal detector) never depend on the network |
| N4 | Maintenance can diagnose remotely through a controlled path only |
| N5 | Washdown-rated physical layer |
| N6 | Every device documented: IP, MAC, firmware, switch port |

## 2. Architecture decisions
| Decision | Reason |
|---|---|
| Purdue levels 0–1 / 2 / 3–4 in separate VLANs, routed through a firewall | N1, N4; ISA/IEC 62443 zones and conduits |
| One managed industrial switch per line (Stratix 5700 / Scalance XC / Moxa EDS) | IGMP snooping for EtherNet/IP multicast, VLANs, port mirroring for diagnostics |
| Star topology for one line; Device Level Ring if the line grows to several switches | Simple; DLR gives < 3 ms recovery on a cable break |
| PLC is the only device that talks to the field; SCADA reads the PLC, not the drives | Single source of truth, less traffic |
| Hardwired metal detector and E-stop | N3; safety and food safety do not rely on comms |
| Fibre between the line panel and the server room | Distance > 100 m and EMI immunity |

## 3. Switch port map (SW-01)
| Port | Device | IP | VLAN | Cable |
|---|---|---|---|---|
| 1 | PLC-01 | 192.168.10.10 | 10 | Cat6 STP, panel |
| 2 | HMI-01 | 192.168.10.20 | 10 | Cat6 STP, M12 at operator station |
| 3–7 | VFD-CV01, CW01, MD01, LB01, P201 | .31–.35 | 10 | Cat6 STP, M12 D-coded |
| 8 | Port mirror (Wireshark) | — | — | spare, disabled when not used |
| 9 | IND-01 scale | .40 | 10 | Cat6 STP |
| 10 | PRN-01 | .50 | 10 | Cat6 STP |
| 11 | Maintenance laptop | .100 | 10 | Cat6, port disabled by default |
| G1 | Uplink to firewall | — | trunk | Fibre multimode LC |

## 4. Traffic estimate
EtherNet/IP I/O at RPI 20 ms: 5 drives × 2 directions × 50 packets/s = 500 pps; scale at 50 ms ≈ 40 pps; HMI/SCADA polling ≈ 20 pps. Total ≈ 600 packets/s — far below a 100 Mbit/s link. The real risk is multicast flooding without IGMP snooping, not bandwidth.

## 5. Cable schedule (extract)
| Cable | From | To | Type | Length | Route |
|---|---|---|---|---|---|
| NC-001 | SW-01 P1 | PLC-01 | Cat6 STP patch | 1 m | inside panel |
| NC-003 | SW-01 P3 | VFD-CV01 | Cat6 STP, M12-RJ45 | 18 m | tray T1 |
| NC-010 | SW-01 G1 | Server room | OM3 fibre 2 cores | 160 m | tray T4 |
| IC-020 | PLC DI | MD-01 healthy | 4 × 0.75 mm² shielded | 12 m | conduit, separated from power |

## 6. Commissioning checklist
Ping every device; verify IP/MAC table against the asset register; check link speed/duplex on switch; generate a cable break and confirm the HMI COMM_STALE alarm; capture 1 minute of traffic and confirm no unexpected broadcast; save switch configuration and firewall rules with the PLC backup.
