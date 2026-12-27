
#!/usr/bin/env python3

import csv
from collections import Counter
from pathlib import Path
from scapy.all import PcapReader, IP, UDP, TCP

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PCAP_FILE = (
    PROJECT_ROOT
    / "experiments"
    / "udp_measurements"
    / "run2"
    / "udp_50mbps.pcap"
)

OUTPUT_DIR = PROJECT_ROOT / "analysis"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SUMMARY_FILE = OUTPUT_DIR / "pcap_summary.csv"
PACKET_FILE = OUTPUT_DIR / "pcap_packet_details.csv"


def main():

    total_packets = 0
    udp_packets = 0
    tcp_packets = 0
    other_packets = 0

    source_ips = Counter()
    destination_ips = Counter()
    source_ports = Counter()
    destination_ports = Counter()
    packet_sizes = Counter()

    total_packet_bytes = 0

    with PcapReader(str(PCAP_FILE)) as capture:
        with open(PACKET_FILE, "w", newline="") as file:

            writer = csv.writer(file)

            writer.writerow([
                "packet_number",
                "source_ip",
                "destination_ip",
                "protocol",
                "source_port",
                "destination_port",
                "packet_size_bytes"
            ])

            for packet in capture:

                total_packets += 1
                packet_size = len(packet)
                total_packet_bytes += packet_size
                packet_sizes[packet_size] += 1

                src_ip = ""
                dst_ip = ""
                protocol = "OTHER"
                src_port = ""
                dst_port = ""

                if IP in packet:

                    src_ip = packet[IP].src
                    dst_ip = packet[IP].dst

                    source_ips[src_ip] += 1
                    destination_ips[dst_ip] += 1

                    if UDP in packet:

                        protocol = "UDP"
                        udp_packets += 1

                        src_port = packet[UDP].sport
                        dst_port = packet[UDP].dport

                        source_ports[src_port] += 1
                        destination_ports[dst_port] += 1

                    elif TCP in packet:

                        protocol = "TCP"
                        tcp_packets += 1

                    else:
                        other_packets += 1

                else:
                    other_packets += 1

                writer.writerow([
                    total_packets,
                    src_ip,
                    dst_ip,
                    protocol,
                    src_port,
                    dst_port,
                    packet_size
                ])

    summary_rows = [
        ["Metric", "Value"],
        ["PCAP file", str(PCAP_FILE.name)],
        ["Total captured packets", total_packets],
        ["UDP packets", udp_packets],
        ["TCP packets", tcp_packets],
        ["Other packets", other_packets],
        ["Total captured bytes", total_packet_bytes],
        ["Unique source IPs", len(source_ips)],
        ["Unique destination IPs", len(destination_ips)],
        ["Most common packet size (bytes)",
         packet_sizes.most_common(1)[0][0] if packet_sizes else 0],
        ["Most common UDP source port",
         source_ports.most_common(1)[0][0] if source_ports else "N/A"],
        ["Most common UDP destination port",
         destination_ports.most_common(1)[0][0] if destination_ports else "N/A"]
    ]

    with open(SUMMARY_FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerows(summary_rows)

    print("\nPCAP ANALYSIS COMPLETED")
    print("-----------------------")
    print("Total packets:", total_packets)
    print("UDP packets:", udp_packets)
    print("TCP packets:", tcp_packets)
    print("Other packets:", other_packets)
    print("Total captured bytes:", total_packet_bytes)
    print("Source IPs:", dict(source_ips))
    print("Destination IPs:", dict(destination_ips))
    print("UDP destination ports:", dict(destination_ports))
    print("\nCreated:", SUMMARY_FILE.name)
    print("Created:", PACKET_FILE.name)


if __name__ == "__main__":
    main()
