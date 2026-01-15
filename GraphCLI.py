import os
from datetime import datetime
from GraphTools import load_edges_from_file, save_schedule_to_csv, visualize_graph
from GraphModule import OperationGraph, schedule


def create_output_directory(base="results"):
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    directory = os.path.join(base, f"run_{timestamp}")
    os.makedirs(directory, exist_ok=True)
    return directory


def run_cli(args):
    edges = load_edges_from_file(args.file)
    graph = OperationGraph(edges)

    output_dir = create_output_directory()
    print(f"[INFO] Результати буде збережено у: {output_dir}")

    if args.schedule:
        schedule_graph = schedule(graph, args.processors, delay_diff=args.delay_diff)
        schedule_path = os.path.join(output_dir, args.output_schedule)
        save_schedule_to_csv(schedule_graph, schedule_path)
        print(f"[✓] Розклад збережено у: {schedule_path}")

    if args.visualize:
        graph_path = os.path.join(output_dir, args.output_graph)
        visualize_graph(graph, filename=graph_path, max_per_level=args.graph_width)
        print(f"[✓] Зображення графа збережено у: {graph_path}")
