import csv
import matplotlib.pyplot as plt
import networkx as nx
from GraphModule import compute_positions, DEAFULT_WIDTH


def load_edges_from_file(filepath):
    edges = []
    with open(filepath, "r") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) == 2:
                edges.append((parts[0], parts[1]))
    return edges


def convert_schedule_for_display(schedule):
    data = []
    max_time = max(schedule.keys())
    all_procs = set()

    for time, procs in schedule.items():
        all_procs.update(procs.keys())

    processor_count = max(all_procs) + 1
    time_slots = max_time + 1

    data = [["" for _ in range(time_slots)] for _ in range(processor_count)]

    for time, procs in schedule.items():
        for proc, node in procs.items():
            data[proc][time] = node.name

    return data


def save_schedule_to_csv(schedule, filepath):
    data = convert_schedule_for_display(schedule)

    with open(filepath, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        time_headers = [f"Time {i + 1}" for i in range(len(data[0]))]
        writer.writerow(["Processors\\Time"] + time_headers)

        for proc_idx, row in enumerate(data):
            writer.writerow([f"P{proc_idx + 1}"] + row)


def visualize_graph(graph, filename=None, max_per_level=DEAFULT_WIDTH):
    G = nx.DiGraph()
    for node in graph.nodes.values():
        for succ in node.successors:
            G.add_edge(node.name, succ)

    pos = compute_positions(graph, max_per_level=max_per_level)

    plt.figure(figsize=(19, 10))
    nx.draw(
        G,
        pos,
        with_labels=True,
        node_color="lightblue",
        node_size=2000,
        arrows=True,
        font_size=12,
    )

    plt.title("Граф із рівневим розташуванням")
    plt.axis("off")

    if filename:
        plt.savefig(filename, bbox_inches="tight")
        plt.clf()
    else:
        plt.show()
