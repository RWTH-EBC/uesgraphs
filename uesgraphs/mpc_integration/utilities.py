"This module collects the functions for creating an MPC model from a UESGraph and simulating it."

from uesgraphs.uesgraph import UESGraph 
from uesgraphs.mpc_integration import exe_MPC_uesgraphs_sp as MPC_Tools
from uesgraphs.utilities import set_up_file_logger, set_up_terminal_logger 
import pandas as pd

import logging
import os
from datetime import datetime
import warnings
from pathlib import Path
import networkx as nx
import numpy as np


def load_scenario_data(heat_csv, dhw_csv, ground_csv, resample_interval):
    df_heat = pd.read_csv(heat_csv, index_col=0)
    df_dhw = pd.read_csv(dhw_csv, index_col=0)
    df_ground = pd.read_csv(ground_csv, index_col=0)
    
    df_heat.columns = [str(c).upper() for c in df_heat.columns]
    df_dhw.columns = [str(c).upper() for c in df_dhw.columns]
    
    length_h = min(len(df_heat), len(df_dhw), len(df_ground))
    df_heat = df_heat.iloc[:length_h]
    df_dhw = df_dhw.iloc[:length_h]
    df_ground = df_ground.iloc[:length_h]
    
    df_demands = df_heat + df_dhw
    
    dummy_index = pd.date_range("2026-01-01", periods=length_h, freq="1h")
    df_demands.index = dummy_index
    df_ground.index = dummy_index
    
    df_demands = df_demands.resample(f'{resample_interval}min').asfreq().ffill()
    df_ground = df_ground.resample(f'{resample_interval}min').asfreq().ffill()

    return df_demands, df_ground

def graph_preprocessing(uesgraph):
    """Erzeugt eine Rechenreihenfolge für ein radiales Supply-Netz."""

    supply_node = [
        node
        for node, data in uesgraph.nodes(data=True)
        if data.get("is_supply_heating", False)
    ]

    if len(supply_node) != 1:
        raise ValueError(
            f"Es wurde genau ein Supply-Knoten erwartet, "
            f"gefunden wurden: {len(supply_node)}."
        )

    source_node = supply_node[0]

    connected_nodes = nx.node_connected_component(
        uesgraph,
        source_node
    )

    undirected_graph = uesgraph.subgraph(connected_nodes)

    if not nx.is_tree(undirected_graph):
        raise ValueError(
            "Das Netz ist nicht radial. "
            "Eine eindeutige Orientierung allein anhand "
            "des Supply-Knotens ist nicht möglich."
        )

    # Neuen gerichteten Graphen erstellen
    directed_graph = nx.DiGraph()

    # Bestehende Knoten inklusive Attribute übernehmen
    directed_graph.add_nodes_from(
        undirected_graph.nodes(data=True)
    )

    # Kanten vom Supply-Knoten aus nach außen orientieren
    for node_from, node_to in nx.bfs_edges(
        undirected_graph,
        source=source_node
    ):
        edge_data = undirected_graph.edges[
            node_from, node_to
        ].copy()

        directed_graph.add_edge(
            node_from,
            node_to,
            **edge_data
        )
    topological_order = list(
        nx.topological_sort(directed_graph)
    )
    return directed_graph, topological_order 

def create_network_data(directed_graph, topological_order, excel_params):

    pipes = []

    for node_from, node_to, data in directed_graph.edges(data=True):

        pipe_id = data.get("pipeID", f"{node_from}{node_to}")

        pipes.append({
            "from_node": node_from,
            "to_node": node_to,
            "pipe_id": pipe_id,
            "length": data["length"],
            "diameter": data["diameter"]
        })

    substations = []

    for node, data in directed_graph.nodes(data=True):
        
        if data.get("node_type", None) == "building" and data.get("is_supply_heating", False) == False:
            substations.append({
                "name": data["name"],
                "id": int(data["name"][-1]),
                "node": node,       
            })

    return {
        "topological_order": topological_order,
        "pipes": pipes,
        "substations": substations,
        "kIns": excel_params.get("kIns", 0.038),
        "dIns": excel_params.get("dIns", 0.035),
    }

def uesgraph_to_mpc_sim(uesgraph,
                        workspace,
                        sim_setup_path,
                        input_heating, input_dhw, input_cooling,
                        ground_temp_path,
                        n, ts, c_order=5,
                        logger=None,
                        log_level=logging.DEBUG
                        ):
    """
    Convert an Urban Energy System Graph (UESGraph) to MPC usable model and simulate it.

    This function processes a UESGraph, uses demanda data,
    and generates the MPC results based on simulation parameters.

    Parameters:
    -----------
    uesgraph : UESGraph object or str
        The UESGraph object or path to a JSON file containing the UESGraph data
    workspace : str or Path
        Directory path where output files will be saved
    sim_setup_path : str or Path
        Path to the simulation setup configuration file
    input_heating : str or Path
        Path to heating demand data
    input_dhw : str or Path
        Path to domestic hot water demand data
    input_cooling : str or Path
        Path to cooling demand data
    ground_temp_path : str or Path
        Path to ground temperature data file
    logger : logging.Logger, optional
        Logger instance. If None, creates a new file logger in temp directory
    log_level : int, optional
        Logging level (default is logging.DEBUG). Only used if logger is None

    Returns:
    --------
        ---

    Raises:
    -------
    FileNotFoundError: If required files are missing
    ValueError: If uesgraph parameter is invalid
    Exception: For various processing errors with detailed messages
    """
        # Set up logging configuration
    if logger is None:
        logger = set_up_file_logger("pandapipesSim", level=int(log_level))

    # Step 0: Resolve all paths to absolute paths (prevents issues with os.chdir in to_json)
    logger.debug("Resolving all input paths to absolute paths")
    workspace = os.path.abspath(str(workspace))
    sim_setup_path = os.path.abspath(str(sim_setup_path))
    input_heating = os.path.abspath(str(input_heating))
    input_dhw = os.path.abspath(str(input_dhw))
    input_cooling = os.path.abspath(str(input_cooling))
    ground_temp_path = os.path.abspath(str(ground_temp_path))

    logger.debug(f"Resolved workspace: {workspace}")
    logger.debug(f"Resolved sim_setup_path: {sim_setup_path}")
    logger.debug(f"Resolved ground_temp_path: {ground_temp_path}")

    # Step 1: Validate input files and folders
    logger.info("Validating files")
    paths_to_check = [sim_setup_path, input_heating, input_dhw, input_cooling, ground_temp_path]
    existing_files, missing_files = validate_paths(paths_to_check)
    if missing_files:
        logger.error(f"Missing files: {missing_files}")
        raise FileNotFoundError("Some files are missing. Please check the logs for details.")
    logger.debug(f"Existing files: {existing_files}")

    # Step 2: Load simulation configuration from Excel
    logger.info("Loading simulation settings from Excel")
    sim_params = load_simulation_settings_from_excel(sim_setup_path, logger)
    logger.debug(f"Simulation settings loaded: {sim_params}")

    # Step 3: Initialize or load the UESGraph from file or object
    logger.info("Initialize UESGraph")

    if isinstance(uesgraph, (str, os.PathLike, Path)):
        if str(uesgraph).endswith(".json"):
            try:
                uesgraph_path = str(uesgraph)
                uesgraph = UESGraph()
                uesgraph.from_json(path = uesgraph_path, network_type="heating")
                logger.info(f"UESGraph loaded from JSON: {uesgraph_path}")
            except Exception as e:
                raise Exception(f"While loading UESGraph from JSON: {e}")
        else:
            raise ValueError(f"Value for uesgraph: {uesgraph} is nor uesgraph object nor valid JSON path")
    elif isinstance(uesgraph, UESGraph):
        # Normalize UESGraph via JSON
        logger.info("Normalize UESGraph via JSON")
        name = "uesgraphs_origin"
        origin_path = Path(workspace) / f"{name}.json"

        try:
            # Save to JSON
            uesgraph.to_json(
                path=str(workspace),
                name=name,
                all_data=True,
                prettyprint=True
            )
            logger.info(f"Original UESGraph saved to {origin_path}")

            # Reload from JSON to normalize internal structures
            normalized_graph = UESGraph()
            normalized_graph.from_json(
                path=str(origin_path),
                network_type="heating"
            )

            # Replace with normalized version
            uesgraph = normalized_graph
            logger.info("UESGraph normalized successfully")

        except Exception as e:
            logger.error(f"Failed to normalize UESGraph: {e}")
            raise
    else:
        raise ValueError(f"uesgraph must be either a JSON path or UESGraph object, got: {type(uesgraph)}")

    logger.info("Writing network_type to UESGraph")
    uesgraph.graph["network_type"] = "heating"

    # Step 3.1: Ensure all edges have names (required for pandapipes simulation model)
    # This is needed because from_geojson() doesn't set edge names automatically,
    # while from_json() does (via pipeID). We need consistent behavior.
    logger.info("Validating and generating edge names if needed")
    edges_without_names = 0
    edges_total = uesgraph.number_of_edges()

    for edge in uesgraph.edges():
        if 'name' not in uesgraph.edges[edge]:
            # Generate name from connected node names
            node_0_name = uesgraph.nodes[edge[0]].get('name', edge[0])
            node_1_name = uesgraph.nodes[edge[1]].get('name', edge[1])
            edge_name = f"{node_0_name}_{node_1_name}"
            uesgraph.edges[edge]['name'] = edge_name
            edges_without_names += 1
            logger.debug(f"Generated name for edge {edge}: '{edge_name}'")

    logger.info("Creating subfolder for pandapipes files")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    sim_name = f"Sim{timestamp}"
    sim_model_dir = os.path.join(workspace, "models", sim_name)
    os.makedirs(sim_model_dir, exist_ok=True)
    logger.info(f"Pandapipes files will be saved to: {sim_model_dir}")

    SCRIPT_DIR = Path(__file__).resolve().parent
    os.chdir(SCRIPT_DIR)
    FMU_PATH = str(SCRIPT_DIR / "FMU/FMU_Model.fmu")

    df_demands, df_ground = load_scenario_data(
        input_heating, input_dhw, ground_temp_path,
        resample_interval=ts / 60,
    )

    graph, tp_order = graph_preprocessing(uesgraph)
    excel_params = _load_excel(sim_setup_path, 'Pipes', logger)
    network_data = create_network_data(graph, tp_order, excel_params=excel_params)
    
    START_TIME = 360 * 3600
    START_INDEX = int(START_TIME / ts)

    df_demands = df_demands.iloc[START_INDEX:].reset_index(drop=True)
    df_ground = df_ground.iloc[START_INDEX:].reset_index(drop=True)

    ds_ground = pd.Series(
        data=df_ground.iloc[:, 4].values
    )
    # ==============================================================
    # INITIAL FORECAST
    # ==============================================================

    substation_ids = [s["name"] for s in network_data["substations"]]

    t_ground_init = pd.Series(
        data=df_ground.iloc[:n , 4].values,
        index=np.arange(n) * ts,
    ) 

    q_init = {}

    for station in substation_ids:

        col_name = station[0].upper() + station[1:]

        if col_name not in df_demands.columns:
            raise ValueError(
                f"Demand-Spalte {col_name} fehlt in df_demands."
            )

        values = df_demands[col_name].iloc[:n].values

        q_init[f"Q_dem_{station}"] = pd.Series(
            data=values,
            index=np.arange(len(values)) * ts,
        )

    MPC_Tools.MPC_simulation(
        n=n,
        ts=ts,
        network_data=network_data,
        q_init=q_init,
        t_ground_init=t_ground_init,
        df_demands=df_demands,
        ds_ground=ds_ground,
        sim_time=24*7*3600,
        save_at=sim_model_dir,
        FMU_PATH=FMU_PATH,
        c_order=c_order,
        logger=logger
    )



def load_simulation_settings_from_excel(excel_path, logger=None):
    """
    Load simulation settings from Excel 'Simulation' sheet.

    Parameters
    ----------
    excel_path : str or Path
        Path to Excel file containing simulation settings
    logger : logging.Logger, optional
        Logger instance

    Returns
    -------
    sim_params : dict
        Dictionary of simulation parameters

    Raises
    ------
    ValueError
        If required simulation parameters are missing
    """
    if logger is None:
        logger = set_up_terminal_logger(f"{__name__}.load_simulation_settings_from_excel")

    sim_params = _load_excel(excel_path, 'Simulation', logger)

    # Validate required simulation parameters
    required = ['simulation_name', 'start_time', 'stop_time', 'mode']
    missing = [param for param in required if param not in sim_params]

    if missing:
        raise ValueError(f"Missing required simulation parameters in 'Simulation' sheet: {missing}")

    logger.info(f"Simulation settings loaded from Excel: {sim_params.get('simulation_name')}")
    return sim_params

def _load_excel(excel_path, excel_sheet_name, logger):
    """
    Load parameters from Excel file.
    
    Parameters
    ----------
    excel_path : str or Path or None
        Path to Excel file (optional)
    excel_sheet_name : str
        Name of the Excel sheet to load
    logger : logging.Logger
        Logger instance
        
    Returns
    -------
    excel_params : dict
        Dictionary of parameters from Excel (empty dict if excel_path is None)
    """
    excel_params = {}
    
    if excel_path is not None:
        try:
            logger.info(f"Loading parameters from Excel: {excel_path}")
            excel_params = load_component_parameters(excel_path, excel_sheet_name)
            logger.debug(f"Excel parameters loaded: {list(excel_params.keys())}")
        except Exception as e:
            warning_msg = f"Could not load Excel parameters: {e}"
            logger.warning(warning_msg)
            warnings.warn(warning_msg, UserWarning)
    else:
        logger.info("No Excel file provided, using only graph attributes")
    
    return excel_params

def load_component_parameters(excel_path, component_type):
    """
    Load component parameters from an Excel file.
    
    Reads a specific sheet from an Excel file and returns parameters as a dictionary.
    Expected Excel structure:
    - Column A: Parameter (parameter names)
    - Column B: Value (parameter values)
    
    Parameters
    ----------
    excel_path : str or Path
        Path to the Excel file containing component parameters
    component_type : str
        Type of component, must be one of: 'pipes', 'supply', 'demands', 'simulation'
        This determines which sheet to read from the Excel file
        
    Returns
    -------
    dict
        Dictionary with parameter names as keys and their values
        Returns empty dict if sheet not found
        
    Raises
    ------
    FileNotFoundError
        If the Excel file does not exist
    ValueError
        If the component_type is not valid or Excel structure is incorrect
        
    Examples
    --------
    >>> params = load_component_parameters('parameters.xlsx', 'pipes')
    >>> print(params['dp_nominal'])
    0.10
    """
    # Validate component type
    valid_types = ['Pipes', 'Supply', 'Demands', 'Simulation']
    if component_type not in valid_types:
        raise ValueError(
            f"Invalid component_type '{component_type}'. "
            f"Must be one of: {', '.join(valid_types)}"
        )
    
    # Check if file exists
    if not os.path.exists(excel_path):
        raise FileNotFoundError(f"Excel file not found: {excel_path}")
    
    try:
        # Read the specific sheet
        df = pd.read_excel(excel_path, sheet_name=component_type)
        
        # Validate Excel structure
        if len(df.columns) < 2:
            raise ValueError(
                f"Excel sheet '{component_type}' must have at least 2 columns "
                "(Parameter and Value)"
            )
        
        # Check if first row contains expected column names
        if 'Parameter' not in df.columns and 'parameter' not in df.columns.str.lower():
            # Assume first two columns are Parameter and Value
            df.columns = ['Parameter', 'Value'] + list(df.columns[2:])
        
        # Create dictionary from Parameter and Value columns
        # Drop rows where Parameter is NaN
        df_clean = df[['Parameter', 'Value']].dropna(subset=['Parameter'])

        # Convert to dictionary
        param_dict = dict(zip(df_clean['Parameter'], df_clean['Value']))

        # Convert and clean values
        import math
        for key, value in param_dict.items():
            # Convert NaN to None
            if isinstance(value, float) and math.isnan(value):
                param_dict[key] = None
            # Try to convert string values to appropriate types
            elif isinstance(value, str):
                value_stripped = value.strip()

                # Skip if it looks like a reference (@something) or template path/name
                if value_stripped.startswith('@') or '/' in value_stripped or '.' in value_stripped and not value_stripped.replace('.', '').replace('e', '').replace('E', '').replace('-', '').replace('+', '').isdigit():
                    continue

                # Try boolean conversion
                if value_stripped.upper() in ('TRUE', 'FALSE'):
                    param_dict[key] = value_stripped.upper() == 'TRUE'
                # Try numeric conversion (handles scientific notation like '1e5')
                else:
                    try:
                        # Try float first (handles both '123' and '1.23' and '1e5')
                        param_dict[key] = float(value_stripped)
                    except ValueError:
                        # Keep as string if conversion fails (e.g., template names)
                        pass

        return param_dict
        
    except ValueError as e:
        if "Worksheet named" in str(e):
            # Sheet doesn't exist
            logging.warning(
                f"Sheet '{component_type}' not found in {excel_path}. "
                f"Returning empty dictionary."
            )
            return {}
        else:
            raise
    
    except Exception as e:
        raise Exception(
            f"Error reading Excel file {excel_path}, sheet '{component_type}': {e}"
        )

### Administrative Helper functions ###

def validate_paths(paths):
    """
    Validate if the provided file and directory paths exist.
    
    Parameters:
    -----------
    paths : list
        List of paths (strings or Path objects) to validate
        
    Returns:
    --------
    tuple
        (existing_paths, missing_paths): Two lists containing the paths that exist
        and the paths that are missing, respectively
    """
    existing_paths = []
    missing_paths = []
    
    # Check each path and categorize as existing or missing
    for path in paths:
        path_str = str(path)
        if os.path.exists(path_str):
            existing_paths.append(path_str)
        else:
            missing_paths.append(path_str)
            
    return existing_paths, missing_paths