
from scapy.all import rdpcap, IP, TCP, UDP
from pathlib import Path
import csv

base = Path("scenario-a/experiments/traffic_classification/pcap")
output = Path("scenario-a/experiments/traffic_classification/pcap/phase10_pcap_summary.csv")

files = {
    "TCP": base / "tcp_traffic.pcap",
    "UDP": base / "udp_traffic.pcap"
}

rows = []

for traffic_class, filepath in files.items():
    packets = rdpcap(str(filepath))

    protocol_packets = []
    for packet in packets:
        if IP not in packet:
            continue

        if traffic_class == "TCP" and TCP in packet:
            protocol_packets.append(packet)
        elif traffic_class == "UDP" and UDP in packet:
            protocol_packets.append(packet)

    sizes = [len(p[IP]) for p in protocol_packets]

    print(f"\n{traffic_class} PCAP ANALYSIS")
    print("File:", filepath)
    print("Total captured packets:", len(packets))
    print("Matching protocol packets:", len(protocol_packets))

    if protocol_packets:
        first = protocol_packets[0]
        transport = TCP if traffic_class == "TCP" else UDP

        print("Source IP:", first[IP].src)
        print("Destination IP:", first[IP].dst)
        print("Source port:", first[transport].sport)
        print("Destination port:", first[transport].dport)
        print("Minimum IP packet size:", min(sizes))
        print("Maximum IP packet size:", max(sizes))
        print("Average IP packet size:", round(sum(sizes) / len(sizes), 2))

        rows.append({
            "Traffic Class": traffic_class,
            "Total Captured": len(packets),
            "Matching Packets": len(protocol_packets),
            "Source IP": first[IP].src,
            "Destination IP": first[IP].dst,
            "Source Port": first[transport].sport,
            "Destination Port": first[transport].dport,
            "Minimum IP Size": min(sizes),
            "Maximum IP Size": max(sizes),
            "Average IP Size": round(sum(sizes) / len(sizes), 2)
        })

with output.open("w", newline="") as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print("\nSummary saved to:", output)
