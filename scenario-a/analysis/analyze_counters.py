
#!/usr/bin/env python3

import re
import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "udp_measurements"
RUN_DIR = EXPERIMENT_DIR / "run2"
OUTPUT_DIR = PROJECT_ROOT / "analysis"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def read_file(path):
    with open(path, "r") as file:
        return file.read()


def extract_flow_stats(text, switch):
    records = []

    for line in text.splitlines():
        if "priority=" not in line or "n_packets=" not in line:
            continue

        packets = re.search(r"n_packets=(\d+)", line)
        byte_count = re.search(r"n_bytes=(\d+)", line)
        priority = re.search(r"priority=(\d+)", line)
        in_port = re.search(r"in_port=(\d+)", line)
        destination = re.search(r"dl_dst=([0-9a-fA-F:]+)", line)
        actions = re.search(r"actions=(.*)", line)

        records.append({
            "switch": switch,
            "priority": int(priority.group(1)) if priority else 0,
            "in_port": int(in_port.group(1)) if in_port else "",
            "destination_mac": destination.group(1) if destination else "",
            "actions": actions.group(1) if actions else "",
            "packets": int(packets.group(1)) if packets else 0,
            "bytes": int(byte_count.group(1)) if byte_count else 0
        })

    return records


def extract_port_stats(text, switch):
    records = []
    current_record = None

    for line in text.splitlines():

        port_match = re.search(r"port\s+(\S+):", line)

        if port_match:
            current_record = {
                "switch": switch,
                "port": port_match.group(1)
            }

        if current_record is None:
            continue

        rx = re.search(
            r"rx pkts=(\d+), bytes=(\d+), drop=(\d+), errs=(\d+)",
            line
        )

        tx = re.search(
            r"tx pkts=(\d+), bytes=(\d+), drop=(\d+), errs=(\d+)",
            line
        )

        if rx:
            current_record.update({
                "rx_packets": int(rx.group(1)),
                "rx_bytes": int(rx.group(2)),
                "rx_drops": int(rx.group(3)),
                "rx_errors": int(rx.group(4))
            })

        if tx:
            current_record.update({
                "tx_packets": int(tx.group(1)),
                "tx_bytes": int(tx.group(2)),
                "tx_drops": int(tx.group(3)),
                "tx_errors": int(tx.group(4))
            })

            if "rx_packets" in current_record:
                records.append(current_record)
                current_record = None

    return records


def write_csv(filename, rows):
    if not rows:
        print(f"No records found for {filename}")
        return

    output_file = OUTPUT_DIR / filename

    with open(output_file, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys()
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Created: {filename} ({len(rows)} records)")


def main():

    flow_results = []
    port_results = []

    for switch in ("s1", "s2", "s3"):

        # Read flow snapshots
        before_flow = extract_flow_stats(
            read_file(RUN_DIR / f"before_flows_{switch}.txt"),
            switch
        )

        after_flow = extract_flow_stats(
            read_file(RUN_DIR / f"after_flows_{switch}.txt"),
            switch
        )

        if len(before_flow) != len(after_flow):
            raise ValueError(
                f"Flow record mismatch for {switch}: "
                f"{len(before_flow)} before, "
                f"{len(after_flow)} after"
            )

        # Calculate flow counter differences
        for before, after in zip(before_flow, after_flow):

            if (
                before["priority"] != after["priority"]
                or before["in_port"] != after["in_port"]
                or before["destination_mac"] != after["destination_mac"]
            ):
                raise ValueError(
                    f"Flow ordering or identity mismatch for {switch}"
                )

            flow_results.append({
                "switch": switch,
                "priority": after["priority"],
                "in_port": after["in_port"],
                "destination_mac": after["destination_mac"],
                "actions": after["actions"],
                "packet_delta": after["packets"] - before["packets"],
                "byte_delta": after["bytes"] - before["bytes"]
            })

        # Read port snapshots
        before_ports = extract_port_stats(
            read_file(RUN_DIR / f"before_ports_{switch}.txt"),
            switch
        )

        after_ports = extract_port_stats(
            read_file(RUN_DIR / f"after_ports_{switch}.txt"),
            switch
        )

        before_by_port = {row["port"]: row for row in before_ports}
        after_by_port = {row["port"]: row for row in after_ports}

        if before_by_port.keys() != after_by_port.keys():
            raise ValueError(
                f"Port mismatch between snapshots for {switch}"
            )

        # Calculate port counter differences
        for port in before_by_port:

            before = before_by_port[port]
            after = after_by_port[port]

            port_results.append({
                "switch": switch,
                "port": port,
                "rx_packet_delta": after["rx_packets"] - before["rx_packets"],
                "rx_byte_delta": after["rx_bytes"] - before["rx_bytes"],
                "rx_drop_delta": after["rx_drops"] - before["rx_drops"],
                "rx_error_delta": after["rx_errors"] - before["rx_errors"],
                "tx_packet_delta": after["tx_packets"] - before["tx_packets"],
                "tx_byte_delta": after["tx_bytes"] - before["tx_bytes"],
                "tx_drop_delta": after["tx_drops"] - before["tx_drops"],
                "tx_error_delta": after["tx_errors"] - before["tx_errors"]
            })

    # Export results
    write_csv("flow_counter_deltas.csv", flow_results)
    write_csv("port_counter_deltas.csv", port_results)

    print("\nAnalysis completed successfully.")
    print(f"Flow records: {len(flow_results)}")
    print(f"Port records: {len(port_results)}")


if __name__ == "__main__":
    main()

