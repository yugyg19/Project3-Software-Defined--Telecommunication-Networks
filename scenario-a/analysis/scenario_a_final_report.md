# Scenario A: SDN Deployment, Measurement and Observability

## 1. Project Overview

Scenario A implements a Software-Defined Networking (SDN) environment consisting of four hosts and three OpenFlow switches controlled by an OS-Ken controller.

The experiment demonstrates SDN deployment, centralized network control, dynamic MAC learning, traffic forwarding, TCP and UDP performance measurement, packet capture, traffic classification and OpenFlow-based network observability.

The main objectives are:

- Deploy an SDN network using Mininet and Open vSwitch.
- Establish communication between network hosts.
- Implement an OpenFlow 1.3 controller using OS-Ken.
- Measure TCP and UDP network performance.
- Monitor OpenFlow flow and port counters.
- Capture and analyze network traffic using PCAP files.
- Classify TCP and UDP traffic and install differentiated forwarding rules.

## 2. Network Topology

The experimental topology consists of four hosts connected through three OpenFlow switches.

### 2.1 Network Components

| Component | Configuration |
|---|---|
| Hosts | h1, h2, h3 and h4 |
| Switches | s1, s2 and s3 |
| Controller | OS-Ken 3.1.1 |
| OpenFlow version | OpenFlow 1.3 |
| Main traffic path | h1 → s1 → s2 → s3 → h4 |
| Network topology | Linear three-switch topology |
| Host addressing | 10.0.0.1–10.0.0.4 |
| Link bandwidth | 100 Mbps |
| Link delay | 1 ms |
| Configured link loss | 0% |
| Queue limit | 1000 |

### 2.2 Host IP Addressing

| Host | IP Address |
|---|---|
| h1 | 10.0.0.1/24 |
| h2 | 10.0.0.2/24 |
| h3 | 10.0.0.3/24 |
| h4 | 10.0.0.4/24 |

The main communication path for performance testing was from h1 to h4 through s1, s2 and s3.

## 3. Controller Deployment and Connectivity Verification

The SDN controller was implemented using OS-Ken with OpenFlow 1.3 support.

The controller performed the following functions:

1. Established connections with all three OpenFlow switches.
2. Installed table-miss flow entries.
3. Learned source MAC addresses dynamically.
4. Forwarded packets based on learned MAC addresses.
5. Installed forwarding rules for known destinations.
6. Processed packets received through OpenFlow Packet-In messages.

All three switches successfully connected to the controller.

Network connectivity was verified using the Mininet `pingall` command.

**Connectivity test result:**

| Parameter | Result |
|---|---|
| Total communication tests | 12 |
| Successful communications | 12 |
| Failed communications | 0 |
| Packet loss | 0% |

The result was 0% packet loss (12/12 received), confirming successful communication between all four hosts.

## 4. TCP and UDP Performance Measurements

TCP and UDP performance tests were conducted using iperf3 between h1 and h4.

The tests evaluated throughput, packet loss, jitter and TCP retransmissions under different traffic loads.

### 4.1 TCP and UDP Results

| Traffic | Target Mbps | Sender Mbps | Receiver Mbps | Duration (s) | Jitter (ms) | Loss (%) | Retransmissions |
|---|---:|---:|---:|---:|---:|---:|---:|
| TCP | 100 | 100 | 95.2 | 20 | N/A | N/A | 77 |
| UDP | 50 | 50 | 50 | 20 | 0.008 | 0 | 0 |
| UDP | 80 | 80 | 79.9 | 20 | 0.025 | 0.029 | 0 |
| UDP | 100 | 100 | 96.9 | 20 | 0.032 | 2.5 | 0 |

### 4.2 Performance Analysis

The 50 Mbps UDP test achieved the target throughput of 50 Mbps at the receiver with no packet loss.

At 80 Mbps, the receiver achieved 79.9 Mbps with 0.029% packet loss.

At 100 Mbps, the receiver achieved 96.9 Mbps with 2.5% packet loss, indicating increased packet loss under higher offered traffic loads.

The TCP test achieved 95.2 Mbps receiver throughput with 77 retransmissions.

These results demonstrate the network's performance under different traffic conditions.

## 5. OpenFlow Flow-Counter Analysis

OpenFlow flow counters were collected from all three switches using Open vSwitch monitoring commands.

The counter measurements included packet counts and transmitted bytes for the main h1-to-h4 forwarding flow.

### 5.1 Flow Counter Results

| Switch | Packet Increase | Byte Increase |
|---|---:|---:|
| s1 | 86,348 | 128,634,744 |
| s2 | 86,348 | 128,634,744 |
| s3 | 86,348 | 128,634,744 |

The main forwarding flow recorded matching packet and byte counter increases across all three switches.

This confirms that traffic traversed the intended three-switch path.

## 6. Port-Counter Analysis

Port-level statistics were collected from the Open vSwitch bridges.

The measurements included received packets, transmitted packets, packet drops and errors.

### 6.1 Port Counter Results

| Switch | Port | RX Packets | TX Packets | RX Drops | TX Drops | RX Errors | TX Errors |
|---|---|---:|---:|---:|---:|---:|---:|
| s1 | 1 | 86,348 | 16 | 0 | 0 | 0 | 0 |
| s1 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| s1 | 3 | 16 | 86,348 | 0 | 0 | 0 | 0 |
| s2 | 1 | 86,348 | 16 | 0 | 0 | 0 | 0 |
| s2 | 2 | 16 | 86,348 | 0 | 0 | 0 | 0 |
| s3 | 1 | 86,348 | 16 | 0 | 0 | 0 | 0 |
| s3 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| s3 | 3 | 16 | 86,348 | 0 | 0 | 0 | 0 |

No RX/TX port drops or errors were observed in the recorded baseline and final snapshots.

The port counters provided additional information about packet forwarding through the network.

## 7. PCAP Analysis – Initial UDP Experiment

Packet capture was performed using tcpdump to collect network traffic for further analysis.

A bounded capture of 25,000 packets was collected during the 50 Mbps UDP experiment.

### 7.1 PCAP Results

| Metric | Value |
|---|---|
| PCAP file | udp_50mbps.pcap |
| Total captured packets | 25,000 |
| UDP packets | 25,000 |
| TCP packets | 0 |
| Other packets | 0 |
| Total captured bytes | 3,199,836 |
| Unique source IPs | 2 |
| Unique destination IPs | 2 |
| Most common packet size | 128 bytes |
| Most common UDP source port | 51701 |
| Most common UDP destination port | 5201 |

The PCAP analysis confirmed the presence of UDP traffic between the expected network hosts.

The capture used a 128-byte snapshot length. Therefore, the captured packet sizes do not necessarily represent the complete original Ethernet frame sizes.

## 8. Traffic Classification and Differentiated SDN Forwarding

The learning-switch controller was extended to identify and classify IPv4 traffic based on transport-layer protocol information.

The controller inspected IPv4, TCP and UDP headers to identify the traffic class.

The classification process used:

- Source IP address.
- Destination IP address.
- IP protocol number.
- Source transport port.
- Destination transport port.

The controller classified TCP, UDP and other IPv4 traffic.

### 8.1 Traffic Classification Results

| Traffic Class | Source IP | Destination IP | Destination Port | Classification |
|---|---|---|---:|---|
| TCP | 10.0.0.1 | 10.0.0.4 | 5201 | Successful |
| UDP | 10.0.0.1 | 10.0.0.4 | 5201 | Successful |

Controller logs confirmed successful TCP and UDP classification on switches s1, s2 and s3.

ICMP packets generated during connectivity testing were identified as OTHER traffic.

### 8.2 Differentiated OpenFlow Forwarding Rules

After identifying the traffic class, the controller installed separate OpenFlow forwarding entries.

| Traffic Class | IP Protocol Number | OpenFlow Priority |
|---|---:|---:|
| TCP | 6 | 20 |
| UDP | 17 | 30 |

The TCP rules matched:

- Ingress port.
- IPv4 source and destination addresses.
- TCP source and destination ports.

The UDP rules matched:

- Ingress port.
- IPv4 source and destination addresses.
- UDP source and destination ports.

Flow-table inspection confirmed the presence of TCP priority-20 and UDP priority-30 entries on all three switches.

These rules demonstrate differentiated forwarding based on traffic class. They use separate match fields and priorities but do not implement bandwidth reservation, QoS scheduling or separate queue allocation.

### 8.3 Additional TCP and UDP Performance Validation

Additional 10-second iperf3 tests were conducted to validate the classification implementation.

| Traffic | Target Rate (Mbps) | Sender Rate (Mbps) | Receiver Rate (Mbps) | Duration (s) | Jitter (ms) | Packet Loss | Retransmissions |
|---|---:|---:|---:|---:|---:|---:|---:|
| TCP | 100 | 101 | 95.0 | 10 | N/A | N/A | 1 |
| UDP | 50 | 50 | 50 | 10 | 0.017 | 0% | 0 |

The TCP test achieved 95.0 Mbps receiver throughput and recorded one retransmission.

The UDP test achieved 50 Mbps receiver throughput, with 0.017 ms jitter and no lost datagrams (0/43,167).

### 8.4 TCP and UDP Packet Capture Analysis

Separate packet captures were collected for TCP and UDP traffic using tcpdump.

Each capture was limited to 10,000 packets and analyzed using Python and Scapy.

| Metric | TCP | UDP |
|---|---:|---:|
| Total captured packets | 10,000 | 10,000 |
| Matching protocol packets | 10,000 | 10,000 |
| Source IP | 10.0.0.1 | 10.0.0.1 |
| Destination IP | 10.0.0.4 | 10.0.0.4 |
| Source port | 34304 | 53899 |
| Destination port | 5201 | 5201 |
| Minimum IP packet size | 52 bytes | 32 bytes |
| Maximum IP packet size | 114 bytes | 114 bytes |
| Average IP packet size | 85.87 bytes | 113.98 bytes |

The PCAP analysis confirmed the expected transport protocols, IP addresses and port numbers.

The two captures provide packet-level evidence supporting the controller's traffic classification results.

### 8.5 Phase 10 Observations

1. The controller successfully identified TCP and UDP traffic.
2. Separate class-specific forwarding rules were installed.
3. TCP priority-20 and UDP priority-30 rules were verified on all three switches.
4. Controller logs confirmed classification across the three-switch topology.
5. Packet captures provided additional evidence of TCP and UDP traffic.
6. Performance measurements confirmed successful forwarding of both traffic classes.
7. The experiment demonstrated protocol-based traffic classification and differentiated SDN forwarding.

## 9. Overall Observations

1. The OS-Ken controller successfully managed all three OpenFlow switches.
2. The learning-switch application provided dynamic MAC learning and forwarding.
3. All four hosts achieved successful network connectivity.
4. The 50 Mbps UDP experiment demonstrated stable delivery without packet loss.
5. Packet loss increased under higher offered UDP loads.
6. OpenFlow flow counters provided visibility into forwarding activity.
7. Port counters provided information about received and transmitted packets.
8. PCAP analysis confirmed the expected network traffic.
9. TCP and UDP traffic were successfully classified by the extended controller.
10. Differentiated OpenFlow rules were installed according to transport protocol.

## 10. Environment and Limitations

The experiment was conducted using the following software and environment:

| Component | Version / Configuration |
|---|---|
| Operating system | Ubuntu 26.04.1 LTS |
| Environment | WSL2 |
| Mininet | 2.3.0 |
| Open vSwitch | 3.7.1 |
| Docker | 29.8.0 |
| Python | 3.14.4 |
| OS-Ken | 3.1.1 |
| iperf3 | 3.20 |
| tcpdump | 4.99.6 |
| Scapy | 2.7.0 |

The installed software versions differ from some reference versions specified in the project environment.

The following limitations should be considered:

1. The experiments were conducted in a WSL2 virtualized environment.
2. The PCAP captures were limited to 10,000 or 25,000 packets depending on the experiment.
3. A 128-byte snapshot length was used for the captures.
4. OpenFlow counter values depend on the measurement interval and traffic generated between snapshots.
5. TCP and UDP rules use differentiated matching and priorities, but no bandwidth reservation or QoS queue scheduling was configured.

The experimental results should therefore be interpreted within the limits of the implemented topology and software environment.

## 11. Conclusion

Scenario A successfully demonstrated the deployment and operation of a Software-Defined Networking environment using Mininet, Open vSwitch and an OS-Ken controller.

The implementation established communication between four hosts through three OpenFlow switches and demonstrated dynamic MAC learning and packet forwarding.

TCP and UDP performance experiments were conducted to evaluate throughput, packet loss, jitter and retransmissions. OpenFlow flow and port counters provided additional visibility into network activity.

Packet captures were collected using tcpdump and analyzed using Python and Scapy.

The controller was subsequently extended to classify TCP and UDP traffic using transport-layer information and install differentiated OpenFlow forwarding rules based on traffic class.

The results demonstrate successful SDN deployment, traffic measurement, packet-level analysis, protocol-based classification and differentiated forwarding.

Overall, Scenario A fulfilled the main objectives of SDN deployment, measurement, traffic classification and network observability.
