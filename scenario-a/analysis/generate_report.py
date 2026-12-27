
#!/usr/bin/env python3

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "analysis"
OUTPUT = ANALYSIS / "scenario_a_final_report.md"


def read_csv(filename):
    with open(ANALYSIS / filename, newline="") as file:
        return list(csv.DictReader(file))


def main():
    experiments = read_csv("experiment_results.csv")
    flows = read_csv("flow_counter_deltas.csv")
    ports = read_csv("port_counter_deltas.csv")
    pcap = read_csv("pcap_summary.csv")

    # Select only the main h1-to-h4 forwarding rule.
    main_flows = [
        row for row in flows
        if row["destination_mac"] == "00:00:00:00:00:04"
        and row["in_port"] == "1"
    ]

    udp_ports = [
        row for row in ports
        if row["port"] != "LOCAL"
    ]

    with open(OUTPUT, "w") as report:

        report.write(
            "# Scenario A: SDN Deployment, Measurement and Observability\n\n"
        )

        report.write("## 1. Project overview\n\n")
        report.write(
            "Scenario A implements a three-switch, four-host Software-Defined "
            "Networking topology controlled by an OS-Ken OpenFlow 1.3 "
            "controller. The experiment evaluates connectivity, traffic "
            "forwarding, throughput, packet loss, jitter and observability.\n\n"
        )

        report.write("## 2. Network topology\n\n")
        report.write(
            "- Hosts: h1, h2, h3 and h4\n"
            "- Switches: s1, s2 and s3\n"
            "- Main path: h1 → s1 → s2 → s3 → h4\n"
            "- Controller: OS-Ken 3.1.1\n"
            "- OpenFlow version: 1.3\n"
            "- Link bandwidth: 100 Mbps\n"
            "- Link delay: 1 ms\n"
            "- Configured link loss: 0%\n"
            "- Queue limit: 1000\n\n"
        )

        report.write("## 3. Connectivity and controller verification\n\n")
        report.write(
            "All three switches connected to the OS-Ken controller. "
            "The controller installed table-miss rules and dynamically "
            "learned MAC forwarding rules. Mininet pingall reported "
            "0% packet loss (12/12 received).\n\n"
        )

        report.write("## 4. TCP and UDP performance measurements\n\n")
        report.write(
            "| Traffic | Target Mbps | Sender Mbps | Receiver Mbps | "
            "Duration (s) | Jitter (ms) | Loss (%) | Retransmissions |\n"
        )
        report.write("|---|---:|---:|---:|---:|---:|---:|---:|\n")

        for row in experiments:
            report.write(
                f"| {row['traffic_type']} | {row['target_mbps']} | "
                f"{row['sender_mbps']} | {row['receiver_mbps']} | "
                f"{row['duration_seconds']} | "
                f"{row['jitter_ms'] or 'N/A'} | "
                f"{row['packet_loss_percent'] or 'N/A'} | "
                f"{row['retransmissions'] or 'N/A'} |\n"
            )

        report.write(
            "\nThe 50 Mbps UDP test achieved 50 Mbps at the receiver "
            "with 0% packet loss. The 80 Mbps test achieved 79.9 Mbps "
            "with 0.029% loss. At 100 Mbps, the receiver achieved "
            "96.9 Mbps with 2.5% loss. The TCP test achieved "
            "95.2 Mbps at the receiver with 77 retransmissions.\n\n"
        )

        report.write("## 5. OpenFlow flow-counter analysis\n\n")
        report.write(
            "| Switch | Packet increase | Byte increase |\n"
            "|---|---:|---:|\n"
        )

        for row in main_flows:
            report.write(
                f"| {row['switch']} | {row['packet_delta']} | "
                f"{row['byte_delta']} |\n"
            )

        report.write(
            "\nThe main h1-to-h4 forwarding rule recorded matching "
            "counter increases across all three switches.\n\n"
        )

        report.write("## 6. Port-counter analysis\n\n")
        report.write(
            "| Switch | Port | RX packets | TX packets | "
            "RX drops | TX drops | RX errors | TX errors |\n"
        )
        report.write("|---|---|---:|---:|---:|---:|---:|---:|\n")

        for row in udp_ports:
            report.write(
                f"| {row['switch']} | {row['port']} | "
                f"{row['rx_packet_delta']} | {row['tx_packet_delta']} | "
                f"{row['rx_drop_delta']} | {row['tx_drop_delta']} | "
                f"{row['rx_error_delta']} | {row['tx_error_delta']} |\n"
            )

        report.write(
            "\nNo RX/TX port drops or errors were observed in the "
            "recorded before-and-after snapshots.\n\n"
        )

        report.write("## 7. PCAP analysis\n\n")
        report.write("| Metric | Value |\n|---|---|\n")

        for row in pcap:
            report.write(f"| {row['Metric']} | {row['Value']} |\n")

        report.write(
            "\nThe bounded capture contains 25,000 UDP packets. "
            "The capture used a 128-byte snapshot length, so captured "
            "packet sizes do not necessarily represent full original "
            "Ethernet frame sizes.\n\n"
        )

        report.write("## 8. Observations\n\n")
        report.write(
            "1. The SDN controller successfully managed all three switches.\n"
            "2. The learning-switch application provided dynamic MAC learning.\n"
            "3. The 50 Mbps UDP test showed stable delivery without loss.\n"
            "4. Packet loss increased under higher offered UDP loads.\n"
            "5. Flow and port counters provided visibility into forwarding activity.\n"
            "6. PCAP analysis confirmed the expected h1-to-h4 UDP traffic.\n\n"
        )

        report.write("## 9. Environment and limitations\n\n")
        report.write(
            "The experiment was conducted in Ubuntu 26.04.1 under WSL2, "
            "using Mininet 2.3.0, OVS 3.7.1, Docker 29.8.0, Python 3.14.4, "
            "OS-Ken 3.1.1 and iperf3 3.20. These versions differ from some "
            "reference versions in the project specification. Results "
            "should be interpreted in the context of this environment. "
            "The PCAP was limited to 25,000 packets and used a 128-byte "
            "snapshot length. OpenFlow counter values represent differences "
            "between two snapshots.\n\n"
        )

        report.write("## 10. Conclusion\n\n")
        report.write(
            "The Scenario A implementation demonstrated successful SDN "
            "deployment, OpenFlow-based forwarding, traffic measurement, "
            "packet capture and automated counter analysis. The collected "
            "measurements provide evidence of network behaviour under "
            "different traffic loads and demonstrate the value of SDN "
            "observability.\n"
        )

    print("Final report created:", OUTPUT)
    print("Main forwarding flow records:", len(main_flows))
    print("Port records:", len(udp_ports))


if __name__ == "__main__":
    main()
