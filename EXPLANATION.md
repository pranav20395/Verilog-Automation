# Code Explanation for ASIC Design Automation Flow

This document provides a detailed explanation of the code within the `chip_project` repository, which automates a basic ASIC (Application-Specific Integrated Circuit) design flow. It covers the main Python script, the Verilog design files, and the project's README.

## 1. Overall Purpose

The `run_flow.py` script orchestrates the process of taking a digital circuit description (in Verilog) through key stages of ASIC design:
*   **Synthesis**: Translating the Verilog code into a gate-level netlist.
*   **Place and Route (Physical Design)**: Arranging the gates on a silicon die and connecting them.
*   **Analysis**: Extracting and presenting performance metrics like area and timing delay.

It's designed to be easily extensible, automatically processing any Verilog files placed in the `designs/` directory.

## 2. Key Functions in `chip_project/run_flow.py`

### a. `synthesize(verilog_file)`

*   **Purpose**: This function performs logic synthesis using the Yosys Open Synthesis Suite. Synthesis converts the high-level Verilog description into a technology-independent gate-level netlist.
*   **Process**:
    1.  It extracts the top module name from the Verilog file.
    2.  It generates a Yosys script (`synth.ys`) on the fly. This script instructs Yosys to:
        *   Read the input Verilog file.
        *   Perform synthesis (`synth -top {top_module}`).
        *   Write the synthesized netlist to a JSON file (`.json`).
        *   Provide statistics (`stat`).
    3.  It executes Yosys using `subprocess.run()`, passing the generated script.

### b. `run_openlane(design_folder)`

*   **Purpose**: This function executes the OpenLane physical design flow. OpenLane is an automated RTL-to-GDSII flow for ASIC design, handling steps like floorplanning, power planning, placement, clock tree synthesis, routing, and GDSII stream out.
*   **Process**:
    1.  It runs OpenLane within a Docker container. This ensures a consistent environment and simplifies tool setup.
    2.  It mounts the current working directory (`os.getcwd()`) into the Docker container at `/openlane`, allowing OpenLane to access the design files.
    3.  It calls `flow.tcl` inside the Docker container, specifying the `design_folder` as the input.

### c. `parse_report(report_path)`

*   **Purpose**: After OpenLane completes, it generates various reports. This function specifically parses the `final_summary_report.csv` to extract critical metrics: total area and timing slack.
*   **Process**:
    1.  It checks if the report file exists.
    2.  It uses the `pandas` library to read the CSV file into a DataFrame.
    3.  It extracts the 'Total area (µm^2)' and 'Timing Slack (ns)' values, converting them to floats.
    4.  It returns these two values.

### d. `main()`

*   **Purpose**: This is the main execution flow of the script. It orchestrates the calls to the other functions for each design.
*   **Process**:
    1.  **Setup**: It identifies all Verilog files (`.v`) in the `designs/` directory.
    2.  **Iteration**: For each Verilog file:
        *   It creates a dedicated design folder (e.g., `designs/adder4`) because OpenLane expects designs to be in their own directories.
        *   It copies the Verilog file into this new design folder.
        *   It generates a basic `config.tcl` file within the design folder if one doesn't already exist. This configuration file tells OpenLane about the design name, Verilog files, clock port, and clock period.
        *   It calls `synthesize()` for the current Verilog file.
        *   It calls `run_openlane()` for the current design folder.
        *   It locates the latest OpenLane run report (`final_summary_report.csv`) and calls `parse_report()` to get the area and delay.
        *   It prints the results for the current design and stores them.
    3.  **Results Aggregation & Visualization**:
        *   After processing all designs, it creates a `pandas.DataFrame` from the collected results.
        *   It saves these results to `final_results.csv`.
        *   It prints the DataFrame to the console.
        *   It uses `matplotlib` to generate and display a bar plot comparing the area and delay for all processed designs.

## 3. Verilog Adder Modules (`chip_project/designs/*.v`)

The `designs/` directory contains three simple Verilog modules: `adder4.v`, `adder8.v`, and `adder16.v`.

*   **Purpose**: These are basic N-bit ripple-carry adders. They take two N-bit inputs (`a`, `b`), a carry-in (`cin`), and produce an N-bit sum (`sum`) and a carry-out (`cout`).
*   **Implementation**: They use a single `assign` statement with the `{cout, sum} = a + b + cin;` syntax, which is a concise way in Verilog to perform addition and capture both the sum and the carry-out. The bit-width of `a`, `b`, and `sum` changes (4, 8, or 16 bits) across the different files.

## 4. `chip_project/README.md`

The `README.md` file provides comprehensive documentation for the project, covering:
*   **Project Overview**: Explains the purpose of the repository (ASIC design automation flow).
*   **Project Structure**: Details the directory layout.
*   **Prerequisites**: Lists necessary tools like Docker, Yosys, and Python libraries (`pandas`, `matplotlib`) and provides installation links/commands.
*   **How to Run**: Gives step-by-step instructions on cloning the repository and executing the `run_flow.py` script.
*   **Expected Output**: Shows examples of console output and describes the generated plot.
*   **Customizing Designs**: Explains how to add new Verilog designs.
*   **Troubleshooting**: Offers guidance on common issues.

In summary, this project provides a complete, automated workflow for synthesizing and physically implementing simple digital designs, demonstrating a practical application of open-source EDA (Electronic Design Automation) tools.