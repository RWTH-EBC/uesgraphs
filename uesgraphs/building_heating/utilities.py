"""This module collects utilities and convenience functions for model generation"""

from uesgraphs.systemmodels import systemmodelheating as sysmh
from uesgraphs.utilities import set_up_terminal_logger, set_up_file_logger

import networkx as nx
import logging
import tempfile
import os
from datetime import datetime

import pandas as pd

import warnings
from typing import Any, Dict, List, Optional, Set, Tuple
from uesgraphs import UESGraph
from uesgraphs.building_heating.systemmodelsbuilding import SystemModelBuildingHeating


def set_up_logger(name, log_dir=None, level=int(logging.INFO)):  # Changed to INFO for more details
    """
    Set up a file-based logger with timestamp and detailed formatting.
    
    Parameters
    ----------
    name : str
        Logger name, used for log file naming
    log_dir : str, optional
        Directory for log files. If None, uses system temp directory
    level : int, optional
        Logging level (default: INFO for detailed mass flow logging)
        
    Returns
    -------
    logging.Logger
        Configured logger instance writing to timestamped file
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Determine log directory
    if log_dir is None:
        log_dir = tempfile.gettempdir()
    
    # Create timestamped log file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(log_dir, f"{name}_{timestamp}.log")
    print(f"Logfile findable here: {log_file}")
    
    # Configure file handler with detailed formatting
    handler = logging.FileHandler(log_file)
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - [%(filename)s:%(lineno)d] - %(levelname)s - %(message)s'
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    
    return logger

def prepare_graph(
    graph,
    TIn,
    dpIn,
    TReturn,
    pReturn,
):
    """Adds additional Modelica parameters to the building heating graph."""

    if graph.graph.get("graph_type") != "building_heating":
        raise ValueError("Expected a building heating graph.")

    # Identify supply node
    supply_nodes = [
        node for node, data in graph.nodes(data=True)
        if data.get("node_type") == "supply"
    ]

    if len(supply_nodes) != 1:
        raise ValueError(
            f"Expected exactly one supply node, found {len(supply_nodes)}."
        )

    supply_node = supply_nodes[0]

    # Convert inputs to scalar values
    def get_scalar(value, parameter_name):

        if isinstance(value, (list, tuple)):
            if len(value) != 1:
                raise ValueError(
                    f"{parameter_name} must be a scalar for the "
                    "current constant-input implementation."
                )
            value = value[0]

        try:
            return float(value)
        except (TypeError, ValueError):
            raise ValueError(
                f"Invalid value for {parameter_name}: {value}"
            )

    # Assign supply parameters
    graph.nodes[supply_node]["TIn"] = get_scalar(TIn, "TIn")
    graph.nodes[supply_node]["dpIn"] = get_scalar(dpIn, "dpIn")
    graph.nodes[supply_node]["TReturn"] = get_scalar(
        TReturn, "TReturn"
    )
    graph.nodes[supply_node]["pReturn"] = get_scalar(
        pReturn, "pReturn"
    )

    return graph

def create_model(
    name,
    save_at,
    graph,
    stop_time,
    timestep,
    model_supply,
    model_demand="Wohneinheit",
    model_pipe="AixLib.Fluid.FixedResistances.SimplePipe",
    model_medium="Modelica.Media.Water.ConstantPropertyLiquidWater",
    weather_file=None,
    TIn=None,
    dpIn=None,
    TReturn=None,
    pReturn=None,
    solver=None,
    tolerance=1e-5,
    hydraulic_balancing=False,
    kompass_B_deg=0.0,
    meta_data=None,
    logger=None,
):
    """Generate a Modelica building heating model.

    Parameters
    ----------
    name : str
        Name of the generated Modelica model.
    save_at : str
        Directory where the generated Modelica package is stored.
    graph : UESGraph
        Building heating graph containing topology and hydraulic data.
    stop_time : float
        Simulation stop time in seconds.
    timestep : float
        Simulation interval in seconds.
    model_supply : str
        Modelica supply model, e.g. SourceIdeal.
    model_demand : str
        Apartment model, default: Wohneinheit.
    model_pipe : str
        Modelica pipe model, default: AixLib SimplePipe.
    model_medium : str
        Hydraulic fluid medium.
    weather_file : str
        Path to the weather data file.
    TIn : float, optional
        Supply temperature in K.
    dpIn : float, optional
        Supply pressure in Pa.
    TReturn : float, optional
        Return temperature in K.
    pReturn : float, optional
        Return pressure in Pa.
    solver : str, optional
        Simulation solver.
    tolerance : float
        Simulation tolerance.
    meta_data : dict, optional
        Additional model metadata.
    logger : logging.Logger, optional
        Logger instance.

    Returns
    -------
    new_model : SystemModelBuildingHeating
        Generated building heating model.
    """

    # Set up logging
    if logger is None:
        logger = set_up_file_logger(
            f"{__name__}.create_model",
            level=logging.DEBUG
        )

    logger.info(f"=== Starting building model generation: '{name}' ===")

    # Validate model name
    if not isinstance(name, str) or not name:
        raise ValueError("Model name must be a non-empty string.")

    if name[0].isdigit():
        raise ValueError("Model name cannot start with a digit.")

    name = name[0].upper() + name[1:]

    # Validate simulation settings
    if stop_time <= 0 or timestep <= 0:
        raise ValueError(
            "stop_time and timestep must be positive."
        )

    if weather_file is None:
        raise ValueError("A weather file must be specified.")

    if graph.graph.get("graph_type") != "building_heating":
        raise ValueError("Expected a building heating graph.")

    # Prepare additional supply parameters
    logger.info("Preparing graph parameters")

    graph = prepare_graph(
        graph=graph,
        TIn=TIn,
        dpIn=dpIn,
        TReturn=TReturn,
        pReturn=pReturn,
    )

    # Create model
    logger.info("Creating SystemModelBuildingHeating instance")

    new_model = SystemModelBuildingHeating(
        model_name=name,
        network_type="heating",
        hydraulic_balancing=hydraulic_balancing,
        kompass_B_deg=kompass_B_deg,
        logger=logger
    )

    # Configure simulation
    new_model.stop_time = stop_time
    new_model.timestep = timestep
    new_model.tolerance = tolerance

    if solver is not None:
        new_model.solver = solver

    # Configure Modelica model
    new_model.medium = model_medium
    new_model.weather_file = weather_file
    new_model.add_return_network = True
    new_model.meta_data = meta_data or {}

    # Import building graph
    logger.info("Importing building heating graph")

    new_model.import_from_uesgraph(
        graph,
        logger=logger
    )

    # Assign supply model
    logger.info("Assigning supply model")

    for node in new_model.nodelist_supply:
        new_model.nodes[node]["comp_model"] = model_supply

    # Assign apartment model
    logger.info("Assigning apartment model")

    for node in new_model.nodelist_apartment:
        new_model.nodes[node]["comp_model"] = model_demand

    # Assign pipe model
    logger.info("Assigning pipe model")

    for node in new_model.nodelist_pipe:
        new_model.nodes[node]["comp_model"] = model_pipe

    # Configure hydraulic network connections
    logger.info("Setting network connections")

    new_model.set_connection(
        remove_network_nodes=True,
        logger=logger
    )

    # Create output directory
    os.makedirs(save_at, exist_ok=True)

    # Generate Modelica package
    logger.info(f"Writing Modelica package to: {save_at}")

    new_model.write_modelica_package(save_at=save_at)

    # Save generated model graph
    json_path = os.path.join(save_at, "model.json")

    save_system_model_to_json(
        new_model,
        json_path
    )

    logger.info(
        f"=== Building model generation completed: '{name}' ==="
    )

    return new_model


def save_system_model_to_json(model, filepath):
    """
    Save a SystemModelHeating object to a JSON file with comprehensive attribute capturing.
    
    Parameters:
        model: SystemModelHeating - The model to save
        filepath: str - Path where the JSON file should be saved
    
    Returns:
        str - Path to the saved file
    """
    import json
    # Create a dictionary to store all model data
    model_data = {
        # Store class information
        "class_info": {
            "type": model.__class__.__name__,
            "module": model.__class__.__module__
        },
        
        # Constructor parameters (only these will be used for initialization)
        "init_params": {
            "model_name": getattr(model, "model_name", "Test"),
            "network_type": getattr(model, "network_type", "heating")
        },
        
        # Store all other attributes separately
        "attributes": {},
        
        # Store graph structure
        "graph": {
            "nodes": [],
            "edges": []
        }
    }
    
    # Save all instance attributes (excluding built-in attributes)
    for attr_name in dir(model):
        # Skip private attributes, methods, and constructor parameters
        if (attr_name.startswith('_') or callable(getattr(model, attr_name)) or 
            attr_name in model_data["init_params"]):
            continue
            
        try:
            attr_value = getattr(model, attr_name)
            # Try to make it JSON serializable
            try:
                json.dumps(attr_value)
                model_data["attributes"][attr_name] = attr_value
            except (TypeError, OverflowError):
                # If not serializable, convert to string representation
                model_data["attributes"][attr_name] = str(attr_value)
        except Exception as e:
            # Skip attributes that cannot be accessed or serialized
            print(f"Skipping attribute {attr_name}: {e}")
    
    # Save all node data
    for node in model.nodes():
        node_data = {
            "id": node,
            "attributes": {}
        }
        
        # Copy all serializable attributes
        for key, value in model.nodes[node].items():
            if key == "position" and hasattr(value, "x") and hasattr(value, "y"):
                # Special handling for shapely Point objects
                node_data["attributes"]["position"] = {
                    "x": value.x,
                    "y": value.y
                }
            else:
                # Try to make the value JSON serializable
                try:
                    json.dumps(value)
                    node_data["attributes"][key] = value
                except (TypeError, OverflowError):
                    # If not serializable, convert to string
                    node_data["attributes"][key] = str(value)
        
        model_data["graph"]["nodes"].append(node_data)
    
    # Save all edge data
    for u, v in model.edges():
        edge_data = {
            "source": u,
            "target": v,
            "attributes": {}
        }
        
        # Copy all serializable attributes
        for key, value in model.edges[u, v].items():
            try:
                json.dumps(value)
                edge_data["attributes"][key] = value
            except (TypeError, OverflowError):
                edge_data["attributes"][key] = str(value)
        
        model_data["graph"]["edges"].append(edge_data)
    
    # Save to file with pretty printing for readability
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(model_data, f, indent=2)
    
    print(f"Model saved to {filepath}")
    return filepath


def load_system_model_from_json(filepath):
    """
    Load a SystemModelHeating object from a JSON file, respecting the constructor's signature.
    
    Parameters:
        filepath: str - Path to the JSON file
    
    Returns:
        SystemModelHeating - The reconstructed model
    """
    # Import required modules
    import importlib
    import json
    import shapely.geometry as sg
    
    # Load the JSON data
    with open(filepath, 'r', encoding='utf-8') as f:
        model_data = json.load(f)
    
    # Get the class information
    class_info = model_data.get("class_info", {})
    class_name = class_info.get("type", "UESGraph")
    module_name = class_info.get("module", "uesgraphs.uesgraph")
    
    try:
        # Dynamically import the module and get the class
        module = importlib.import_module(module_name)
        ModelClass = getattr(module, class_name)
        
        # Get only the initialization parameters
        init_params = model_data.get("init_params", {})
        
        # Create a new instance with only the constructor parameters
        model = ModelClass(**init_params)
        
        # Set all other attributes manually after initialization
        for attr_name, attr_value in model_data.get("attributes", {}).items():
            try:
                setattr(model, attr_name, attr_value)
            except Exception as e:
                print(f"Warning: Could not set attribute {attr_name}: {e}")
        
    except (ImportError, AttributeError) as e:
        # Fallback to UESGraph if the specific class can't be imported
        print(f"Warning: Could not create {class_name} ({e}). Creating UESGraph instead.")
        model = UESGraph()
    
    # Add nodes with all attributes
    for node_data in model_data["graph"]["nodes"]:
        node_id = node_data["id"]
        
        # Add the node to the graph
        model.add_node(node_id)
        
        # Set node attributes
        for key, value in node_data["attributes"].items():
            if key == "position" and isinstance(value, dict) and "x" in value and "y" in value:
                # Reconstruct shapely Point objects
                model.nodes[node_id][key] = sg.Point(value["x"], value["y"])
            else:
                model.nodes[node_id][key] = value
    
    # Add edges with all attributes
    for edge_data in model_data["graph"]["edges"]:
        source = edge_data["source"]
        target = edge_data["target"]
        
        # Add the edge to the graph
        model.add_edge(source, target)
        
        # Set edge attributes
        for key, value in edge_data["attributes"].items():
            model.edges[source, target][key] = value
    
    print(f"Model loaded from {filepath}")
    return model

def build_flow_paths(
    graph: Any,
    supply_nodes: List[Any],
    demand_nodes: List[Any],
    logger: logging.Logger
) -> Dict[Tuple[Any, Any], List[Tuple[Any, Any]]]:
    """
    Build flow paths from each supply node to reachable demand nodes.
    
    This function identifies all supply-demand pairs that are connected and
    determines the shortest path between them, converting paths to edge lists.
    
    Parameters
    ----------
    graph : UESGraph or nx.Graph
        Network graph
    supply_nodes : List[Any]
        List of supply node identifiers
    demand_nodes : List[Any]
        List of demand node identifiers
    logger : logging.Logger
        Logger for status messages
        
    Returns
    -------
    Dict[Tuple[Any, Any], List[Tuple[Any, Any]]]
        Dictionary mapping (supply, demand) tuples to lists of edges in the flow path
    """
    supply_demand_paths = {}
    unreachable_demands = set(demand_nodes)  # Track which demands are reachable
    
    for supply in supply_nodes:
        reachable_from_this_supply = []
        
        for demand in demand_nodes:
            try:
                if nx.has_path(graph, supply, demand):
                    # Calculate shortest path and convert to edge list
                    node_path = nx.shortest_path(graph, supply, demand)
                    edge_path = [(node_path[i], node_path[i + 1]) 
                                for i in range(len(node_path) - 1)]
                    
                    supply_demand_paths[(supply, demand)] = edge_path
                    reachable_from_this_supply.append(demand)
                    
                    # Remove from unreachable set
                    unreachable_demands.discard(demand)
                    
            except nx.NetworkXNoPath:
                # Explicitly handle case where no path exists
                continue
        
        logger.debug(f"Supply {supply} can reach {len(reachable_from_this_supply)} demands: "
                    f"{reachable_from_this_supply}")
    
    # Log summary information
    total_paths = len(supply_demand_paths)
    logger.info(f"Built {total_paths} supply-to-demand flow paths")
    
    if unreachable_demands:
        logger.warning(f"Unreachable demand nodes found: {list(unreachable_demands)}")
    
    return supply_demand_paths