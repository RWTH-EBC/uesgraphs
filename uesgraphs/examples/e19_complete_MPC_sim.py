
"""
GeoJSON Import to MPC Simulation results
==============================================================

This example demonstrates the workflow for simulation of a DHN by using an MPC with AgentLib.

Workflow Overview:
-----------------
1. **GeoJSON Import**: Load network topology, buildings, and supply stations from GeoJSON files
2. **Graph preprocessing**: Preprocessing the graph structure so that the uesgraph data can be used in the MPC
3. **Assining data in the AgentLib-Configuration**: Assining the data in the Agent_Configs dynamically to represent the modelling system
4. **MPC-Simulation**: Run the simulation on th FMU and generating results.

Excel Configuration Structure:
------------------------------
The Excel template has four sheets:
1. **Simulation**: Simulation parameters (time settings, prediction horizon, etc.)
2. **Solver**: Simulation parameters (tolerances, iterations etc.)
3. **Demands**: Demand substation parameters (temperatures, temperature differences, mass flow max etc.)
4. **Supply**: Supply station parameters (temperatures of supply)
5. **Pipes**: Pipe network parameters (insulation)

Input Data Requirements:
-----------------------
- **Network GeoJSON**: LineString features representing the pipe network
- **Buildings GeoJSON**: Point or Polygon features for demand buildings
- **Supply GeoJSON**: Point features for supply stations (with is_supply_heating=True)
- **Demand CSVs**: Time series for heating, DHW, and cooling demands (8760 hourly values)
- **Ground Temperature CSV**: Ground temperature profiles at various depths

Example Directory Structure:
----------------------------
workspace/e16/
├── simple_district_graph.json                      # Saved UESGraph after GeoJSON import
└── models/                                         # Generated files
    └── Sim20250102_123456/
        ├── results
        │   └── [MPC result files]                  # Individual MPC result files
        └── agentlib_models_fmu_model_internal.mat  # File with all the results that the FMU generated

"""

import os
import sys
import logging

# Add parent directory to path to ensure imports work from local development
script_dir = os.path.dirname(os.path.abspath(__file__))
uesgraphs_root = os.path.dirname(os.path.dirname(script_dir))
if uesgraphs_root not in sys.path:
    sys.path.insert(0, uesgraphs_root)

from uesgraphs import UESGraph
from uesgraphs.mpc_integration.utilities import uesgraph_to_mpc_sim


def workspace_example(name_workspace=None):
    """
    Creates a local workspace with given name (copied from e1_readme_example)

    Parameters
    ----------
    name_workspace : str
        Name of the local workspace to be created

    Returns
    -------
    workspace : str
        Full path to the new workspace
    """
    this_dir = os.path.dirname(__file__)
    ues_dir = os.path.dirname(os.path.dirname(this_dir))
    workspace = os.path.join(ues_dir, "workspace")
    if not os.path.exists(workspace):
        os.mkdir(workspace)

    if name_workspace is not None:
        workspace = os.path.join(workspace, name_workspace)
        if not os.path.exists(workspace):
            os.mkdir(workspace)

    return workspace


def main():
    print("="*80)
    print("E19: UESGraph to MPC simulation workflow")
    print("="*80)

    # =========================================================================
    # STEP 1: Setup Workspace and Paths
    # =========================================================================
    print("\n STEP 1: Setting up workspace and paths...")

    # Create workspace directory for this example
    workspace = workspace_example("e19")
    print(f"   Workspace: {workspace}")

    # Get paths to example data files
    uesgraphs_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    data_dir = os.path.join(uesgraphs_dir, 'uesgraphs', 'data', 'examples')
    geojson_dir = os.path.join(data_dir, 'e15_geojson')

    # Input file paths
    network_geojson = os.path.join(geojson_dir, 'network.geojson')
    buildings_geojson = os.path.join(geojson_dir, 'buildings.geojson')
    supply_geojson = os.path.join(geojson_dir, 'supply.geojson')

    # Demand and ground temperature files
    input_heating = os.path.join(data_dir, 'demands-heat.csv')
    input_dhw = os.path.join(data_dir, 'demands-dhw.csv')
    input_cooling = os.path.join(data_dir, 'demands-cool.csv')
    ground_temp_path = os.path.join(data_dir, 'ground_temps_hassel.csv')

    # FMU Path
    FMU_PATH = os.path.join(data_dir, "FMU_Model.fmu")

    # Excel configuration template
    excel_config_path = os.path.join(uesgraphs_dir, 'uesgraphs', 'data',
                                     'uesgraphs_parameters_mpc.xlsx')

    print("   ✓ All paths configured")

    # =========================================================================
    # STEP 2: Import District Network from GeoJSON
    # =========================================================================
    print("\n  STEP 2: Importing district network from GeoJSON files...")
  

    graph = UESGraph()
    graph.from_geojson(
        network_path=network_geojson,
        buildings_path=buildings_geojson,
        supply_path=supply_geojson,
        name='simple_district',
        save_path=workspace,
        generate_visualizations=False
    )

    # Display network statistics
    print(f"\n   GeoJSON import successful!")

    # Save the imported graph
    graph_json_path = os.path.join(workspace, 'simple_district_graph.json')
    graph.to_json(path=workspace, name='simple_district_graph', all_data=True, prettyprint=True)
    print(f"     - Saved graph to: {graph_json_path}")

    # =========================================================================
    # STEP 3: Generate pandapipes simulation results using New Excel-Based Pipeline
    # =========================================================================
    print(f"\n   Excel configuration: {excel_config_path}")
    print(f"   Demand files:")
    print(f"     - Heating: {os.path.basename(input_heating)}")
    print(f"     - DHW: {os.path.basename(input_dhw)}")
    print(f"     - Cooling: {os.path.basename(input_cooling)}")
    print(f"   Ground temperature: {os.path.basename(ground_temp_path)}")

    print("\n   Starting pipeline (this may take a few moments)...\n")

    try:
        # Run
        # Note: You can pass either a UESGraph object OR a path to a JSON file
        uesgraph_to_mpc_sim(
            uesgraph=graph,                    # UESGraph object (or JSON path string)
            workspace=workspace,               # Output directory
            sim_setup_path=excel_config_path,  # Excel configuration file
            input_heating=input_heating,       # Heating demand time series
            input_dhw=input_dhw,              # DHW demand time series
            input_cooling=input_cooling,       # Cooling demand time series
            ground_temp_path=ground_temp_path, # Ground temperature data
            FMU_PATH=FMU_PATH,                 # Path to FMU file for simulation
            log_level=logging.INFO            # Logging level (INFO for moderate detail)
        )

        print("\n    SUCCESS: MPC simulation completed!")

    except Exception as e:
        print(f"\n    ERROR: Pipeline failed with: {e}")
        print("    Check the log file for detailed error information")
        raise

    # =========================================================================
    # STEP 4: Summary and Next Steps
    # =========================================================================
    print("\n" + "="*80)
    print(" E19 Example Completed Successfully!")
    print("="*80)

    print(f"\n Output Locations:")
    print(f"   Workspace: {workspace}")
    print(f"   Generated Results: {os.path.join(workspace, 'models')}")

    print(f"\n What was generated:")
    print(f"   - UESGraph JSON file with network topology and attributes")
    print(f"   - MPC simulation results in timestamp directory")

    print("\n" + "="*80)




if __name__ == "__main__":
    print("\n" + "="*80)
    print("UESGraphs Example 19: Complete GeoJSON to MPC Workflow")
    print("="*80)

    main()

    print("\n" + "="*80)
    print("Example script completed. Check your workspace for outputs!")
    print("="*80 + "\n")
