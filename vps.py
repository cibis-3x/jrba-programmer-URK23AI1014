import argparse
import csv
import json
from pathlib import Path
import sys

import algorithms
import models


# AI-assisted (Gemini), checked by me
def load_bookings(path):
    """Load booking CSV rows into a Hub and a list of rejected row dicts."""
    hub = models.Hub("Tiruchirappalli")
    rejected = []

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        for line_no, raw_row in enumerate(reader, start=1):
            if line_no == 1:
                continue
            if not raw_row or all(cell.strip() == "" for cell in raw_row):
                continue

            row = [cell.strip() for cell in raw_row]
            if len(row) != 5:
                rejected.append(
                    {"line": line_no, "reason": f"Expected 5 columns, got {len(row)}"}
                )
                continue

            parcel_id, sender, destination, weight_str, service = row
            try:
                weight_kg = float(weight_str)
            except ValueError:
                rejected.append(
                    {"line": line_no, "reason": f"Invalid weight: {weight_str!r}"}
                )
                continue

            try:
                parcel = models.make_parcel(
                    parcel_id, sender, destination, weight_kg, service
                )
                hub.add(parcel)
            except ValueError as exc:
                rejected.append({"line": line_no, "reason": str(exc)})

    return hub, rejected


# AI-assisted (Gemini), checked by me
def _cmd_summary(args):
    """Run the summary subcommand."""
    hub, rejected = load_bookings(args.bookings)
    service_counts = {}
    for parcel in hub:
        service_counts[parcel.service] = service_counts.get(parcel.service, 0) + 1

    services_str = ", ".join(
        f"{svc}={service_counts[svc]}" for svc in sorted(service_counts)
    )
    print(f"Valid bookings: {len(hub)}")
    print(f"Rejected rows: {len(rejected)}")
    print(f"Total charge: Rs {hub.total_revenue()}")
    print(f"By service: {services_str}")
    return 0


# AI-assisted (Gemini), checked by me
def _cmd_export(args):
    """Run the export subcommand."""
    hub, rejected = load_bookings(args.bookings)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "valid_count": len(hub),
        "rejected": rejected,
        "total_charge": hub.total_revenue(),
        "parcels": [p.to_dict() for p in hub],
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"Wrote {args.output} ({len(hub)} parcels)")
    return 0


# AI-assisted (Gemini), checked by me
def _cmd_route(args):
    """Run the route subcommand."""
    with open(args.roads, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = [
            (row["from"].strip(), row["to"].strip(), int(row["km"].strip()))
            for row in reader
        ]

    graph = algorithms.build_graph(rows)
    try:
        total_km, path = algorithms.shortest_route(graph, args.origin, args.destination)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if total_km is None:
        print(f"No route from {args.origin} to {args.destination}")
    else:
        print(f"{' -> '.join(path)} ({total_km} km)")
    return 0


# AI-assisted (Gemini), checked by me
def main(argv=None):
    """CLI entry point for Vaigai Parcel Service."""
    parser = argparse.ArgumentParser(description="Vaigai Parcel Service CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_summary = subparsers.add_parser("summary", help="Show booking summary")
    p_summary.add_argument("bookings", help="Path to bookings CSV")
    p_summary.set_defaults(func=_cmd_summary)

    p_export = subparsers.add_parser("export", help="Export bookings to JSON")
    p_export.add_argument("bookings", help="Path to bookings CSV")
    p_export.add_argument("output", help="Path to output JSON file")
    p_export.set_defaults(func=_cmd_export)

    p_route = subparsers.add_parser("route", help="Find shortest route")
    p_route.add_argument("origin", help="Starting town")
    p_route.add_argument("destination", help="Destination town")
    p_route.add_argument("--roads", default="data/roads.csv", help="Path to roads CSV")
    p_route.set_defaults(func=_cmd_route)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except FileNotFoundError as exc:
        missing = exc.filename or getattr(args, "bookings", None) or args.roads
        print(f"Error: file not found: {missing}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
