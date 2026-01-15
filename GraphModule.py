from collections import defaultdict
import networkx as nx

DEAFULT_WIDTH = 64


class OperationNode:
    def __init__(self, name):
        self.name = name
        self.predecessors = set()
        self.successors = set()
        self.start_time = None
        self.processor = None

    def __repr__(self):
        return f"{self.name}(p{self.processor})"


class OperationGraph:
    def __init__(self, edges):
        self.nodes = {}
        for u, v in edges:
            if u not in self.nodes:
                self.nodes[u] = OperationNode(u)
            if v not in self.nodes:
                self.nodes[v] = OperationNode(v)

            self.nodes[u].successors.add(v)
            self.nodes[v].predecessors.add(u)


def schedule(graph, num_processors=DEAFULT_WIDTH, delay_same=1, delay_diff=1):
    schedule = defaultdict(dict)
    unscheduled = set(graph.nodes.values())

    while unscheduled:
        ready = [
            node
            for node in unscheduled
            if all(
                graph.nodes[pred].start_time is not None for pred in node.predecessors
            )
        ]

        slots = []
        for node in ready:
            best_time = float("inf")
            best_proc = None
            for proc in range(num_processors):
                earliest = 0
                for pred_name in node.predecessors:
                    pred = graph.nodes[pred_name]
                    delay = delay_same if pred.processor == proc else delay_diff
                    earliest = max(earliest, pred.start_time + delay)
                t = earliest
                while t in schedule and proc in schedule[t]:
                    t += 1
                if t < best_time:
                    best_time = t
                    best_proc = proc
            slots.append((best_time, best_proc, node))

        slots.sort(key=lambda x: (x[0], x[1]))
        assigned_procs = set()
        for t, proc, node in slots:
            if proc in assigned_procs:
                continue
            if t in schedule and proc in schedule[t]:
                continue
            node.start_time = t
            node.processor = proc
            schedule[t][proc] = node
            unscheduled.remove(node)
            assigned_procs.add(proc)

    return schedule


def compute_positions(graph, max_per_level=DEAFULT_WIDTH):
    G = nx.DiGraph()
    for node in graph.nodes.values():
        for succ in node.successors:
            G.add_edge(node.name, succ)

    base_levels = {}
    for node in nx.topological_sort(G):
        preds = list(G.predecessors(node))
        base_levels[node] = max([base_levels[p] for p in preds], default=-1) + 1

    grouped = defaultdict(list)
    for node, lvl in base_levels.items():
        grouped[lvl].append(node)

    used_levels = set()
    final_positions = {}

    def find_free_level(start_level):
        lvl = start_level
        while lvl in used_levels:
            lvl += 1
        return lvl

    y_step = 1.5
    for base_lvl in sorted(grouped.keys()):
        nodes = grouped[base_lvl]
        for i in range(0, len(nodes), max_per_level):
            block = nodes[i : i + max_per_level]
            level_for_block = find_free_level(base_lvl)
            used_levels.add(level_for_block)

            y_start = -(len(block) - 1) / 2 * y_step
            x = -level_for_block
            for j, node in enumerate(block):
                final_positions[node] = (-x, y_start + j * y_step)

    return final_positions
