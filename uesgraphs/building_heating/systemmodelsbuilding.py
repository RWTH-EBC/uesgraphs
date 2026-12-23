
import datetime
from functools import partial
from mako.template import Template
import os
import pyproj
import shapely
import shapely.geometry as sg
import json
import networkx as nx
import re
import math

from uesgraphs.uesgraph import UESGraph
from uesgraphs.building_heating.templates import UESTemplates

from uesgraphs import get_versioning_info
from uesgraphs.utilities import set_up_terminal_logger, set_up_file_logger


#For logging
import logging
import tempfile

def set_up_logger(name,log_dir = None,level=int(logging.ERROR)):
    """Sets up a configured logger with file handler.
    
    Creates a logger with specified name and logging level.
    Log files are stored in a directory with timestamp in filename.
    If no directory is specified, the system's temporary directory is used.
    
    Args:
        name (str): Name of the logger, also used for filename
        log_dir (str, optional): Directory for log files.
            Defaults to None (uses temp directory)
        level (int, optional): Logging level (e.g. logging.ERROR, logging.INFO).
            Defaults to logging.ERROR
    
    Returns:
        logging.Logger: Configured logger object
        
    Example:
        >>> logger = set_up_logger("my_app", "/var/log", logging.INFO)
        >>> logger.info("Application started")
        
    Notes:
        - Log filename format: {name}_{YYYYMMDD_HHMMSS}.log
        - Log entry format: time - logger_name - [file:line] - level - message
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    if log_dir == None:
        log_dir = tempfile.gettempdir()
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(log_dir, f"{name}_{timestamp}.log")
    print(f"Logfile findable here: {log_file}")
    handler = logging.FileHandler(log_file)
    formatter = logging.Formatter('%(asctime)s - %(name)s - [%(filename)s:%(lineno)d] - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

    return logger

class SystemModelBuildingHeating(UESGraph):
    """Generates a Modelica model of a building heating network."""

    def __init__(self, model_name="Test", network_type="heating", hydraulic_balancing=True, 
                 kompass_B_deg=0.0, 
                 TIn_amplitude=3.0,
                 TIn_frequency=0.00001,
                 TIn_startTime=600.0, 
                 logger=None):
        """Construct SystemModelBuildingHeating class."""

        if logger is None:
            logger = set_up_terminal_logger(
                f"{__name__}.SystemModelBuildingHeating.__init__"
            )

        logger.info("=== SystemModelBuildingHeating.__init__ starting ===")

        if network_type != "heating":
            raise ValueError(
                "SystemModelBuildingHeating only supports heating networks."
            )

        # Initialize UESGraph
        super().__init__()

        # General model information
        self.meta_data = {}
        self.version_info = get_versioning_info()
        self.model_name = model_name
        self.network_type = network_type

        # Node lists of the generated model graph
        self.nodelist_pipe = []
        self.nodelist_apartment = []
        self.nodelist_junction = []
        self.nodelist_supply = []
        self.uesgraph_node_mapping = {}
        self.pipe_edge_mapping = {}
        self.add_return_network = False

        # Simulation settings
        self.stop_time = None
        self.timestep = None
        self.__time = []
        self.solver = "Cvode"
        self.tolerance = 1e-5 
        self.hydraulic_balancing = hydraulic_balancing
        self.kompass_B_deg = float(kompass_B_deg)

        self.TIn_amplitude = float(TIn_amplitude)
        self.TIn_frequency = float(TIn_frequency)
        self.TIn_startTime = float(TIn_startTime)

        # Modelica medium
        self.__medium = "Modelica.Media.Water.ConstantPropertyLiquidWater"
        self.medium_air = "AixLib.Media.Air"

        # Documentation
        self.__doc_string = None
        self.documentation = "Building heating model generated with uesgraphs"

        # Modelica libraries
        self.uses = ["AixLib"]

        # Pipe and network settings
        self.add_ground_around_pipe = False
        self.control_pressure = {}

        # Default ground temperature
        self.graph["T_ground"] = [283.15]
        self.weather_file = None
        self.rho_water = 981.3

        # Output settings
        self.with_heat_flow_output = False
        self.with_heat_loss_output = False

        # Template directory
        dir_this = os.path.dirname(__file__)
        dir_par = os.path.split(dir_this)[0]
        self.template_directory = os.path.join(
            dir_par, "data", "templates"
        )

        if not os.path.exists(self.template_directory):
            logger.error(
                f"Template directory does not exist: {self.template_directory}"
            )

        self.modelica_component_directory = os.path.join(
            os.path.dirname(__file__),
            "modelica_components"
        )

        # Templates will be registered here
        self.templates = {}

        logger.info(
            f"SystemModelBuildingHeating initialized for '{model_name}'"
        )

    @property
    def time(self):
        if self.stop_time is not None and self.timestep is not None:
            number_of_timesteps = int(
                (self.stop_time / self.timestep) + 1
            )
            self.__time = [
                x * self.timestep
                for x in range(number_of_timesteps)
            ]
        return self.__time


    @property
    def doc_string(self):
        if self.__doc_string is None:
            output = (
                f"Model automatically generated with uesgraphs "
                f"version {self.version_info['uesgraphs_version']} "
                f"at {datetime.datetime.now()}"
            )
            return output
        else:
            return self.__doc_string


    @doc_string.setter
    def doc_string(self, value):
        if len(value) > 76:
            raise ValueError("Doc-string should not be longer than 76 chars")
        self.__doc_string = value


    @property
    def medium(self):
        return self.__medium


    @medium.setter
    def medium(self, value):
        if value not in [
            "Modelica.Media.Water.ConstantPropertyLiquidWater",
            "AixLib.Media.Water",
        ]:
            raise ValueError("Unknown Medium choice")

        self.__medium = value

    import re


    @staticmethod
    def _get_kv_parameter_name(raumbezeichnung):
        """Create a valid Modelica KV parameter name from a room name."""

        replacements = str.maketrans({
            "ä": "ae",
            "ö": "oe",
            "ü": "ue",
            "Ä": "Ae",
            "Ö": "Oe",
            "Ü": "Ue",
            "ß": "ss",
            "ẞ": "SS",
        })

        name = str(raumbezeichnung).strip().translate(replacements)

        # Replace spaces and special characters with underscores
        name = re.sub(r"[^A-Za-z0-9_]+", "_", name)
        name = re.sub(r"_+", "_", name).strip("_")

        if not name:
            raise ValueError(
                f"Invalid room designation: '{raumbezeichnung}'"
            )

        return f"Kv_{name}"

    def add_pipe_node(self, name=None, position=None, logger=None):
        """Adds a pipe node to the graph."""

        if logger is None:
            logger = set_up_terminal_logger(
                f"{__name__}.SystemModelBuildingHeating.add_pipe_node"
            )

        node_number = self.new_node_number()

        if name is None:
            name = node_number

        self.add_node(
            node_number,
            name=name,
            node_type="pipe_heat",
            position=position
        )
        self._update_min_max_positions(position)

        self.nodelist_pipe.append(node_number)
        self.nodes_by_name[name] = node_number

        return node_number

    def import_nodes_from_uesgraph(self, uesgraph_input, logger=None):
        """Import supply, junction and apartment nodes from a building heating graph."""
        
        if logger is None:
            logger = set_up_terminal_logger(
                f"{__name__}.SystemModelBuildingHeating.import_nodes_from_uesgraph"
            )

        logger.info("=== Starting node import from building heating graph ===")

        # Check graph type
        graph_type = uesgraph_input.graph.get("graph_type")

        if graph_type != "building_heating":
            raise ValueError(
                f"Expected a building heating graph, got '{graph_type}'."
            )

        # Map source node types to the corresponding node lists
        node_type_mapping = {
            "supply": self.nodelist_supply,
            "junction": self.nodelist_junction,
            "apartment": self.nodelist_apartment,
        }

        # Check the number of supply nodes
        supply_nodes = [
            node for node in uesgraph_input.nodes()
            if uesgraph_input.node[node].get("node_type") == "supply"
        ]

        if len(supply_nodes) != 1:
            raise ValueError(
                f"Expected exactly one supply node, found {len(supply_nodes)}."
            )

        logger.debug(
            f"Input graph: {len(uesgraph_input.nodes())} nodes"
        )

        # Import all nodes
        for node in uesgraph_input.nodes():

            node_data = uesgraph_input.node[node]
            node_type = node_data.get("node_type")

            logger.debug(f"Processing node {node}: type='{node_type}'")

            # Check node type
            if node_type not in node_type_mapping:
                raise ValueError(
                    f"Unknown node type '{node_type}' for node {node}."
                )

            # Get and adjust node name
            name_node = str(node_data["name"])

            if name_node[0].isdigit():
                name_node = self.model_name[0] + name_node

            # Create new node in the model graph
            new_node = self.new_node_number()

            self.add_node(new_node)

            source_position = node_data.get("position")

            if source_position is None:
                raise ValueError(
                    f"Node '{node_data['name']}' has no position."
                )

            z = node_data.get("z")

            if z is None:
                raise ValueError(
                    f"Node '{node_data['name']}' has no z coordinate."
                )

            # Transform 3D UESGraph coordinates into 2D Modelica coordinates
            model_position = sg.Point(
                float(source_position.x) * 25.0,
                float(z) * 10.0
            )

            # Transfer all attributes from the original node
            for attrib, value in node_data.items():
                self.nodes[new_node][attrib] = value

            # Overwrite the original position with the Modelica drawing position
            self.nodes[new_node]["position"] = model_position

            # Update diagram boundaries
            self._update_min_max_positions(model_position)

            # Use adjusted name
            self.nodes[new_node]["name"] = name_node

            # Register node in the corresponding list
            node_type_mapping[node_type].append(new_node)

            # Register node name and source ID
            self.nodes_by_name[name_node] = new_node
            self.uesgraph_node_mapping[node] = new_node

            logger.debug(
                f"Imported node '{name_node}' "
                f"(type='{node_type}', new ID={new_node})"
            )

        logger.info(
            f"Imported supply nodes: {len(self.nodelist_supply)}"
        )
        logger.info(
            f"Imported junction nodes: {len(self.nodelist_junction)}"
        )
        logger.info(
            f"Imported apartment nodes: {len(self.nodelist_apartment)}"
        )

        logger.info("=== Node import completed ===")

    def import_pipes_from_uesgraph(self, uesgraph_input, logger=None):
        """Imports physical pipe edges from a building heating graph
        and transforms them into pipe nodes in the model graph.
        """

        if logger is None:
            logger = set_up_terminal_logger(
                f"{__name__}.SystemModelBuildingHeating.import_pipes_from_uesgraph"
            )

        logger.info("=== Starting pipe import from building heating graph ===")
        logger.debug(
            f"Input edges (pipes): {len(uesgraph_input.edges())}"
        )

        pipe_count = 0

        for node_0, node_1, edge_data in uesgraph_input.edges(data=True):

            logger.debug(f"Processing edge: {node_0} <-> {node_1}")

            # Get corresponding nodes in the model graph
            if node_0 not in self.uesgraph_node_mapping:
                raise ValueError(
                    f"Node {node_0} has not been imported into the model graph."
                )

            if node_1 not in self.uesgraph_node_mapping:
                raise ValueError(
                    f"Node {node_1} has not been imported into the model graph."
                )

            model_node_0 = self.uesgraph_node_mapping[node_0]
            model_node_1 = self.uesgraph_node_mapping[node_1]

            # Get pipe name from original edge
            if "name" not in edge_data:
                raise ValueError(
                    f"Pipe edge ({node_0}, {node_1}) has no name attribute."
                )

            pipe_name = edge_data["name"]

            logger.debug(
                f"Creating pipe node '{pipe_name}' "
                f"between {model_node_0} and {model_node_1}"
            )

            # Calculate position between both connected nodes
            position_0 = self.nodes[model_node_0]["position"]
            position_1 = self.nodes[model_node_1]["position"]

            new_position = sg.LineString(
                [position_0, position_1]
            ).centroid

            # Create pipe node
            curr_pipe = self.add_pipe_node(
                name=pipe_name,
                position=new_position,
                logger=logger,
            )

            # Transfer all attributes from the original edge
            for attrib, value in edge_data.items():
                self.nodes[curr_pipe][attrib] = value

            # Calculate rotation for graphical representation
            rotation_angle = self.calc_angle(
                self.nodes[model_node_0]["position"],
                self.nodes[model_node_1]["position"],
                output="degrees",
            )

            self.nodes[curr_pipe]["rotation"] = rotation_angle

            # Store original edge information
            self.pipe_edge_mapping[curr_pipe] = (node_0, node_1)

            # Create connections between pipe node and its endpoints
            self.add_edge(curr_pipe, model_node_0)
            self.add_edge(curr_pipe, model_node_1)

            logger.debug(
                f"Pipe '{pipe_name}' imported "
                f"(rotation={rotation_angle:.1f} deg)"
            )

            pipe_count += 1

        logger.info(f"Pipe import completed: {pipe_count} pipes processed")
        logger.info("=== Pipe import completed ===")

    def import_from_uesgraph(self, uesgraph_input, logger=None):
        """Imports nodes and pipes from a building heating graph.

        Nodes are imported as model components.
        Physical pipe edges are transformed into pipe nodes.
        """

        if logger is None:
            logger = set_up_terminal_logger(
                f"{__name__}.SystemModelBuildingHeating.import_from_uesgraph"
            )

        logger.info("=== Starting building heating graph import ===")

        logger.debug(
            f"Input graph: {len(uesgraph_input.nodes())} nodes, "
            f"{len(uesgraph_input.edges())} edges"
        )

        # Step 1: Import nodes
        logger.info("Step 1: Importing nodes")
        self.import_nodes_from_uesgraph(
            uesgraph_input,
            logger=logger
        )

        # Step 2: Import pipes
        logger.info("Step 2: Importing pipes")
        self.import_pipes_from_uesgraph(
            uesgraph_input,
            logger=logger
        )

        # Step 3: Import graph attributes
        logger.info("Step 3: Importing graph attributes")

        for attrib, value in uesgraph_input.graph.items():
            self.graph[attrib] = value

        logger.info(
            f"Graph import completed: {len(self.nodes())} nodes, "
            f"{len(self.edges())} edges"
        )

        logger.debug(
            f"Supply nodes: {len(self.nodelist_supply)}"
        )
        logger.debug(
            f"Junction nodes: {len(self.nodelist_junction)}"
        )
        logger.debug(
            f"Apartment nodes: {len(self.nodelist_apartment)}"
        )
        logger.debug(
            f"Pipe nodes: {len(self.nodelist_pipe)}"
        )

        logger.info("=== Building heating graph import completed ===")

    def set_connection(self, remove_network_nodes=True, logger=None):
        """Sets connections between supply, apartments, pipes and junctions.

        The flow direction is determined by the topology of the building
        heating graph, starting from the supply node.

        Parameters
        ----------
        remove_network_nodes : bool
            If True, junction nodes are removed and their connections are
            clustered directly between the connected pipe nodes.
            If False, junction nodes remain in the model graph and receive
            their own Modelica representation.
        logger : logging.Logger, optional
            Logger instance for debugging.
        """

        if logger is None:
            logger = set_up_terminal_logger(
                f"{__name__}.SystemModelBuildingHeating.set_connection"
            )

        logger.info("=== Starting connection setup ===")
        logger.info(
            f"Edges: {len(self.edges())} | "
            f"Remove junction nodes: {remove_network_nodes}"
        )

        # Check supply node
        if len(self.nodelist_supply) != 1:
            raise ValueError(
                f"Expected exactly one supply node, "
                f"found {len(self.nodelist_supply)}."
            )

        supply_node = self.nodelist_supply[0]

        # The model graph must represent a tree
        if not nx.is_tree(self):
            raise ValueError(
                "The building heating model graph must be a connected tree."
            )

        # Calculate distances from the supply node
        distances = nx.single_source_shortest_path_length(
            self, supply_node
        )

        logger.debug("Distances from supply node calculated.")

        # Store upstream and downstream nodes for each pipe
        for pipe in self.nodelist_pipe:

            neighbors = list(self.neighbors(pipe))

            if len(neighbors) != 2:
                raise ValueError(
                    f"Pipe '{self.nodes[pipe]['name']}' "
                    f"must connect exactly two nodes."
                )

            node_0, node_1 = neighbors

            distance_0 = distances[node_0]
            distance_1 = distances[node_1]

            if abs(distance_0 - distance_1) != 2:
                raise ValueError(
                    f"Cannot determine flow direction for pipe "
                    f"'{self.nodes[pipe]['name']}'."
                )

            if distance_0 < distance_1:
                upstream_node = node_0
                downstream_node = node_1
            else:
                upstream_node = node_1
                downstream_node = node_0

            self.nodes[pipe]["upstream_node"] = upstream_node
            self.nodes[pipe]["downstream_node"] = downstream_node

        # Determine port indices for junction nodes
        junction_port_indices = {}

        for junction in self.nodelist_junction:
            junction_port_indices[junction] = {
                neighbor: index
                for index, neighbor in enumerate(self.neighbors(junction))
            }

        # Assign connections to all edges
        logger.info("Step 1: Assigning component connections")

        for node_0, node_1 in self.edges():

            # Identify pipe node and connected component node
            if node_0 in self.nodelist_pipe:
                pipe_node = node_0
                component_node = node_1
                pipe_is_node_0 = True

            elif node_1 in self.nodelist_pipe:
                pipe_node = node_1
                component_node = node_0
                pipe_is_node_0 = False

            else:
                raise ValueError(
                    f"Invalid model graph edge: {node_0} <-> {node_1}. "
                    f"Every edge must connect a pipe node to a component node."
                )

            pipe_name = self.nodes[pipe_node]["name"]
            component_data = self.nodes[component_node]
            component_name = component_data["name"]
            component_type = component_data["node_type"]

            # Determine pipe port from topology
            if component_node == self.nodes[pipe_node]["upstream_node"]:
                pipe_port = "port_a"
            else:
                pipe_port = "port_b"

            pipe_connection = f"pipe{pipe_name}.{pipe_port}"
            pipe_connection_R = f"pipe{pipe_name}R.{pipe_port}"

            # Determine component ports
            if component_type == "supply":

                component_connection = (
                    f"supply{component_name}.port_b"
                )
                component_connection_R = (
                    f"supply{component_name}.port_a"
                )

            elif component_type == "apartment":

                component_connection = (
                    f"demand{component_name}.port_a"
                )
                component_connection_R = (
                    f"demand{component_name}.port_b"
                )

            elif component_type == "junction":

                if remove_network_nodes:
                    component_connection = component_node
                    component_connection_R = component_node

                else:
                    port_index = junction_port_indices[
                        component_node
                    ][pipe_node]

                    component_connection = (
                        f"junction{component_name}.ports[{port_index}]"
                    )
                    component_connection_R = (
                        f"junction{component_name}R.ports[{port_index}]"
                    )

            else:
                raise ValueError(
                    f"Unknown component type '{component_type}' "
                    f"for node '{component_name}'."
                )

            # Assign connections according to edge order
            edge_data = self.edges[node_0, node_1]

            if pipe_is_node_0:
                edge_data["con1"] = pipe_connection
                edge_data["con1R"] = pipe_connection_R
                edge_data["con2"] = component_connection
                edge_data["con2R"] = component_connection_R

            else:
                edge_data["con1"] = component_connection
                edge_data["con1R"] = component_connection_R
                edge_data["con2"] = pipe_connection
                edge_data["con2R"] = pipe_connection_R

        logger.info("Component connections assigned.")

        # Remove junction nodes and connect pipes directly
        if remove_network_nodes:

            logger.info("Step 2: Removing and clustering junction nodes")

            for junction in list(self.nodelist_junction):

                neighbors = list(self.neighbors(junction))

                if len(neighbors) < 2:
                    raise ValueError(
                        f"Junction '{self.nodes[junction]['name']}' "
                        f"must connect at least two pipes."
                    )

                # Store the pipe connections at the junction
                ports = {}

                for pipe_node in neighbors:

                    edge_data = self.edges[junction, pipe_node]

                    if "pipe" in str(edge_data["con1"]):
                        forward = edge_data["con1"]
                        return_ = edge_data["con1R"]

                    else:
                        forward = edge_data["con2"]
                        return_ = edge_data["con2R"]

                    ports[pipe_node] = {
                        "forward": forward,
                        "return": return_,
                    }

                # Connect all pipes through the first pipe
                first_pipe = neighbors[0]

                for curr_pipe in neighbors[1:]:

                    self.add_edge(
                        first_pipe,
                        curr_pipe,
                        con1=ports[first_pipe]["forward"],
                        con2=ports[curr_pipe]["forward"],
                        con1R=ports[first_pipe]["return"],
                        con2R=ports[curr_pipe]["return"],
                    )

                # Remove junction node
                junction_name = self.nodes[junction]["name"]

                self.remove_node(junction)
                self.nodelist_junction.remove(junction)

                if self.nodes_by_name.get(junction_name) == junction:
                    del self.nodes_by_name[junction_name]

                # Remove stale source-node mapping
                for source_node, model_node in list(
                    self.uesgraph_node_mapping.items()
                ):
                    if model_node == junction:
                        del self.uesgraph_node_mapping[source_node]

                logger.debug(
                    f"Junction '{junction_name}' removed and connections clustered."
                )

            logger.info("Junction clustering completed.")

        else:

            logger.info(
                "Step 2: Keeping junction nodes as Modelica components"
            )

            for junction in self.nodelist_junction:
                self.nodes[junction]["degree"] = self.degree(junction)

        logger.info(
            f"=== Connection setup completed: "
            f"{len(self.nodes())} nodes, {len(self.edges())} edges ==="
        )

    def write_network_connections(self):
        """Write the rendered Modelica code for the network connections.

        Returns
        -------
        mo_con : str
            Rendered Modelica code for the network connections.
        """

        dir_templates_network = os.path.join(
            self.template_directory, "network"
        )

        mo_con = ""

        template_connections = Template(
            filename=os.path.join(
                dir_templates_network,
                "connections",
                "supply_network.mako",
            )
        )

        for node_0, node_1 in self.edges():

            edge_data = self.edges[node_0, node_1]

            # Get node positions
            position_0 = self.nodes[node_0]["position"]
            position_1 = self.nodes[node_1]["position"]

            x1 = position_0.x
            y1 = position_0.y
            x2 = position_1.x
            y2 = position_1.y

            # Supply network connection
            mo_con += template_connections.render_unicode(
                con1=edge_data["con1"],
                con2=edge_data["con2"],
                x1=x1,
                y1=y1,
                x2=x2,
                y2=y2,
            )

            # Return network connection
            if self.add_return_network:

                # Offset return connections at apartment nodes
                if (
                    self.nodes[node_0]["node_type"] == "apartment"
                    or self.nodes[node_1]["node_type"] == "apartment"
                ):
                    x1_return = x1 - 5
                    y1_return = y1 - 5
                    x2_return = x2 - 5
                    y2_return = y2 - 5

                else:
                    x1_return = x1
                    y1_return = y1
                    x2_return = x2
                    y2_return = y2

                mo_con += template_connections.render_unicode(
                    con1=edge_data["con1R"],
                    con2=edge_data["con2R"],
                    x1=x1_return,
                    y1=y1_return,
                    x2=x2_return,
                    y2=y2_return,
                )

        return mo_con

    def write_pipe_definitions(self):
        """Write the rendered Modelica code for the pipe model definitions."""

        mo_pipes = ""

        # Supply node provides initial temperatures
        supply_data = self.nodes[self.nodelist_supply[0]]

        T_supply = supply_data["TIn"]
        T_return = supply_data["TReturn"]

        for node in self.nodelist_pipe:

            node_data = self.nodes[node].copy()

            assert "comp_model" in node_data, (
                "No component model specified for pipe."
            )

            # Map graph attributes to SimplePipe parameters
            node_data["length"] = node_data["length_m"]
            node_data["dh"] = node_data["diameter_m"]

            # Convert volume flow [l/h] to mass flow [kg/s]
            node_data["m_flow_nominal"] = (
                node_data["v_soll_lh"]
                * self.rho_water
                / 3.6e6
            )

            # Initial temperature of supply pipe
            node_data["T_start"] = T_supply

            template_path = node_data.get("template_path")

            pipe_template = UESTemplates(
                model_name=node_data["comp_model"],
                model_type="Pipe",
                template_path=template_path
            )

            # Render supply pipe
            mo_pipes += pipe_template.render(
                node_data=node_data
            ) + "\n"

            # Render return pipe
            if self.add_return_network:

                return_node_data = node_data.copy()

                return_node_data["name"] += "R"
                return_node_data["T_start"] = T_return

                return_node_data["position"] = sg.Point(
                    node_data["position"].x - 5,
                    node_data["position"].y - 5
                )

                mo_pipes += pipe_template.render(
                    node_data=return_node_data
                )

            if node != self.nodelist_pipe[-1]:
                mo_pipes += "\n"

        return mo_pipes

    def write_demand_definitions(self):
        """Write the rendered Modelica code for the apartment definitions.

        Returns
        -------
        mo_demands : str
            Rendered Modelica code for the apartment definitions.
        """

        mo_demands = ""

        apartments = self.nodelist_apartment

        for i, node in enumerate(apartments):

            msg = "No component model specified"
            assert "comp_model" in self.nodes[node], msg

            # Get custom template path if available
            if "template_path" in self.nodes[node]:
                template_path = self.nodes[node]["template_path"]
            else:
                template_path = None

            model = self.nodes[node]["comp_model"]

            # Copy node data to avoid modifying the original graph
            node_data = self.nodes[node].copy()

            # Collect KV values from heated rooms
            kv_parameters = {}

            rooms = node_data.get("apartment_data", {}).get("raeume", [])

            for room in rooms:

                kv = room.get("kv")

                # Skip rooms without a radiator
                if room.get("heizung") is None:
                    continue

                room_name = room.get("raumbezeichnung")

                if not room_name:
                    raise ValueError(
                        "Room with KV value has no room designation."
                    )

                parameter_name = self._get_kv_parameter_name(room_name)

                if parameter_name in kv_parameters:
                    raise ValueError(
                        f"Duplicate KV parameter name: {parameter_name}"
                    )

                if self.hydraulic_balancing:

                    kv = room.get("kv")

                    if kv is None:
                        raise ValueError(
                            f"No calculated KV value available for room "
                            f"'{room_name}' in apartment '{node_data['name']}'."
                        )

                    kv_value = float(kv)

                else:
                    kv_value = 1.0

                kv_parameters[parameter_name] = kv_value

            # Add KV parameters for UESTemplates
            node_data["kv_parameters"] = kv_parameters

            # Create demand template
            demand_template = UESTemplates(
                model_name=model,
                model_type="Demand",
                template_path=template_path
            )

            mo_demand = demand_template.render(
                node_data=node_data,
                i=i,
                number_of_instances=len(apartments),
                package_name=self.model_name
            )

            mo_demands += mo_demand

            if node != apartments[-1]:
                mo_demands += "\n"

        return mo_demands

    def write_supply_definitions(self):
        """Write the supply model and its input signals."""

        mo_supplies = ""

        supplies = self.nodelist_supply

        for i, node in enumerate(supplies):

            node_data = self.nodes[node]

            assert "comp_model" in node_data, (
                "No component model specified for supply."
            )

            supply_template = UESTemplates(
                model_name=node_data["comp_model"],
                model_type="Supply",
                template_path=node_data.get("template_path")
            )

            connector_list = supply_template.call_function(
                "get_connector_names"
            )

            # Render SourceIdeal
            mo_supplies += supply_template.render(
                node_data=node_data,
                i=i,
                number_of_instances=len(supplies)
            )

            name = node_data["name"]

            for connector in connector_list:

                if connector not in node_data:
                    raise ValueError(
                        f"Supply node '{name}' is missing "
                        f"input parameter '{connector}'."
                    )

                source_name = f"source_{name}_{connector}"

                # Dynamic supply temperature using a sine signal
                if connector == "TIn":

                    offset_name = f"{name}_TIn_offset"
                    amplitude_name = f"{name}_TIn_amplitude"
                    frequency_name = f"{name}_TIn_frequency"
                    start_time_name = f"{name}_TIn_startTime"

                    mo_supplies += (
                        f"\n  parameter Real {offset_name}(unit=\"K\") "
                        f"= {node_data[connector]};\n"
                    )

                    mo_supplies += (
                        f"  parameter Real {amplitude_name}(unit=\"K\") "
                        f"= {self.TIn_amplitude};\n"
                    )

                    mo_supplies += (
                        f"  parameter Real {frequency_name}(unit=\"Hz\") "
                        f"= {self.TIn_frequency};\n"
                    )

                    mo_supplies += (
                        f"  parameter Real {start_time_name}(unit=\"s\") "
                        f"= {self.TIn_startTime};\n"
                    )

                    mo_supplies += (
                        f"  Modelica.Blocks.Sources.Sine {source_name}(\n"
                        f"    amplitude={amplitude_name},\n"
                        f"    f={frequency_name},\n"
                        f"    offset={offset_name},\n"
                        f"    startTime={start_time_name});\n"
                    )

                # Constant supply inputs, e.g. dpIn
                else:

                    parameter_name = f"{name}_{connector}_value"

                    unit = {
                        "dpIn": "Pa",
                    }.get(connector, "")

                    unit_attribute = (
                        f'(unit="{unit}")' if unit else ""
                    )

                    mo_supplies += (
                        f"\n  parameter Real {parameter_name}"
                        f"{unit_attribute} = {node_data[connector]};\n"
                    )

                    mo_supplies += (
                        f"  Modelica.Blocks.Sources.RealExpression "
                        f"{source_name}(y={parameter_name});\n"
                    )

            if node != supplies[-1]:
                mo_supplies += "\n"

        return mo_supplies

    def write_annotations(self):
        """Write the rendered Modelica code for annotations

        Returns
        -------
        mo_ann : str
            Rendered Modelica code for the annotations
        """
        dir_templates_network = os.path.join(self.template_directory, "network")

        mo_ann = "  annotation (\n"

        template_diagram = Template(
            filename=os.path.join(dir_templates_network, "annotations", "diagram.mako")
        )
        margin_x = 15.0
        margin_y = 15.0

        diagram = template_diagram.render_unicode(
            min_x=self.min_position.x - margin_x,
            min_y=self.min_position.y - margin_y,
            max_x=self.max_position.x + margin_x,
            max_y=self.max_position.y + margin_y,
        )
        mo_ann += diagram

        uses = "    uses("
        for library in self.uses:
            if library != self.uses[-1]:
                uses += "{},".format(library)
            else:
                uses += "{}),\n".format(library)
        mo_ann += uses

        template_documentation = Template(
            filename=os.path.join(
                dir_templates_network, "annotations", "documentation.mako"
            )
        )
        documentation = template_documentation.render_unicode(
            documentation=self.documentation,
            now=datetime.datetime.now(),
            version=self.version_info['uesgraphs_version'],
        )
        mo_ann += documentation

        template_experiment = Template(
            filename=os.path.join(
                dir_templates_network, "annotations", "experiment.mako"
            )
        )
        experiment = template_experiment.render_unicode(
            stop_time=self.stop_time,
            interval=self.timestep,
            solver=self.solver,
            tolerance=self.tolerance,
        )
        mo_ann += experiment
        mo_ann += "  );\n"

        return mo_ann

    def write_medium_definition(self):
        """Write the rendered Modelica code for the medium definitions."""

        mo_medium = (
            f'  replaceable package Medium = {self.medium} '
            '"Medium in the system" '
            'annotation(choicesAllMatching=true);\n\n'
        )

        mo_medium += (
            f'  replaceable package MediumAir = {self.medium_air} '
            '"Medium within the room";\n\n'
        )

        return mo_medium

    def write_weather_definitions(self):
        """Write the weather data model definitions."""

        if self.weather_file is None:
            raise ValueError("No weather file specified.")

        weather_file = json.dumps(os.fspath(self.weather_file))

        mo_weather = f"""
        AixLib.BoundaryConditions.WeatherData.Bus weaBus;

        AixLib.BoundaryConditions.WeatherData.ReaderTMY3 weaDat(
            filNam={weather_file});

        Modelica.Thermal.HeatTransfer.Sources.PrescribedTemperature varTemp;

        """

        return mo_weather

    def write_pipe_temperature_definitions(self):
        """Write fixed ambient temperature sources for all pipes."""

        mo_temperature = ""

        for node in self.nodelist_pipe:

            name = self.nodes[node]["name"]

            # Supply pipe
            mo_temperature += (
                f"  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature "
                f"fixedTemp_{name}[pipe{name}.nNodes]"
                f"(each T=T_pipe_ambient);\n"
            )

            # Return pipe
            if self.add_return_network:

                mo_temperature += (
                    f"  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature "
                    f"fixedTemp_{name}R[pipe{name}R.nNodes]"
                    f"(each T=T_pipe_ambient);\n"
                )

        return mo_temperature

    def write_input_connections(self):
        """Write connections for supply inputs and pipe temperatures."""

        mo_con = ""

        # Supply input connections
        for node in self.nodelist_supply:

            node_data = self.nodes[node]
            name = node_data["name"]

            supply_template = UESTemplates(
                model_name=node_data["comp_model"],
                model_type="Supply",
                template_path=node_data.get("template_path")
            )

            connector_list = supply_template.call_function(
                "get_connector_names"
            )

            for connector in connector_list:

                mo_con += (
                    f"  connect(source_{name}_{connector}.y, "
                    f"supply{name}.{connector});\n"
                )

        # Pipe ambient temperature connections
        for node in self.nodelist_pipe:

            name = self.nodes[node]["name"]

            mo_con += (
                f"  connect(pipe{name}.heatPorts, "
                f"fixedTemp_{name}.port);\n"
            )

            if self.add_return_network:
                mo_con += (
                    f"  connect(pipe{name}R.heatPorts, "
                    f"fixedTemp_{name}R.port);\n"
                )

        return mo_con

    def write_weather_connections(self):
        """Write the connections between weather data and apartments."""

        mo_con = ""

        # Weather reader to weather bus
        mo_con += (
            "  connect(weaDat.weaBus, weaBus);\n"
        )

        # Outside air temperature
        mo_con += (
            "  connect(weaBus.TDryBul, varTemp.T);\n"
        )

        # Connect weather data to all apartments
        for node in self.nodelist_apartment:

            name = self.nodes[node]["name"]

            mo_con += (
                f"  connect(varTemp.port, demand{name}.thermOutside);\n"
            )

            mo_con += (
                f"  connect(weaBus.winSpe, demand{name}.WindSpeed);\n"
            )

        mo_con += "\n"

        return mo_con

    def get_solar_facade_data(self):
        """Calculate solar facade azimuths from reference orientations."""

        reference_azimuths = {
            "Nord": 0.0,
            "Ost": 90.0,
            "Sued": 180.0,
            "West": 270.0,
        }

        orientation_mapping = {
            "N": "Nord",
            "NORD": "Nord",
            "NORTH": "Nord",

            "S": "Sued",
            "SÜD": "Sued",
            "SUED": "Sued",
            "SOUTH": "Sued",

            "E": "Ost",
            "O": "Ost",
            "OST": "Ost",
            "EAST": "Ost",

            "W": "West",
            "WEST": "West",
        }

        if not hasattr(self, "kompass_B_deg"):
            raise ValueError(
                "No compass orientation specified. "
                "Set kompass_B_deg in create_model()."
            )

        orientation_offset = self.kompass_B_deg - 180.0

        facades = {}

        for apartment in self.nodelist_apartment:

            apartment_data = self.nodes[apartment]["apartment_data"]
            rooms = apartment_data["raeume"]

            for room_index, room_data in enumerate(rooms):

                windows = room_data.get("fenster", [])

                if isinstance(windows, dict):
                    windows = [windows]

                for window_index, window in enumerate(windows):

                    window_area = window.get("fenster_flaeche_m2", 0)

                    if window_area <= 0:
                        continue

                    orientation = window.get("referenzausrichtung")

                    if orientation is None:
                        raise ValueError(
                            f"Missing window orientation in apartment "
                            f"'{self.nodes[apartment]['name']}', "
                            f"room index {room_index}, "
                            f"window index {window_index}."
                        )

                    orientation_key = str(orientation).strip().upper()

                    if orientation_key not in orientation_mapping:
                        raise ValueError(
                            f"Unknown window orientation '{orientation}' "
                            f"in apartment '{self.nodes[apartment]['name']}'."
                        )

                    reference_direction = orientation_mapping[
                        orientation_key
                    ]

                    # Calculate real compass bearing
                    compass_bearing = (
                        reference_azimuths[reference_direction]
                        + orientation_offset
                    ) % 360.0

                    # Convert to Modelica SolarFassade azimuth
                    azimuth_deg = compass_bearing - 180.0

                    azimuth_rad = math.radians(azimuth_deg)

                    facades[reference_direction] = azimuth_rad

        # The current Wohneinheit model has two solar inputs:
        # A = reference North, B = reference South.
        for direction in ["Nord", "Sued"]:

            if direction not in facades:
                raise ValueError(
                    f"Required facade '{direction}' not found in apartment data."
                )

        return facades

    def write_solar_facade_definitions(self):
        """Write the solar facade model definitions."""

        mo_facades = ""

        facades = self.get_solar_facade_data()

        facade_mapping = {
            "A": "Nord",
            "B": "Sued",
        }

        for side, direction in facade_mapping.items():

            azimuth = facades[direction]

            mo_facades += (
                f"  SolarFassade solFass_{side}("
                f"azi={azimuth:.12g});\n"
            )

        return mo_facades

    def write_solar_weather_connections(self):
        """Connect weather bus and solar facades to apartments."""

        mo_connections = ""

        facades = self.get_solar_facade_data()

        facade_mapping = {
            "A": "Nord",
            "B": "Sued",
        }

        # Connect weather bus to both facade models
        for side, direction in facade_mapping.items():

            if direction not in facades:
                raise ValueError(
                    f"Required solar facade '{direction}' not found."
                )

            mo_connections += (
                f"  connect(weaBus, solFass_{side}.weaBus);\n"
            )

        # Connect facade radiation to apartment inputs
        for node in self.nodelist_apartment:

            name = self.nodes[node]["name"]

            mo_connections += (
                f"  connect(solFass_A.solarRad, "
                f"demand{name}.solarRad_A);\n"
            )

            mo_connections += (
                f"  connect(solFass_B.solarRad, "
                f"demand{name}.solarRad_B);\n"
            )

        return mo_connections

    def write_network_model(self, save_at):
        """Write the building heating model to a Modelica code file.

        Parameters
        ----------
        save_at : str
            Path where the Modelica file is saved.
        """

        name_file = os.path.join(
            save_at,
            self.model_name + ".mo"
        )

        with open(name_file, "wt", newline="") as out_file:

            out_file.write(
                f"within {self.model_name};\n\n"
            )

            # Model declaration
            out_file.write(
                f"model {self.model_name}\n"
            )

            out_file.write(
                f'  "{self.doc_string}"\n'
            )

            out_file.write(
                "  extends Modelica.Icons.Example;\n\n"
            )

            # Medium definitions
            out_file.write(
                self.write_medium_definition()
            )

            # General Modelica system
            out_file.write(
                "  inner Modelica.Fluid.System system;\n\n"
            )

            # Ambient temperature around heating pipes
            out_file.write(
                "  parameter Modelica.Units.SI.Temperature "
                "T_pipe_ambient = 289.15 "
                '"Ambient temperature around heating pipes";\n\n'
            )

            # Supply definitions
            out_file.write(
                self.write_supply_definitions()
            )
            out_file.write("\n")

            # Apartment definitions
            out_file.write(
                self.write_demand_definitions()
            )
            out_file.write("\n")

            # Pipe definitions
            out_file.write(
                self.write_pipe_definitions()
            )
            out_file.write("\n")

            # Pipe ambient temperature sources
            out_file.write(
                self.write_pipe_temperature_definitions()
            )
            out_file.write("\n")

            # Weather definitions
            out_file.write(
                self.write_weather_definitions()
            )
            out_file.write("\n")

            # Solar facade definitions
            out_file.write(
                self.write_solar_facade_definitions()
            )
            out_file.write("\n")

            # Equation section
            out_file.write("equation\n")

            # Hydraulic network connections
            out_file.write(
                self.write_network_connections()
            )
            out_file.write("\n")

            # Supply inputs and pipe heat transfer
            out_file.write(
                self.write_input_connections()
            )
            out_file.write("\n")

            # Weather and solar connections
            out_file.write(
                self.write_weather_connections()
            )
            out_file.write("\n")

            # Weather bus connections to solar facades
            out_file.write(
                self.write_solar_weather_connections()
            )
            out_file.write("\n")

            # Annotations
            out_file.write(
                self.write_annotations()
            )

            # End model
            out_file.write(
                f"end {self.model_name};\n"
            )

    def write_modelica_package(self, save_at):
        """Writes the building heating model to a Modelica package."""

        # Create package directory
        dir_dest = os.path.join(save_at, self.model_name)
        os.makedirs(dir_dest, exist_ok=True)

        # Write metadata
        if self.meta_data:
            with open(
                os.path.join(dir_dest, "meta_data.txt"), "w"
            ) as outfile:
                json.dump(self.meta_data, outfile, indent=2)

        # Write package.mo
        with open(
            os.path.join(dir_dest, "package.mo"), "w"
        ) as package_mo:

            package_mo.write("within ;\n")
            package_mo.write(
                f'package {self.model_name} '
                f'"Package created with uesgraphs version '
                f'{self.version_info["uesgraphs_version"]}"\n'
            )
            package_mo.write(f"end {self.model_name};\n")

        # Create Resources directory
        dir_resources = os.path.join(dir_dest, "Resources")
        os.makedirs(dir_resources, exist_ok=True)

        dir_inputs = os.path.join(dir_resources, "Inputs")
        os.makedirs(dir_inputs, exist_ok=True)

        # Copy required Modelica component models
        self.copy_modelica_components(dir_dest)

        # Write package.order
        with open(
            os.path.join(dir_dest, "package.order"), "w"
        ) as package_ord:

            package_ord.write("Wohneinheit\n")
            package_ord.write("SolarFassade\n")
            package_ord.write(f"{self.model_name}\n")

        # Generate the building heating model
        self.write_network_model(save_at=dir_dest)

    def copy_modelica_components(self, dir_dest):
        """Copy the required Modelica component models into the package."""

        component_names = [
            "Wohneinheit",
            "SolarFassade",
        ]

        for component_name in component_names:

            source_file = os.path.join(
                self.modelica_component_directory,
                f"{component_name}.mo"
            )

            destination_file = os.path.join(
                dir_dest,
                f"{component_name}.mo"
            )

            if not os.path.isfile(source_file):
                raise FileNotFoundError(
                    f"Modelica component not found: {source_file}"
                )

            with open(source_file, "r", encoding="utf-8-sig") as file:
                content = file.read()

            # Assign the component to the generated Modelica package
            within_pattern = re.compile(
                r"(?m)^\s*within\s+[^;]*;"
            )

            if within_pattern.search(content):
                content = within_pattern.sub(
                    f"within {self.model_name};",
                    content,
                    count=1
                )
            else:
                content = (
                    f"within {self.model_name};\n\n"
                    + content
                )

            with open(destination_file, "w", encoding="utf-8") as file:
                file.write(content)