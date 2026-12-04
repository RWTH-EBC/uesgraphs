import logging
import pandas as pd
#from AixLib.AixLib.Resources.Images.Media.Water.Detailed.plotCp import cp
import numpy as np
import casadi as ca

#Changed to var path
from pathlib import Path
import os
SCRIPT_DIR = Path(__file__).resolve().parent
os.chdir(SCRIPT_DIR)
DATA_DIR = SCRIPT_DIR / "inputs_meas"
RESULTS_DIR = SCRIPT_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)
FMU_PATH = str(SCRIPT_DIR / "FMU/FMU_Model.fmu")
GRAPH_PATH = str(SCRIPT_DIR / "uesgraphs_simplified.json")

from agentlib_mpc.models.casadi_model import (
    CasadiModel,
    CasadiInput,
    CasadiState,
    CasadiParameter,
    CasadiOutput,
    CasadiModelConfig,
)
from agentlib.utils.multi_agent_system import LocalMASAgency
from agentlib_mpc.modules.mpc.mpc_full import MPC
import agentlib as al

import time

import uesgraphs as ug
import networkx as nx

logger = logging.getLogger(__name__)
#Import different config files for different agents

# Logging aktivieren, damit wir sehen, was Agentlib und IPOPT machen
logging.basicConfig(level=logging.INFO)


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

def graph_preprocessing(json_path):
    """Erzeugt eine Rechenreihenfolge für ein radiales Supply-Netz."""

    uesgraph = ug.UESGraph()
    uesgraph.from_json(path=json_path, network_type="heating")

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

def create_network_data(directed_graph, topological_order):

    pipes = []

    for node_from, node_to, data in directed_graph.edges(data=True):

        pipe_id = data.get("pipeID", f"{node_from}{node_to}")

        pipes.append({
            "from_node": node_from,
            "to_node": node_to,
            "pipe_id": pipe_id,
            "length": data["length"],
            "diameter": data["diameter"],
            "kIns": data["kIns"],
            "dIns": data["dIns"],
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
    }

def build_simulator_variables(network_data):

    sim_inputs = []
    sim_outputs = []

    for pipe in network_data["pipes"]:
    
        pipe_id = pipe["pipe_id"]

        sim_outputs.extend([
            {
                "name": f"T_sup_{pipe_id}",
                "alias": f"T_sup_{pipe_id}",
                "shared": True,
            }
        ])

    for station in network_data["substations"]:

        sid = station["name"]

        sim_inputs.extend([

            {
                "name": f"m_primary_{sid}",
                "alias": f"m_primary_{sid}",
                "source": "myMPCAgent",
                "value": 2.0,
            },

            {
                "name": f"m_secondary_{sid}",
                "alias": f"m_secondary_{sid}",
                "source": "myMPCAgent",
                "value": 2.0,
            },

            {
                "name": f"Q_dem_{sid}",
                "alias": f"Q_dem_{sid}_cur",
                "source": "PredictorAgent",
                "value": 0.0,
            },
        ])

        sim_outputs.extend([
            
            {
                "name": f"T_top_{sid}",
                "alias": f"T_top_{sid}",
                "shared": True,
            },
            {
                "name": f"T_bottom_{sid}",
                "alias": f"T_bottom_{sid}",
                "shared": True,
            },
        ])

    sim_inputs.extend([
        {
            "name": "T_ground",
            "alias": "T_ground_cur",
            "source": "PredictorAgent",
            "value": 283.15,
        },
        {
            "name": "T_sup_source",
            "alias": "T_sup_source",
            "value": 319.15,
        },
    ])

    return sim_inputs, sim_outputs

def build_mpc_variables(network_data, q_init, t_ground_init):

    mpc_inputs = []
    mpc_controls = []
    mpc_states = []

    for pipe in network_data["pipes"]:
        
        pipe_id = pipe["pipe_id"]
        mpc_states.extend([
            
            {
                "name": f"T_sup_{pipe_id}",
                "value": 317.15,
                "lb": 303.15,
                "ub": 319.15,
                "source": "SimAgent",
            },
        ])

    for station in network_data["substations"]:

        sid = station["name"]

        mpc_inputs.append({
            "name": f"Q_dem_{sid}",
            "alias": f"Q_dem_{sid}",
            "source": "PredictorAgent",
            "value": q_init[f"Q_dem_{sid}"],
            "interpolation_method": "previous",
        })

        mpc_controls.extend([

            {
                "name": f"m_primary_{sid}",
                "value": 2.0,
                "lb": 0.01,
                "ub": 4.0,
            },

            {
                "name": f"m_secondary_{sid}",
                "value": 2.0,
                "lb": 0.1,
                "ub": 7.0,
            },
        ])

        mpc_states.extend([

            {
                "name": f"T_top_{sid}",
                "value": 318.15,
                "lb": 278.15,
                "ub": 355.15,
                "source": "SimAgent",
            },

            {
                "name": f"T_bottom_{sid}",
                "value": 298.15,
                "lb": 278.15,
                "ub": 355.15,
                "source": "SimAgent",
            },
        ])

    mpc_inputs.extend([
        {
            "name": "T_ground",
            "alias": "T_ground",
            "source": "PredictorAgent",
            "value": t_ground_init,
            "interpolation_method": "previous",
        },
        {
            "name": "T_sup_source",
            "alias": "T_sup_source",
            "value": 319.15,
        },
    ])

    return mpc_inputs, mpc_controls, mpc_states

def build_predictor_outputs(network_data):

    outputs: list[al.AgentVariable] = []

    outputs = [
        al.AgentVariable(
            name="T_ground",
            type="pd.Series",
        ),
        al.AgentVariable(
            name="T_ground_cur",
            type="float",
            value=283.15,
        ),
    ]

    for station in network_data["substations"]:

        sid = station["name"]

        outputs.extend([
            al.AgentVariable(
                name=f"Q_dem_{sid}",
                type="pd.Series",
            ),
            al.AgentVariable(
                name=f"Q_dem_{sid}_cur",
                type="float",
                value=0.0,
            ),
        ])

    return outputs

def build_model_variables(network_data):

    inputs: list[CasadiInput] = [
        
        CasadiInput(
            name="T_sup_source",
            unit="K",
        ),

        CasadiInput(
            name="T_ground",
            unit="K",
        ),
    ]

    states: list[CasadiState] = []

    parameters: list[CasadiParameter] = [
        CasadiParameter(
            name="cp_water",
            value=4180.0,
            unit="J/kgK",
        ),

        CasadiParameter(
            name="rho_water",
            value=1000.0,
            unit="kg/m3",
        ),

        CasadiParameter(
            name="d_iso",
            value=0.1,
            unit="m",
        ),

        CasadiParameter(
            name="k_iso",
            value=0.026,
            unit="W/mK",
        ),

        # ----------------------------------------------------------
        # Storage
        # ----------------------------------------------------------

        CasadiParameter(
            name="V_storage",
            value=2.0,
            unit="m3",
        ),

        CasadiParameter(
            name="UA_storage",
            value=2.5,
            unit="W/K",
        ),

        # ----------------------------------------------------------
        # Heat exchanger epsilon
        # ----------------------------------------------------------

        CasadiParameter(
            name="epsilon_hx",
            value=0.8,
            unit="-",
        ),

        # ----------------------------------------------------------
        # Building fixed temperature difference
        # ----------------------------------------------------------

        CasadiParameter(
            name="DeltaT_building",
            value=14.0,
            unit="K",
        ),

        # ----------------------------------------------------------
        # Reference values
        # ----------------------------------------------------------

        CasadiParameter(
            name="Q_ref",
            value=400000.0,
            unit="W",
        ),

        CasadiParameter(
            name="m_primary_ref",
            value=3.0,
            unit="kg/s",
        ),

        CasadiParameter(
            name="T_outside",
            value=289.15,
            unit="K",
        ),
    ]

    for station in network_data["substations"]:

        sid = station["name"]

        inputs.extend([
            
            CasadiInput(
                name=f"m_primary_{sid}",
                unit="kg/s",
            ),
            CasadiInput(
                name=f"m_secondary_{sid}",
                unit="kg/s",
            ),
            CasadiInput(
                name=f"Q_dem_{sid}",
                unit="W",
            ),
        ])

        states.extend([
            CasadiState(
                name=f"T_top_{sid}",
                unit="K",
            ),
    
            CasadiState(
                name=f"T_bottom_{sid}",
                unit="K",
            ),
            CasadiState(
                name=f"slack_T_top_{sid}",
                unit="K",
            ),
        ])

    for pipe in network_data["pipes"]:
        
        pid = pipe["pipe_id"]

        states.append(
            CasadiState(
                name=f"T_sup_{pid}",
                value=319.15,
                unit="K",
            ),
        )

    return inputs, states, parameters

class DistrictHeatingModelConfig(CasadiModelConfig):
    
    substations: list[dict]
    pipes: list[dict]
    topological_order: list[int]


class DistrictHeatingModel(CasadiModel):

    config: DistrictHeatingModelConfig
    pipes: list[dict]
    substations: list[dict]
    topological_order: list

    def setup_system(self):

        pipes = self.config.pipes
        substations = self.config.substations
        topological_order = self.config.topological_order

        source_node = topological_order[0]
        
        cp = self.cp_water
        rho = self.rho_water
        T_ground = self.T_ground

        # ==========================================================
        # HELPER FUNCTIONS
        # ==========================================================

        def ode_pipe(m_dot, T_in, T_state, M, UA):
            return (
                m_dot * cp * (T_in - T_state)
                - UA * (T_state - T_ground)
            ) / (M * cp)

        m_primary = {}
        m_secondary = {}
        Q_dem = {}

        T_top = {}
        T_bottom = {}
        slack_T_top = {}

        for station in substations:

            sid = station["name"]

            m_primary[sid] = self.get(
                f"m_primary_{sid}"
            )

            m_secondary[sid] = self.get(
                f"m_secondary_{sid}"
            )

            Q_dem[sid] = self.get(
                f"Q_dem_{sid}"
            )

            T_top[sid] = self.get(
                f"T_top_{sid}"
            )

            T_bottom[sid] = self.get(
                f"T_bottom_{sid}"
            )

            slack_T_top[sid] = self.get(
                f"slack_T_top_{sid}"
            )

        # ==========================================================
        # NETWORK STRUCTURE
        # ==========================================================

        children = {
            node: [] for node in topological_order
        }

        outgoing_pipes = {
            node: [] for node in topological_order
        }

        stations_at_node = {
            node: [] for node in topological_order
        }

        for pipe in pipes:

            node_from = pipe["from_node"]
            node_to = pipe["to_node"]

            children[node_from].append(node_to)
            outgoing_pipes[node_from].append(pipe)

        for station in substations:

            node = station["node"]

            if node not in stations_at_node:
                raise ValueError(
                    f"Node of {node} Station "
                    f"{station['name']} is not in the supply network."
                )

            stations_at_node[node].append(station)
        
        # ==========================================================
        # PRIMARY MASS FLOWS
        # ==========================================================

        node_flows = {}

        for node in reversed(topological_order):

            # Lokale Entnahme am Knoten
            local_flow = sum(
                m_primary[station["name"]]
                for station in stations_at_node[node]
            )

            # Entnahmen aller nachgelagerten Knoten
            downstream_flow = sum(
                node_flows[child]
                for child in children[node]
            )

            node_flows[node] = (
                local_flow + downstream_flow
            )

        # Massenstrom für jedes einzelne Rohr
        pipe_flows = {}

        for node_from in topological_order:

            for node_to in children[node_from]:

                pipe_flows[(node_from, node_to)] = (
                    node_flows[node_to]
                )

        # ==========================================================
        # PIPE PARAMETERS
        # ==========================================================

        pipe_parameters = {}

        for pipe in pipes:

            pipe_id = pipe["pipe_id"]

            L = pipe["length"]
            D = pipe["diameter"]

            # Water mass inside the pipe
            M = rho * (np.pi * D**2 / 4.0) * L

            # Heat loss coefficient
            UA = (
                pipe["kIns"]
                / pipe["dIns"]
                * np.pi
                * D
                * L
            )

            pipe_parameters[pipe_id] = {
                "M": M,
                "UA": UA,
            }


        # ==========================================================
        # SUPPLY NETWORK - DYNAMIC PIPE MODEL
        # ==========================================================

        T_node = {
            source_node: self.T_sup_source
        }

        T_pipe = {}

        for node in topological_order:

            for pipe in outgoing_pipes[node]:

                node_to = pipe["to_node"]
                pipe_id = pipe["pipe_id"]

                m_dot = pipe_flows[(node, node_to)]

                # CasADi state for this pipe
                T_state = self.get(f"T_sup_{pipe_id}")

                M = pipe_parameters[pipe_id]["M"]
                UA = pipe_parameters[pipe_id]["UA"]

                # Dynamic pipe equation
                T_state.ode = ode_pipe(
                    m_dot=m_dot,
                    T_in=T_node[node],
                    T_state=T_state,
                    M=M,
                    UA=UA,
                )

                # Store pipe temperature
                T_pipe[pipe_id] = T_state

                # Temperature at downstream node
                T_node[node_to] = T_state

        # ==========================================================
        # SUBSTATION MODEL
        #
        # Calculating the return temperature and heat extraction for 
        # each substation.
        # ==========================================================

        def setup_substation(
            m_primary,
            m_secondary,
            Q_dem,
            T_primary_supply,
            T_top,
            T_bottom,
        ):
            # ==========================================================
            # STORAGE PARAMETERS
            # ==========================================================

            M_layer = rho* self.V_storage / 2.0

            # ==========================================================
            # BUILDING MASS FLOW
            #
            # For now this remains prescribed from the building demand.
            # The secondary temperature drop across the building is fixed
            # by DeltaT_building.
            # ==========================================================

            m_bldg_min = 1e-6

            m_bldg = (
                m_bldg_min
                + Q_dem/ (cp * self.DeltaT_building)
            )

            # ==========================================================
            # BUILDING
            #
            # Building receives exactly Q_dem.
            #
            # m_bldg is currently prescribed.
            # Later it can be made a control variable.
            # ==========================================================

            Q_building = Q_dem

            deltaT_building = Q_building/ (m_bldg * cp)

            T_building_return = T_top - deltaT_building

            # ==========================================================
            # HEAT EXCHANGER
            #
            # Primary side:
            #   T_primary_supply -> HX -> T_primary_return
            #
            # Storage side:
            #   T_bottom -> HX -> T_secondary_out
            #
            # m_primary and m_secondary are independent.
            # ==========================================================

            deltaT_source_bottom = 0.5 * (
                T_primary_supply - T_bottom + 
                ca.sqrt((T_primary_supply - T_bottom)**2 + 1e-8)
            )

            C_primary = m_primary * cp

            C_secondary = m_secondary * cp

            # Smooth approximation of min(C_primary, C_secondary)
            C_scale = C_primary + C_secondary + 1e-6
            eps_C = 0.01 * C_scale

            C_min = 0.5 * (
                C_primary + C_secondary
                - ca.sqrt((C_primary - C_secondary)**2 + eps_C**2)
            )

            Q_hx = self.epsilon_hx * C_min * deltaT_source_bottom

            # Primary-side temperature drop
            deltaT_primary = Q_hx / (m_primary * cp + 1e-8)

            T_primary_return = T_primary_supply - deltaT_primary

            # Storage-side outlet temperature
            T_secondary_out = (
                T_bottom
                + Q_hx/ (m_secondary * cp + 1e-6)
            )

            # ==========================================================
            # STORAGE INTERNAL FLOW
            #
            # Difference between HX/storage flow and building flow
            # determines the internal transport direction.
            #
            # m_net > 0:
            #     more flow enters from HX than leaves to building
            #     -> transport downward through the storage
            #
            # m_net < 0:
            #     building takes more than HX supplies
            #     -> transport upward through the storage
            # ==========================================================

            m_net = m_secondary - m_bldg

            alpha = 0.01 * m_bldg

            m_down = 0.5 * (
                m_net
                + ca.sqrt(m_net**2 + alpha**2)
            )

            m_up = 0.5 * (
                -m_net
                + ca.sqrt(m_net**2 + alpha**2)
            )

            # ==========================================================
            # STORAGE LOSSES
            # ==========================================================

            Q_loss_top = self.UA_storage * (T_top - self.T_outside)

            Q_loss_bottom = self.UA_storage * (T_bottom - self.T_outside)

            # ==========================================================
            # TOP STORAGE LAYER
            #
            # In normal charging operation:
            #   m_secondary > m_bldg
            #   => m_down > 0
            #
            # The upper layer receives the hot HX outlet flow.
            #
            # The upward flow term is only active during discharge:
            #   m_bldg > m_secondary
            #   => m_up > 0
            #
            # Heat loss and natural mixing are always present.
            # ==========================================================

            E_top = (
                m_secondary * cp * (T_secondary_out - T_top)
                + m_up * cp * (T_bottom - T_top)
                - Q_loss_top
            )

            T_top.ode = E_top/ (M_layer * cp)

            # ==========================================================
            # BOTTOM STORAGE LAYER
            #
            # Building return enters the bottom layer.
            #
            # During charging:
            #   m_down > 0
            #   hot material is transported downward.
            #
            # During discharging:
            #   m_down ~= 0
            #
            # Heat loss and natural mixing are always present.
            # ==========================================================

            E_bottom = ( 
                m_bldg * cp * (T_building_return - T_bottom)
                + m_down * cp * (T_top - T_bottom)
                - Q_loss_bottom
            )

            T_bottom.ode = E_bottom / (M_layer * cp)

            # ==========================================================
            # RETURN
            # ==========================================================

            return T_primary_return

        # ==========================================================
        # SUBSTATIONS
        # ==========================================================

        T_return = {}
        T_supply_station = {}

        for station in substations:

            sid = station["name"]

            connection_node = station["node"]

            T_supply = T_node[connection_node]

            T_supply_station[sid] = T_supply

            T_return[sid] = setup_substation(
                m_primary=m_primary[sid],
                m_secondary=m_secondary[sid],
                Q_dem=Q_dem[sid],
                T_primary_supply=T_supply,
                T_top=T_top[sid],
                T_bottom=T_bottom[sid],
            )

        # ==========================================================
        # CONSTRAINTS
        # ==========================================================

        constraints = []

        for station in substations:

            sid = station["name"]

            # ------------------------------------------------------
            # PRIMARY / SECONDARY MASS FLOWS
            # ------------------------------------------------------

            constraints.extend([
                (0.01, m_primary[sid], 4.0),
                (0.1, m_secondary[sid], 7.0),
            ])

            # ------------------------------------------------------
            # STORAGE TEMPERATURES
            # ------------------------------------------------------

            constraints.extend([
                (
                    312.15,
                    T_top[sid] + slack_T_top[sid],
                    355.15,
                ),

                (
                    290.15,
                    T_bottom[sid],
                    355.15,
                ),
            ])

            # ------------------------------------------------------
            # PRIMARY RETURN TEMPERATURE DROP
            # ------------------------------------------------------

            constraints.append((
                -14.0,
                T_return[sid] - T_supply_station[sid],
                0.0,
            ))

        self.constraints = constraints

        # ==========================================================
        # PRIMARY FLOW COST
        # ==========================================================

        primary_flow_cost = sum(
            (
                m_primary[s["name"]]
                / self.m_primary_ref
            ) ** 2
            for s in substations
        )

        primary_flow_cost_obj = self.create_sub_objective(
            primary_flow_cost,
            weight=0.1,
            name="primary_flow_cost",
        )
        
        # ==========================================================
        # SLACK COST
        # ==========================================================

        slack_T_top_expr = sum(
            slack_T_top[s["name"]] ** 2
            for s in substations
        )

        slack_T_top_obj = self.create_sub_objective(
            slack_T_top_expr,
            weight=1000.0,
            name="T_top_slack_penalty",
        )

        # ==========================================================
        # CHANGE PENALTIES
        # ==========================================================

        change_penalties = []

        for station in substations:

            sid = station["name"]

            change_penalties.append(
                self.create_change_penalty(
                    m_primary[sid],
                    weight=1.0,
                    name=f"d_m_primary_{sid}",
                )
            )

            change_penalties.append(
                self.create_change_penalty(
                    m_secondary[sid],
                    weight=1.0,
                    name=f"d_m_secondary_{sid}",
                )
            )
        
        # ==========================================================
        # OBJECTIVE FUNCTION
        # ==========================================================

        objective = self.create_combined_objective(
            primary_flow_cost_obj,
            slack_T_top_obj,
            *change_penalties,
        )

        return objective


# ==============================================================================
# 2. DUMMY PREDICTOR (loads data from CSV files and provides it to the MPC)
# ==============================================================================
class CSVPredictorConfig(al.BaseModuleConfig):

    outputs: list[al.AgentVariable] = []

    substation_ids: list[str]

    shared_variable_fields: list[str] = ["outputs"]

    heat_csv: str = str(DATA_DIR / "demands-heat.csv")
    dhw_csv: str = str(DATA_DIR / "demands-dhw.csv")
    ground_csv: str = str(DATA_DIR / "ground_temps_hassel.csv")

    ts: int = 900
    n: int = 48

class CSVPredictor(al.BaseModule):
    config: CSVPredictorConfig

    def register_callbacks(self):
        pass

    def process(self):
        logger.info("Predictor loads data in storage...")
        df_demands_15, df_ground_15 = load_scenario_data(
            self.config.heat_csv, self.config.dhw_csv, self.config.ground_csv, resample_interval=self.config.ts / 60
        )

        START_TIME = 360 * 3600
        START_INDEX = int(START_TIME / self.config.ts)

        df_demands_15 = df_demands_15.iloc[START_INDEX:].reset_index(drop=True)
        df_ground_15 = df_ground_15.iloc[START_INDEX:].reset_index(drop=True)

        self.length_15 = len(df_demands_15)
        seconds_index = np.arange(self.length_15) * self.config.ts
        
        self.t_ground_series = pd.Series(index=seconds_index, data=df_ground_15.iloc[:, 4].values)
        
        self.demands_series_dict = {}
        for station in self.config.substation_ids:
            
            col_name = station[0].upper() + station[1:]

            if col_name not in df_demands_15.columns:
                raise ValueError(
                    f"Demand-Spalte {col_name} "
                    f"für Station {station} fehlt."
                )

            self.demands_series_dict[station] = pd.Series(
                index=seconds_index,
                data=df_demands_15[col_name].values,
            )
        
        for var in self.variables:
            logger.info(
                "PREDICTOR CONFIG: %s | shared=%s | source=%s | alias=%s",
                var.name,
                var.shared,
                var.source,
                var.alias,
            )

        while True:
            now = self.env.now if (hasattr(self, "env") and self.env is not None) else 0
            ts = self.config.ts
            n = self.config.n
            
            logger.info(f"Predictor sendet Update für t={now}")
            
            grid = np.arange(now, now + n * ts, ts)
            grid_mapped = (grid) % (self.length_15 * ts)
            
            traj_tg = pd.Series(index=grid, data=self.t_ground_series.loc[grid_mapped].values)
            self.set("T_ground", traj_tg)
            self.set("T_ground_cur", float(traj_tg.iloc[0]))

            for station in self.config.substation_ids:
                
                demand_name = f"Q_dem_{station}"

                traj_q = pd.Series(index=grid, data=self.demands_series_dict[station].loc[grid_mapped].values)

                self.set(demand_name, traj_q)

                self.set(f"{demand_name}_cur", float(traj_q.iloc[0]))

            yield self.env.timeout(self.config.ts)

class SynchronizedMPC(MPC):

    def process(self):

        # Erste Optimierung bei t = 0
        self.do_step()

        while True:

            # Normaler MPC-Zyklus: 900 Sekunden
            yield self.env.timeout(self.config.time_step)

            # Andere Ereignisse bei diesem Zeitpunkt zuerst ausführen
            yield self.env.timeout(0)

            # Erst jetzt aktuelle Messwerte einlesen und optimieren
            self.do_step()

if __name__ == "__main__":

    # ==============================================================
    # SIMULATION / MPC SETTINGS
    # ==============================================================
    n = 48
    ts = 900
    c_order = 5
    USE_RETURN_NETWORK = False

    logger.info(
        "Main: Lade initialen Vorhersagehorizont (t=0)..."
    )

    df_demands, df_ground = load_scenario_data(
        DATA_DIR / "demands-heat.csv",
        DATA_DIR / "demands-dhw.csv",
        DATA_DIR / "ground_temps_hassel.csv",
        resample_interval=ts / 60,
    )

    graph, tp_order = graph_preprocessing(GRAPH_PATH)
    network_data = create_network_data(graph, tp_order)
    model_inputs, model_states, model_parameters = build_model_variables(network_data)

    substation_ids = [s["name"] for s in network_data["substations"]]
    
    predictor_outputs = []

    for output in build_predictor_outputs(network_data):

        if isinstance(output, al.AgentVariable):
            output = output.dict()
        else:
            output = dict(output)

        output["shared"] = True

        predictor_outputs.append(output)
    
    START_TIME = 360 * 3600
    START_INDEX = int(START_TIME / ts)

    df_demands = df_demands.iloc[START_INDEX:].reset_index(drop=True)
    df_ground = df_ground.iloc[START_INDEX:].reset_index(drop=True)
    # ==============================================================
    # INITIAL FORECAST
    # ==============================================================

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

    # ==============================================================
    # AGENT CONFIGURATION
    # ==============================================================

    sim_inputs, sim_outputs = build_simulator_variables(network_data)
    print(sim_inputs)
    mpc_inputs, mpc_controls, mpc_states = build_mpc_variables(network_data, q_init, t_ground_init)

    AGENT_CONFIGS = [

        # ----------------------------------------------------------
        # Predictor
        # ----------------------------------------------------------

        {
            "id": "PredictorAgent",

            "modules": [

                {
                    "module_id": "Com",
                    "type": "local_broadcast",
                },

                {
                    "module_id": "predictor",
                    "type": {
                        "file": __file__,
                        "class_name": "CSVPredictor",
                            },
                    "ts": ts,
                    "n": n,

                    "substation_ids": substation_ids,
                    "outputs": predictor_outputs,
                },
            ],
        },


        # ----------------------------------------------------------
        # Simulator-Agent (We need that in order to get the measurements from the Modelica Model into our MPC)
        # ----------------------------------------------------------

        {
            "id": "SimAgent",
            "modules": [
                {"module_id": "Ag1Com", "type": "local_broadcast"},
                 {
                    "module_id": "network",
                    "type": "simulator",
                    "model": {
                            "type": "fmu",
                             "path": FMU_PATH,
                            },
                    "measurement_uncertainty": 0,

                    "t_sample_communication": 60,
                    "t_sample_simulation": 1,
                    "write_results_delay": 300,
                    "save_results": True,
                    "overwrite_result_file": True,
                    "result_filename": str(RESULTS_DIR / "sim.csv"),
                    "inputs": sim_inputs,
                    "outputs": sim_outputs,
                 },
            ]
        },
        
        # ----------------------------------------------------------
        # MPC
        # ----------------------------------------------------------

        {
            "id": "myMPCAgent",

            "modules": [

                {
                    "module_id": "Ag1Com",
                    "type": "local_broadcast",
                },

                {
                    #"module_id": "myMPC",
                    #"type": "agentlib_mpc.mpc",
                    "module_id": "myMPC",
                    "type": {
                        "file": __file__,
                        "class_name": "SynchronizedMPC",
                    },

                    # ==================================================
                    # OPTIMIZATION BACKEND
                    # ==================================================

                    "optimization_backend": {

                        "type": "casadi",

                        "model": {
                            "type": {
                                "file": __file__,
                                "class_name": "DistrictHeatingModel",
                            },
                            "inputs": [v.dict() for v in model_inputs],
                            "states": [v.dict() for v in model_states],
                            "parameters": [v.dict() for v in model_parameters],
                            "substations": network_data["substations"],
                            "pipes": network_data["pipes"],
                            "topological_order": network_data["topological_order"],
                        },

                        "discretization_options": {
                            "method": "collocation",
                            "collocation_order": c_order,
                        },

                        "solver": {

                            "name": "ipopt",

                            "options": {

                                "ipopt.print_level": 3,

                                "ipopt.acceptable_tol": 1e-4,

                                "ipopt.acceptable_iter": 500,

                                "ipopt.max_iter": 1000,

                                "ipopt.tol": 1e-6,

                                "ipopt.mu_strategy": "adaptive",

                                "ipopt.warm_start_init_point": "yes",

                                "ipopt.nlp_scaling_method":
                                    "gradient-based",
                            },
                        },

                        "results_file": str(RESULTS_DIR / "mpc.csv"),

                        "save_results": True,

                        "overwrite_result_file": True,
                    },

                    # ==================================================
                    # MPC HORIZON
                    # ==================================================

                    "time_step": ts,

                    "prediction_horizon": n,

                    # ==================================================
                    # EXTERNAL INPUTS / DISTURBANCES
                    # ==================================================

                    "inputs": mpc_inputs,

                    # ==================================================
                    # CONTROLS
                    # ==================================================

                    "controls": mpc_controls,

                    # ==================================================
                    # STATE INITIAL VALUES / BOUNDS
                    # ==================================================

                    "states":  mpc_states,
                },
            ],
        },
    ]

    # ==============================================================
    # ENVIRONMENT
    # ==============================================================

    ENV_CONFIG = {
        "rt": False,
        "factor": 0.01,
        "t_sample": 60,
        "offset": 0,
    }

    mas = LocalMASAgency(
        agent_configs=AGENT_CONFIGS,
        env=ENV_CONFIG,
        variable_logging=False,
        use_direct_callback_databroker=True,
    )

    # ==============================================================
    # SIMULATION
    # ==============================================================

    logger.info(
        "Starte Simulation..."
    )
    start = time.perf_counter()
    # Beispiel: 24 h Simulation
    mas.run(
        until=24 * 3600 * 7
    )
    elapsed = time.perf_counter() - start
    print(f"\nGesamte Laufzeit: {elapsed / 60:.2f} Minuten")
    print(
        "Simulation beendet! "
        "Ergebnisse wurden in "
        "'results/mpc.csv' gespeichert."
    )