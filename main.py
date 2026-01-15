import sys
import os
import argparse
import warnings
from GraphGUI import run_gui
from GraphCLI import run_cli
from GraphModule import DEAFULT_WIDTH

warnings.filterwarnings("ignore")
os.environ["QT_LOGGING_RULES"] = "*.debug=false"

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Graph scheduling tool")
    parser.add_argument("--file", help="Path to the file with graph edges")
    parser.add_argument(
        "--schedule", action="store_true", help="Compute and save schedule"
    )
    parser.add_argument(
        "--visualize", action="store_true", help="Save graph visualization"
    )
    parser.add_argument(
        "--processors",
        type=int,
        default=DEAFULT_WIDTH,
        help="Number of processors (maximum schedule width)",
    )
    parser.add_argument(
        "--graph_width",
        type=int,
        default=DEAFULT_WIDTH,
        help="Width of the parallel form",
    )
    parser.add_argument(
        "--delay_diff", type=int, default=1, help="Delay on different processors"
    )
    parser.add_argument(
        "--output_graph", default="graph.png", help="Filename for graph image"
    )
    parser.add_argument(
        "--output_schedule", default="schedule.csv", help="Filename for csv schedule"
    )

    if len(sys.argv) == 1:
        run_gui()
    else:
        args = parser.parse_args()
        run_cli(args)
