# Graph Scheduling & Visualization Tool

This application is designed for working with Directed Acyclic Graphs (DAGs) representing operation flows. It allows users to visualize graphs in a parallel tiered form and calculate optimal execution schedules across multiple processors while accounting for inter-processor communication delays.

---

## 🌟 Key Features

* **Graph Visualization**: Generates a tiered layout (parallel form) of the graph with adjustable tier width.
* **Processor Scheduling**: Calculates operation start times and processor assignments based on dependencies.
* **Delay Modeling**: Supports accounting for communication delays when tasks are moved between different processors.
* **Dual Interaction Modes**:
    * **GUI (Graphical User Interface)**: A user-friendly PySide6 interface for interactive graph creation and analysis.
    * **CLI (Command Line Interface)**: A robust terminal interface for automated processing and batch runs.
* **Data Export**: Results can be saved as PNG images for visualizations and CSV files for scheduling tables.

---

## 🛠 Tech Stack

* **Language**: Python 3.x.
* **Core Libraries**:
    * `NetworkX`: Used for graph topology management and topological sorting.
    * `Matplotlib`: Handles the rendering and saving of graph visualizations.
    * `PySide6`: Provides the cross-platform graphical user interface.

---

## Usage

### Graphical User Interface (GUI)
* The GUI allows you to load a graph from a file, enter edges manually, configure scheduling parameters, and save results.

### Command Line Interface (CLI)
You can run the tool directly from the terminal using various arguments:
* `python main.py --file <path> --visualize --schedule`
* `--file`: Path to the text file containing graph edges.
* `--visualize`: Generates and saves a visualization of the graph.
* `--schedule`: Calculates and saves the processor schedule to a CSV file.
* `--processors`: Sets the maximum number of available processors (default is 64).
* `--delay_diff`: Sets the delay for data transfer between different processors (default is 1).
* `--output_graph` and `--output_schedule`: Custom filenames for the output results.

---

## Project Structure

* **main.py**: The entry point of the application that handles command-line arguments and chooses between GUI or CLI modes.
* **GraphModule.py**: Contains the core logic, including the `OperationGraph` and `OperationNode` classes, the scheduling algorithm, and tier-based position calculations.
* **GraphGUI.py**: Implements the graphical interface using PySide6, including dialogs for manual input and schedule tables.
* **GraphCLI.py**: Manages the execution flow for the command-line interface and creates timestamped directories for results.
* **GraphTools.py**: Provides utility functions for file I/O, converting schedule data for display, and rendering graphs with Matplotlib.

---

## Input Format Example

The program expects a text file where each line represents a directed edge between two nodes, separated by a space:
```text
Task1 Task2
Task2 Task3
Task1 Task3
```

---

## License
This project is open-source and available under the MIT License.
