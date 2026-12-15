import csv
import os

from algorithms import format_num

def format_step_table(result):

    lines = [
        f"=== Step Table: {result['name']} ===",
        f"Path: {' -> '.join(result['path']) if result['found'] else 'No path found'}",
        f"Total Cost: {format_num(result['path_cost'])} | Expanded Nodes: {result['expanded_nodes']} | Time: {result['time_ms']:.3f} ms",
        "",
        f"{'Step':<5} {'Expanded':<16} {'g':>6} {'h':>6} {'f':>6}  {'Added':<22} {'Explored Set':<28} {'Frontier'}",
        "-" * 130,
    ]

    for s in result["steps"]:
        added_str = ", ".join(s["added"]) if s["added"] else "-"
        explored_str = ", ".join(s["explored"])
        frontier_str = ", ".join(s["frontier"]) if s["frontier"] else "[]"
        note_str = f"  [{s['note']}]" if s["note"] else ""
        lines.append(
            f"{s['step']:<5} {s['expanded']:<16} "
            f"{format_num(s['g']):>6} {format_num(s['h']):>6} {format_num(s['f']):>6}  "
            f"{added_str:<22} {explored_str:<28} {frontier_str}{note_str}"
        )

    return "\n".join(lines)

def format_comparison_table(results):

    header = (
        f"{'Algorithm':<20} {'Found':<6} {'Cost':>8} "
        f"{'Expanded':>10} {'Time (ms)':>11}  {'Optimality':<20} {'Path'}"
    )
    divider = "-" * len(header)
    lines = [header, divider]

    for r in results:
        found_str = "Yes" if r["found"] else "No"
        path_str = " -> ".join(r["path"]) if r["found"] else "-"
        lines.append(
            f"{r['name']:<20} {found_str:<6} {format_num(r['path_cost']):>8} "
            f"{r['expanded_nodes']:>10} {r['time_ms']:>11.3f}  {r['optimality']:<20} {path_str}"
        )

    return "\n".join(lines)

def export_step_table(result, file_path):

    resolved = os.path.abspath(file_path)
    parent = os.path.dirname(resolved)
    if parent:
        os.makedirs(parent, exist_ok=True)

    ext = os.path.splitext(resolved)[1].lower()
    if ext == ".csv":
        with open(resolved, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(
                ["Step", "Expanded", "g(n)", "h(n)", "f(n)", "Added Children", "Explored Set", "Frontier", "Note"]
            )
            for s in result["steps"]:
                writer.writerow([
                    s["step"],
                    s["expanded"],
                    format_num(s["g"]),
                    format_num(s["h"]),
                    format_num(s["f"]),
                    ", ".join(s["added"]),
                    ", ".join(s["explored"]),
                    " | ".join(s["frontier"]),
                    s["note"],
                ])
    else:
        with open(resolved, "w", encoding="utf-8") as f:
            f.write(format_step_table(result) + "\n")

    return resolved
