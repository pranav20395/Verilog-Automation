import os
import subprocess
import pandas as pd
import matplotlib.pyplot as plt

# =========================
# Functions
# =========================

def synthesize(verilog_file):
    """
    Run Yosys synthesis on a Verilog file.
    """
    top_module = os.path.splitext(os.path.basename(verilog_file))
    synth_script = f"""
read_verilog {verilog_file}
synth -top {top_module}
write_json {top_module}.json
stat
"""
    with open("synth.ys", "w") as f:
        f.write(synth_script)

    print(f"🔧 Running Yosys for {verilog_file} ...")
    subprocess.run(["yosys", "-s", "synth.ys"], check=True)

def run_openlane(design_folder):
    """
    Run OpenLane flow for a given design folder using Docker.
    """
    print(f"🚀 Running OpenLane for {design_folder} ...")
    subprocess.run([
        "docker", "run", "--rm",
        "-v", f"{os.getcwd()}:/openlane",
        "openlane/openlane:latest",
        "flow.tcl", "-design", design_folder
    ], check=True)

def parse_report(report_path):
    """
    Parse OpenLane's final_summary_report.csv for area and timing.
    """
    if not os.path.exists(report_path):
        raise FileNotFoundError(f"Report not found: {report_path}")
    df = pd.read_csv(report_path)
    area = float(df['Total area (µm^2)'])
    delay = float(df['Timing Slack (ns)'])
    return area, delay

# =========================
# Main Flow
# =========================

def main():
    designs_dir = "designs"
    if not os.path.exists(designs_dir):
        raise FileNotFoundError(f"Designs folder not found: {designs_dir}")

    # Find all Verilog files
    verilog_files = [f for f in os.listdir(designs_dir) if f.endswith(".v")]
    if not verilog_files:
        raise FileNotFoundError("No .v files found in designs/ folder")

    results = []

    for vfile in verilog_files:
        design_name = os.path.splitext(vfile)
        design_folder = os.path.join(designs_dir, design_name)

        # Create design folder if needed (OpenLane expects a folder per design)
        os.makedirs(design_folder, exist_ok=True)

        # Copy Verilog into folder
        src_path = os.path.join(designs_dir, vfile)
        dst_path = os.path.join(design_folder, vfile)
        if not os.path.exists(dst_path):
            subprocess.run(["cp", src_path, dst_path])

        # Optional: create minimal config.tcl if missing
        config_path = os.path.join(design_folder, "config.tcl")
        if not os.path.exists(config_path):
            with open(config_path, "w") as f:
                f.write(f"""
set ::env(DESIGN_NAME) {design_name}
set ::env(VERILOG_FILES) "$::env(DESIGN_DIR)/{vfile}"
set ::env(CLOCK_PORT) "clk"
set ::env(CLOCK_PERIOD) "10.0"
set ::env(FP_CORE_UTIL) 50
""")

        # 1️⃣ Synthesize
        synthesize(src_path)

        # 2️⃣ Run OpenLane
        run_openlane(design_folder)

        # 3️⃣ Parse report
        runs_dir = os.path.join(design_folder, "runs")
        latest_run = sorted(os.listdir(runs_dir))[-1]
        report_path = os.path.join(runs_dir, latest_run, "reports/final_summary_report.csv")
        area, delay = parse_report(report_path)

        print(f"✅ {design_name}: Area={area:.2f} µm², Delay={delay:.2f} ns")
        results.append((design_name, area, delay))

    # 4️⃣ Save & Plot
    df = pd.DataFrame(results, columns=["Design", "Area (µm²)", "Delay (ns)"])
    df.to_csv("final_results.csv", index=False)
    print("\n🏁 Final Results:")
    print(df)

    # Plot
    df.plot(x="Design", y=["Area (µm²)", "Delay (ns)"], kind="bar", subplots=True, figsize=(8,5))
    plt.suptitle("ASIC Designs: Area vs Delay")
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()