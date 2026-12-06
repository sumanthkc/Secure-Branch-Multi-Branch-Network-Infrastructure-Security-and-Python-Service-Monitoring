# SecureBranch

**Multi-Branch Network Infrastructure, Security and Python Service Monitoring Lab**

SecureBranch is a hands-on enterprise-networking lab that connects Hyderabad Headquarters (HQ), Bengaluru Branch (BLR) and Chennai Branch (CHN). It demonstrates department VLAN segmentation, router-on-a-stick inter-VLAN routing, static inter-office routing, SSH device management, switch port security, an extended ACL, Wireshark packet inspection and Python TCP service monitoring.

> **Project scope:** Cisco Packet Tracer is used for the three-office network simulation. A separate VMware Host-only network connects a Windows host to a Kali Linux VM for the Python TCP client-server and monitoring demonstration. Kali NAT captures are separate from Packet Tracer traffic. This project does not claim to implement an IPsec site-to-site VPN or a production monitoring platform.

---

## Quick Navigation

- [Project Overview](#project-overview)
- [Prerequisites and Environment Setup](#prerequisites-and-environment-setup)
- [Architecture](#architecture)
- [VLAN and IP Addressing](#vlan-and-ip-addressing)
- [Routing](#routing)
- [Implementation Workflow](#implementation-workflow)
- [Security Controls](#security-controls)
- [Python Automation](#python-automation)
  - [How to Execute Python Monitoring](#how-to-execute-python-monitoring)
- [Packet Analysis](#packet-analysis)
- [Validation Results](#validation-results)
- [Screenshot Evidence - Open Files](#screenshot-evidence---open-files)
- [Configuration Backups](#configuration-backups)
- [Troubleshooting and Key Observations](#troubleshooting-and-key-observations)
- [Repository Structure](#repository-structure)
- [Limitations and Safe Publishing](#limitations-and-safe-publishing)
- [Technical Documentation PDF](Documentation/SecureBranch_Technical_Documentation.pdf)

## Project Overview

### Objectives

1. Design a three-office network with Hyderabad HQ acting as the central site.
2. Separate six departments into individual VLANs and IPv4 subnets.
3. Configure inter-VLAN routing with 802.1Q router subinterfaces.
4. Route traffic between offices using static routes over /30 links.
5. Secure device administration with SSH version 2.
6. Apply sticky-MAC port security to user-facing switch ports.
7. Restrict HQ Finance traffic to Bengaluru Sales using an extended ACL.
8. Inspect selected ICMP, TCP and TLS traffic in Wireshark.
9. Build a Python TCP client-server demonstration and continuous service monitor.

### Technology Stack

- Cisco Packet Tracer
- Cisco 2911 routers and Cisco 2960 switches
- Cisco IOS CLI
- IPv4, VLANs, IEEE 802.1Q and static routing
- SSH version 2, extended ACLs and switch port security
- Python socket programming
- VMware Workstation, Windows and Kali Linux
- Wireshark and PCAPNG


## Prerequisites and Environment Setup

### Software and lab components

| Component | Purpose in this project |
|---|---|
| Cisco Packet Tracer | Build and test the three-office simulated network |
| Cisco 2911 routers and Cisco 2960 switches | Simulated routing and switching devices |
| VMware Workstation | Run the Kali Linux virtual machine and provide virtual network adapters |
| Kali Linux | Host the Python TCP server and run Wireshark |
| Windows host with Python 3 | Run the TCP client and continuous monitoring script |
| Wireshark | Capture and inspect ICMP, TCP and TLS traffic |
| Notepad++ or another code editor | Edit Python and Markdown files |
| Git | Version control and GitHub publication |

### Network environments

SecureBranch uses **two separate lab environments**. Keep their addressing and evidence distinct:

1. **Cisco Packet Tracer environment:** the simulated Hyderabad HQ, Bengaluru and Chennai network, including VLANs, router subinterfaces, static routes and security controls.
2. **VMware Host-only environment:** a real Windows-to-Kali virtual network used for the Python TCP client/server and live Wireshark capture.

The Host-only addressing used during the test was:

| Endpoint | Interface / network | Address |
|---|---|---|
| Windows host | VMware VMnet1 (Host-only) | `192.168.158.1/24` |
| Kali Linux VM | Host-only adapter (`eth1`) | `192.168.158.128/24` |
| Kali Linux VM | NAT adapter (`eth0`) | `192.168.174.129/24` |

The Python scripts target `192.168.158.128:5000`. The Kali NAT address is not the Python server address used by the Windows Host-only client and monitor.

### Initial setup checklist

1. Open the `Network_Topology/SecureBranch.pkt` file in Cisco Packet Tracer.
2. Confirm the three routers, three switches, department PCs and HQ server are present.
3. Confirm the VMware Kali VM has both NAT and Host-only adapters enabled, with the Host-only adapter connected to the `192.168.158.0/24` segment.
4. Confirm Windows can reach Kali at `192.168.158.128` over the Host-only network. A successful ping is a useful basic check, but the TCP service test below is the application-level validation.
5. Ensure Python 3 is available on Windows and Kali, and Wireshark is installed in Kali.
6. Keep the project folder names and relative file paths consistent with the [repository structure](#repository-structure).

> **Important:** Packet Tracer simulation traffic does not automatically appear on the Kali VM's Wireshark interfaces. The live TCP PCAPNG file documents the separate VMware Host-only Windows-to-Kali test; the Packet Tracer network is documented with its own configuration and screenshot evidence.

## Architecture

The Packet Tracer network uses a hub-and-spoke layout. R1-HQ connects directly to R2-BLR and R3-CHN. Inter-branch traffic traverses HQ; no direct Bengaluru-to-Chennai link is configured.

| Site | Router | Switch | VLANs |
|---|---|---|---|
| Hyderabad HQ | R1-HQ | SW1-HQ | 10 HR, 20 Finance |
| Bengaluru Branch | R2-BLR | SW2-BLR | 30 IT, 40 Sales |
| Chennai Branch | R3-CHN | SW3-CHN | 50 Operations, 60 Marketing |

**Topology file:** [Open the Cisco Packet Tracer project](Network_Topology/SecureBranch.pkt)

## VLAN and IP Addressing

All department networks use a /24 subnet mask.

| Office | VLAN | Department | Network | Default Gateway |
|---|---:|---|---|---|
| Hyderabad HQ | 10 | HR | 192.168.10.0/24 | 192.168.10.1 |
| Hyderabad HQ | 20 | Finance | 192.168.11.0/24 | 192.168.11.1 |
| Bengaluru | 30 | IT | 192.168.20.0/24 | 192.168.20.1 |
| Bengaluru | 40 | Sales | 192.168.21.0/24 | 192.168.21.1 |
| Chennai | 50 | Operations | 192.168.30.0/24 | 192.168.30.1 |
| Chennai | 60 | Marketing | 192.168.31.0/24 | 192.168.31.1 |

### End-device addresses

| Device | IPv4 address | Gateway |
|---|---|---|
| PC-HQ-HR | 192.168.10.10 | 192.168.10.1 |
| PC-HQ-FIN | 192.168.11.10 | 192.168.11.1 |
| PC-BLR-IT | 192.168.20.10 | 192.168.20.1 |
| PC-BLR-SALES | 192.168.21.10 | 192.168.21.1 |
| PC-CHN-OPS | 192.168.30.10 | 192.168.30.1 |
| PC-CHN-MKT | 192.168.31.10 | 192.168.31.1 |
| SRV-HQ | 192.168.10.100 | 192.168.10.1 |

### WAN and switch management addresses

| Link / device | Interface | Address |
|---|---|---|
| HQ-Bengaluru | R1-HQ G0/1 | 10.0.12.1/30 |
| HQ-Bengaluru | R2-BLR G0/1 | 10.0.12.2/30 |
| HQ-Chennai | R1-HQ G0/0 | 10.0.13.1/30 |
| HQ-Chennai | R3-CHN G0/0 | 10.0.13.2/30 |
| SW1-HQ management | VLAN 10 SVI | 192.168.10.2/24 |
| SW2-BLR management | VLAN 30 SVI | 192.168.20.2/24 |
| SW3-CHN management | VLAN 50 SVI | 192.168.30.2/24 |

## Routing

Router-on-a-stick gateways:

| Router | Subinterface | VLAN | Gateway |
|---|---|---:|---|
| R1-HQ | G0/2.10 | 10 | 192.168.10.1 |
| R1-HQ | G0/2.20 | 20 | 192.168.11.1 |
| R2-BLR | G0/0.30 | 30 | 192.168.20.1 |
| R2-BLR | G0/0.40 | 40 | 192.168.21.1 |
| R3-CHN | G0/1.50 | 50 | 192.168.30.1 |
| R3-CHN | G0/1.60 | 60 | 192.168.31.1 |

Static routes direct each router to the remote office subnets through the appropriate HQ point-to-point next hop. See the [router configuration backups](#configuration-backups) and [technical documentation PDF](Documentation/SecureBranch_Technical_Documentation.pdf) for the complete route table.


## Implementation Workflow

The lab was implemented in stages. This sequence explains how the final design was assembled and tested.

1. **Build the topology:** place three Cisco 2911 routers, three Cisco 2960 switches, department PCs and the HQ server in Packet Tracer. Connect HQ to both branch routers; the branches do not have a direct interconnection.
2. **Create the department VLANs:** configure VLANs 10 and 20 at HQ, VLANs 30 and 40 in Bengaluru, and VLANs 50 and 60 in Chennai. Assign the PC access ports to their respective VLANs and configure the switch uplinks as trunks.
3. **Configure router-on-a-stick:** configure 802.1Q subinterfaces on each office router and assign the default gateway address for each department subnet.
4. **Configure WAN addressing:** use the `10.0.12.0/30` point-to-point network between HQ and Bengaluru and the `10.0.13.0/30` point-to-point network between HQ and Chennai.
5. **Add static routes:** configure routes so the HQ and branch routers can reach all remote department subnets through the appropriate next hop.
6. **Validate connectivity:** test the local default gateways, inter-VLAN communication and inter-office reachability. The HQ server was subsequently placed in VLAN 10 on SW1-HQ Fa0/3 and verified from the HQ HR PC.
7. **Apply security controls:** enable SSH version 2 on all six network devices, configure sticky-MAC port security on the six user-PC access ports, and apply the Finance-to-Sales extended ACL inbound on R1-HQ G0/2.20.
8. **Build the separate VMware test environment:** connect Windows and Kali through the VMware Host-only network, while retaining Kali's NAT adapter for internet access and separate packet exercises.
9. **Implement Python communication and monitoring:** run the persistent TCP server on Kali, send a test message from the Windows client, and run the Windows monitoring script against Kali TCP port 5000.
10. **Capture and document evidence:** capture the live Host-only TCP exchange and the Kali ICMP/TCP/TLS exercises in Wireshark, then retain the PCAPNG files, screenshots, logs and configuration backups in the repository.

For the detailed technical description and addressing tables, see the [Technical Documentation PDF](Documentation/SecureBranch_Technical_Documentation.pdf).

## Security Controls

### SSH Management

SSH version 2 and local VTY authentication are configured on all three routers and all three switches. The VTY lines accept SSH transport. The lab domain name is `securebranch.local`.

### Switch Port Security

Sticky MAC learning is configured on the six end-user PC access ports (Fa0/1 and Fa0/2 on each switch). The lab verification reported one sticky MAC per protected port, Secure-up state and zero violation count. The HQ server port SW1-HQ Fa0/3 is an access port in VLAN 10 and is not presented as a port-security-protected user PC port.

### Extended ACL

`FINANCE-RESTRICTION` is applied inbound on R1-HQ G0/2.20:

```cisco
ip access-list extended FINANCE-RESTRICTION
 deny ip 192.168.11.0 0.0.0.255 192.168.21.0 0.0.0.255
 permit ip any any
!
interface GigabitEthernet0/2.20
 ip access-group FINANCE-RESTRICTION in
```

Expected/observed policy:

| Source | Destination | Result |
|---|---|---|
| HQ Finance 192.168.11.10 | Bengaluru Sales 192.168.21.10 | Blocked |
| HQ Finance 192.168.11.10 | Bengaluru IT 192.168.20.10 | Allowed |
| HQ HR 192.168.10.10 | Bengaluru Sales 192.168.21.10 | Allowed |

## Python Automation

The Python components run across the separate VMware Host-only network:

- Windows host: `192.168.158.1`
- Kali Linux VM: `192.168.158.128`
- TCP server endpoint: `192.168.158.128:5000`
- Monitor interval: 5 seconds
- Connection timeout: 3 seconds

### Source files

- [TCP client](Python_Automation/client.py)
- [TCP server](Python_Automation/server.py)
- [Continuous network monitor](Python_Automation/network_monitor.py)
- [Monitor log](Python_Automation/logs/monitor.log)
- [Status event log](Python_Automation/logs/events.log)

The monitor checks whether a TCP connection to the service can be established. It writes every check to `monitor.log` and writes state changes to `events.log` (initial ONLINE, OFFLINE alert and ONLINE recovery). This is a basic lab monitor, not a production monitoring platform.


### How to Execute Python Monitoring

The monitoring exercise requires the Kali TCP server to be running before the Windows monitor can report the service as online. Run the commands from the correct directories so that the relative `logs` paths resolve correctly.

#### A. Start the TCP server on Kali Linux

1. Copy `Python_Automation/server.py` to the Kali VM (for example, into the Kali home directory as `server.py`).
2. Open a Kali terminal and run:

```bash
python3 server.py
```

Expected startup message:

```text
SecureBranch server listening on 192.168.158.128:5000
```

Leave this terminal running. The server listens continuously and accepts successive TCP connections.

#### B. Test the Windows TCP client (optional)

Open Windows Command Prompt and run:

```cmd
cd /d E:\Cybersecurity\Projects\SecureBranch\Python_Automation
python client.py
```

The client sends a test message and prints the response received from the Kali server. The Kali terminal should show the incoming connection and message.

#### C. Run the continuous monitor on Windows

Open a **second** Windows Command Prompt and run:

```cmd
cd /d E:\Cybersecurity\Projects\SecureBranch\Python_Automation
python network_monitor.py
```

The script checks `192.168.158.128` on TCP port `5000` every five seconds, with a three-second connection timeout. It appends each result to `logs/monitor.log` and records status changes in `logs/events.log`.

Expected output when the server is available resembles:

```text
2026-12-05 15:29:16 | ONLINE | 192.168.158.128:5000 is reachable
```

The timestamp in your own run will be different.

#### D. Test failure detection and recovery

1. Keep the Windows monitor running.
2. In the Kali server terminal, press `Ctrl+C` to stop the server.
3. Observe the Windows monitor report `OFFLINE`. A Windows connection-refused error such as `WinError 10061` is expected when no process is listening on the target port.
4. Restart the server on Kali with `python3 server.py`.
5. Observe the Windows monitor return to `ONLINE` and write a recovery event.
6. Stop the Windows monitor with `Ctrl+C` when testing is complete.

To inspect the saved logs from the Windows project directory, run:

```cmd
type logs\monitor.log
type logs\events.log
```

> **Log behaviour:** `monitor.log` records every check. `events.log` records only status transitions (initial state, offline alert and recovery). When the monitor process is restarted, its in-memory previous status is reset, so the first successful check is logged as a new initial ONLINE event.

> **Scope note:** this is a basic single-target TCP availability monitor. It checks whether a TCP connection can be established; it does not measure application health beyond successful connection establishment, and it is not a production-grade monitoring or alerting platform.

## Packet Analysis

The project includes real PCAPNG files captured in the Kali/VMware environment:

- [Live Windows-to-Kali TCP capture](Packet_Analysis/12F_SecureBranch_Live_TCP_Capture.pcapng)
- [Additional Kali network capture](Packet_Analysis/Securebranch.pcapng)

The live capture relates to the Host-only TCP service on port 5000. The additional Kali capture contains network traffic used for ICMP and TCP/TLS exercises. These files are not captures of Cisco Packet Tracer simulation packets.

## Validation Results

| Validation area | Result |
|---|---|
| HQ inter-VLAN connectivity | Successful test communication between HR and Finance endpoints |
| Bengaluru inter-VLAN connectivity | Successful IT-to-Sales test |
| Chennai inter-VLAN connectivity | Successful Operations-to-Marketing test |
| Inter-office routing | Successful tests from HQ to the remote branch department endpoints |
| HQ server reachability | 4 replies received from 192.168.10.100; 0% packet loss; average 9 ms |
| SSH management | Remote SSH login demonstrated to all 6 network devices |
| Port security | Six user PC ports verified with sticky MAC learning; zero violations reported |
| ACL | Finance-to-Sales blocked; allowed test flows succeeded |
| Python monitoring | ONLINE, OFFLINE and ONLINE recovery states observed |

## Screenshot Evidence - Open Files

Screenshots are **not embedded** in this README. Use the links below to open the original evidence files stored in the `Screenshots` folder.

### Network topology and router addressing

- [Complete network topology](Screenshots/01_Complete_Network_Topology.png)
- [R1-HQ IP configuration](Screenshots/02A_R1_HQ_IP_Configuration.png)
- [R2-BLR IP configuration](Screenshots/02B_R2_BLR_IP_Configuration.png)
- [R3-CHN IP configuration](Screenshots/02C_R3_CHN_IP_Configuration.png)
- [Inter-router connectivity](Screenshots/03_Inter_Router_Connectivity.png)

### Static routes and WAN connectivity

- [R1-HQ static routes](Screenshots/04A_R1_Static_Routes.png)
- [R2-BLR static routes](Screenshots/04B_R2_Static_Routes.png)
- [R3-CHN static routes](Screenshots/04C_R3_Static_Routes.png)
- [HQ to Bengaluru connectivity](Screenshots/05A_HQ_to_Bengaluru.png)
- [HQ to Chennai connectivity](Screenshots/05B_HQ_to_Chennai.png)
- [HQ to all branches connectivity](Screenshots/08_HQ_to_All_Branches_Connectivity.png)

### VLAN and inter-VLAN connectivity

- [HQ VLAN configuration](Screenshots/06A_HQ_VLAN_Configuration.png)
- [Bengaluru VLAN configuration](Screenshots/06B_BLR_VLAN_Configuration.png)
- [Chennai VLAN configuration](Screenshots/06C_CHN_VLAN_Configuration.png)
- [HQ inter-VLAN connectivity](Screenshots/07A_HQ_Inter_VLAN_Connectivity.png)
- [Bengaluru inter-VLAN connectivity](Screenshots/07B_BLR_Inter_VLAN_Connectivity.png)
- [Chennai inter-VLAN connectivity](Screenshots/07C_CHN_Inter_VLAN_Connectivity.png)

### SSH management

- [R1-HQ SSH login](Screenshots/09A_R1_HQ_SSH_Remote_Login.png)
- [R2-BLR SSH login](Screenshots/09B_R2_BLR_SSH_Remote_Login.png)
- [R3-CHN SSH login](Screenshots/09C_R3_CHN_SSH_Remote_Login.png)
- [SW1-HQ SSH login](Screenshots/09D_SW1_HQ_SSH_Remote_Login.png)
- [SW2-BLR SSH login](Screenshots/09E_SW2_BLR_SSH_Remote_Login.png)
- [SW3-CHN SSH login](Screenshots/09F_SW3_CHN_SSH_Remote_Login.png)

### Port security and ACL

- [SW1-HQ port security](Screenshots/10A_SW1_HQ_Port_Security.png)
- [SW1-HQ port security - all ports](Screenshots/10B_SW1_HQ_Port_Security_All_Ports.png)
- [SW2-BLR port security](Screenshots/10C_SW2_BLR_Port_Security.png)
- [SW3-CHN port security](Screenshots/10D_SW3_CHN_Port_Security.png)
- [HQ ACL configuration](Screenshots/11A_R1_HQ_ACL_Configuration.png)
- [Finance to Sales blocked](Screenshots/11B_ACL_Finance_to_Sales_Blocked.png)
- [Finance to IT allowed](Screenshots/11C_ACL_Finance_to_IT_Allowed.png)
- [HR to Sales allowed](Screenshots/11D_ACL_HR_to_Sales_Allowed.png)
- [ACL match counters](Screenshots/11E_ACL_Match_Counters.png)

### Wireshark and Python evidence

- [Wireshark ICMP capture](Screenshots/12A_Wireshark_ICMP_Capture.png)
- [ICMP packet header analysis](Screenshots/12B_ICMP_Packet_Header_Analysis.png)
- [TCP three-way handshake capture](Screenshots/12C_TCP_Three_Way_Handshake.png)
- [TCP port analysis](Screenshots/12D_TCP_Port_Analysis.png)
- [TLS HTTPS communication](Screenshots/12E_TLS_HTTPS_Communication.png)
- [Live SecureBranch TCP capture](Screenshots/12F_SecureBranch_Live_TCP_Capture.png)
- [Python server terminal](Screenshots/12G_SecureBranch_Python_Server.png)
- [Python client terminal](Screenshots/12H_SecureBranch_Python_Client.png)

## Configuration Backups

### Routers

- [R1-HQ](Configurations/Routers/R1-HQ.txt)
- [R2-BLR](Configurations/Routers/R2-BLR.txt)
- [R3-CHN](Configurations/Routers/R3-CHN.txt)

### Switches

- [SW1-HQ](Configurations/Switches/SW1-HQ.txt)
- [SW2-BLR](Configurations/Switches/SW2-BLR.txt)
- [SW3-CHN](Configurations/Switches/SW3-CHN.txt)

## Technical Documentation PDF

- [Open SecureBranch Technical Documentation](Documentation/SecureBranch_Technical_Documentation.pdf)

The PDF contains the detailed architecture, addressing plan, routing design, security implementation, Python monitoring description, packet-analysis context, validation outcomes and evidence index.


## Troubleshooting and Key Observations

| Symptom / observation | Explanation | Resolution or lesson |
|---|---|---|
| First ping may time out before later replies succeed | A device may need to resolve the destination MAC address using ARP before subsequent ICMP exchanges complete. | Repeat the ping and assess the sustained result; in this lab, the HQ server test completed with 4 replies received and 0% loss. |
| HQ server was not reachable after connecting it to SW1-HQ | The server-facing switch port Fa0/3 needed to be explicitly assigned to VLAN 10. | Configure Fa0/3 as an access port in VLAN 10, save the switch configuration, and verify the server address `192.168.10.100` from the HQ HR PC. |
| Windows monitor reports `WinError 10061` | The target host is reachable, but no service is accepting TCP connections on port 5000 (for example, the Kali server has been stopped). | Start or restart `python3 server.py` on Kali. The monitor should return to ONLINE after the next check. |
| Kali logs a monitoring connection with no payload | The monitor uses a TCP connection probe and closes the connection without sending application data. | This is expected. The server prints the monitoring-probe message when `recv()` returns no data. |
| `monitor.log` or `events.log` cannot be opened | The monitor uses relative paths under a folder named `logs`. Running the script from another working directory can make those paths unavailable. | Run the script from the `Python_Automation` directory and ensure the `logs` subfolder exists. |
| Windows cannot connect to Kali at port 5000 | The Host-only adapter may be disconnected or the server may be bound to a different address/interface. | Confirm Windows VMnet1 and Kali Host-only adapter are on the same `192.168.158.0/24` network, check Kali's Host-only IP, and confirm the server is listening on `192.168.158.128:5000`. |
| Packet Tracer packets do not appear in Kali Wireshark | Packet Tracer is a simulator and its internal simulation traffic is separate from VMware host network interfaces. | Use Packet Tracer simulation and screenshots for the Cisco topology; use Kali Wireshark for the separate real Windows-to-Kali Host-only test and Kali NAT exercises. |
| Kali shows NAT and Host-only addresses | Kali has two network adapters for different purposes. | Use `192.168.158.128` for the Windows Host-only Python test; `192.168.174.129` was the Kali NAT address used for internet connectivity and separate packet exercises. |

### Key observations from the completed tests

- The HQ server responded to four ICMP echo requests from the HQ HR PC: four received, zero lost, with an average reported round-trip time of 9 ms.
- The Finance-to-Sales test was blocked by the extended ACL, while the Finance-to-IT and HR-to-Sales test flows were allowed.
- The Windows monitor demonstrated the sequence ONLINE, OFFLINE after stopping the Kali server, and ONLINE after restarting it.
- The live TCP packet capture represents VMware Host-only traffic between Windows (`192.168.158.1`) and Kali (`192.168.158.128`), not the simulated Packet Tracer network.

## Repository Structure

The repository is organised to keep the simulation, device backups, executable scripts and evidence easy to navigate. The PCAPNG files are shown at the paths included in the current project archive; if you later move them into a `PCAP_Files` subfolder, update the links in this README to match.

```text
SecureBranch/
|-- README.md
|-- Network_Topology/
|   `-- SecureBranch.pkt
|-- Configurations/
|   |-- Routers/
|   |   |-- R1-HQ.txt
|   |   |-- R2-BLR.txt
|   |   `-- R3-CHN.txt
|   `-- Switches/
|       |-- SW1-HQ.txt
|       |-- SW2-BLR.txt
|       `-- SW3-CHN.txt
|-- Python_Automation/
|   |-- client.py
|   |-- server.py
|   |-- network_monitor.py
|   `-- logs/
|       |-- monitor.log
|       `-- events.log
|-- Screenshots/
|-- Packet_Analysis/
|   |-- 12F_SecureBranch_Live_TCP_Capture.pcapng
|   `-- Securebranch.pcapng
`-- Documentation/
    `-- SecureBranch_Technical_Documentation.pdf
```


## Limitations and Safe Publishing

- This is an educational lab, not a production deployment.
- Static routing is used; dynamic routing and automated failover are outside scope.
- The VMware Host-only Python lab is separate from the Cisco Packet Tracer simulation.
- The Python monitor is single-target and writes local text logs.
- Configuration backups must be reviewed and credential hashes or secrets redacted before a public push. In particular, inspect all six device files, including the updated `SW1-HQ.txt`, before publishing.
- Review PCAPNG contents for sensitive traffic or data before making the captures public.
- No IPsec site-to-site VPN or cloud implementation is included.
- Before making the repository public, remove or redact local username secret hashes and any other credential material in the router and switch configuration backups. Do not upload unrelated password or user lists.
- The supplied SW1-HQ.txt backup includes repeated CLI/configuration transcript content; clean it to one current running-config output before a public push. Preserve the Fa0/3 VLAN 10 assignment.
- Check that each linked file exists at the same relative path shown above. GitHub links are case-sensitive.

## Learning Outcomes

- Enterprise-style IPv4 addressing and VLAN segmentation
- Router-on-a-stick and static routing
- SSH-based device administration
- Switch port security and extended ACL policy enforcement
- Basic Python TCP sockets, exception handling and file logging
- Wireshark packet inspection and evidence management
- Technical documentation and GitHub project organization

---

**Project:** SecureBranch  
**Document:** Project README  
**Version:** 1.1  
**Date:** 5 December 2026
