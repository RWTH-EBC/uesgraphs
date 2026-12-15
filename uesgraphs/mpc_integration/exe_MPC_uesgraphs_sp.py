import logging
import pandas as pd
#from AixLib.AixLib.Resources.Images.Media.Water.Detailed.plotCp import cp
import numpy as np
import casadi as ca

#Changed to var path
from pathlib import Path
import os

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

from uesgraphs.utilities import set_up_file_logger
#Import different config files for different agents
logger = set_up_file_logger("IPOPT_logging", level=logging.INFO)
from tqdm import tqdm


def build_simulator_variables(network_data):
    """
    Builds the lists of inputs and outputs for the simulator module based on the network data.
    
    Parameters
    ----------
    network_data : dict
        Dictionary containing network parameters, including substations.

    Returns
    -------
    sim_inputs : list[al.AgentVariable]
        List of AgentVariable objects representing the inputs for the simulator module.
    sim_outputs : list[al.AgentVariable]
        List of AgentVariable objects representing the outputs for the simulator module.
    """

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
            "value": network_data["supply_params"]["T_sup_source"],
        },
    ])

    return sim_inputs, sim_outputs

def build_mpc_variables(network_data, q_init, t_ground_init):
    """
    Builds the lists of inputs, controls, and states for the MPC module 
    based on the network data and initial conditions.
    
    Parameters
    ----------
    network_data : dict
        Dictionary containing network parameters, including substations.
    q_init : dict
        Dictionary containing initial values for substation demands.
    t_ground_init : float
        Initial value for ground temperature.

    Returns
    -------
    mpc_inputs : list[al.AgentVariable]
        List of AgentVariable objects representing the inputs for the MPC module.
    mpc_controls : list[al.AgentVariable]
        List of AgentVariable objects representing the controls for the MPC module.
    mpc_states : list[al.AgentVariable]
        List of AgentVariable objects representing the states for the MPC module.
    """

    mpc_inputs = [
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
            "value": network_data["supply_params"]["T_sup_source"],
        }
    ]
    mpc_controls = []
    mpc_states = [
        {
            "name": "T_sup_network",
            "value": network_data["supply_params"]["T_sup_network_init"],
            "lb": network_data["supply_params"]["T_sup_network_lb"],
            "ub": network_data["supply_params"]["T_sup_network_ub"],
        }
    ]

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
                "ub": network_data["demand_params"]["m_primary_max"],
            },

            {
                "name": f"m_secondary_{sid}",
                "value": 2.0,
                "lb": 0.1,
                "ub": network_data["demand_params"]["m_secondary_max"],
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

    return mpc_inputs, mpc_controls, mpc_states

def build_predictor_outputs(network_data):
    """
    Builds the list of outputs for the predictor module, which includes ground temperature and substation demands
    
    Parameters
    ----------
    network_data : dict
        Dictionary containing network parameters, including substations.
    
    Returns
    -------
    outputs : list[al.AgentVariable]
        List of AgentVariable objects representing the outputs of the predictor module.
    """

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
    """
    Builds the lists of CasADi inputs, states, and parameters for the district heating model.
    
    Parameters
    ----------
    network_data : dict
        Dictionary containing network parameters.

    Returns
    -------
    tuple
        A tuple containing the lists of CasADi inputs, states, and parameters.
    """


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

    states: list[CasadiState] = [
        CasadiState(
            name="T_sup_network",
            unit="K",
            description="Aggregated supply network temperature",
        ),
    ]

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

        # ----------------------------------------------------------
        # Storage
        # ----------------------------------------------------------

        CasadiParameter(
            name="V_storage",
            value=network_data["demand_params"]["V_storage"],
            unit="m3",
        ),

        CasadiParameter(
            name="UA_storage",
            value=network_data["demand_params"]["UA_storage"],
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
            value=network_data["demand_params"]["DeltaT_building"],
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

    V_pipe_total = 0.0
    A_pipe_total = 0.0
    UA_pipe_total = 0.0

    k_iso = network_data["pipe_params"]["kIns"]
    d_iso = network_data["pipe_params"]["dIns"]

    for pipe in network_data["pipes"]:

        L = pipe["length"]
        D = pipe["diameter"]

        A = np.pi * D * L
        V = np.pi * D**2 / 4.0 * L

        UA = (k_iso / d_iso) * A

        V_pipe_total += V
        A_pipe_total += A
        UA_pipe_total += UA

    parameters.extend([
        CasadiParameter(
            name="V_pipe_total",
            value=float(V_pipe_total),
            unit="m3",
        ),

        CasadiParameter(
            name="A_pipe_total",
            value=float(A_pipe_total),
            unit="m2",
        ),

        CasadiParameter(
            name="UA_pipe_total",
            value=float(UA_pipe_total),
            unit="W/K",
        ),
    ])   

    return inputs, states, parameters

class DistrictHeatingModelConfig(CasadiModelConfig):
    """
    Configuration class for the DistrictHeatingModel.
    
    Attributes
    ----------
    substations : list[dict]
        List of dictionaries containing substation parameters (name, node, etc.)
    pipes : list[dict]
        List of dictionaries containing pipe parameters (length, diameter, etc.)
    topological_order : list[int]
        Order of nodes in the network for topological analysis.
    demand_params : dict
        Dictionary containing demand parameters for the district heating model.
    """
    
    substations: list[dict]
    pipes: list[dict]
    topological_order: list[int]

    demand_params: dict


class DistrictHeatingModel(CasadiModel):
    """
    CasADi model for a district heating network with multiple substations and a supply network.
    
    Attributes
    ----------
    config : DistrictHeatingModelConfig
        Configuration object containing substations, pipes, and parameters for the district heating model.
    """

    config: DistrictHeatingModelConfig

    def setup_system(self):
        """
        Sets up the system of equations for the district heating model.
        This method defines the dynamics of the supply network and each substation, including mass flow rates,
        heat extraction, and temperature evolution.
        
        Returns
        -------
        None
        """

        pipes = self.config.pipes
        substations = self.config.substations
        topological_order = self.config.topological_order
        demand_params = self.config.demand_params
        
        cp = self.cp_water
        rho = self.rho_water
        T_ground = self.T_ground

        # ==========================================================
        # SUBSTATION VARIABLES
        # ==========================================================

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
        # TOTAL PRIMARY MASS FLOW
        # ==========================================================

        m_total = sum(
            m_primary[station["name"]]
            for station in substations
        )

        # ==========================================================
        # AGGREGATED PIPE PROPERTIES
        # ==========================================================

        M_pipe = rho * self.V_pipe_total

        UA_pipe = self.UA_pipe_total

        # ==========================================================
        # AGGREGATED SUPPLY NETWORK - ONE ODE
        # ==========================================================

        self.T_sup_network.ode = (

            m_total * cp
            * (self.T_sup_source - self.T_sup_network)

            - UA_pipe
            * (self.T_sup_network - T_ground)

        ) / (

            M_pipe * cp

        )

        # ==========================================================
        # SUPPLY TEMPERATURE AT NETWORK NODES
        # ==========================================================

        # All substations receive the same aggregated
        # network supply temperature.

        T_node = {
            node: self.T_sup_network
            for node in topological_order
        }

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

            T_supply = self.T_sup_network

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
                (0.01, m_primary[sid], demand_params["m_primary_max"]),
                (0.1, m_secondary[sid], demand_params["m_secondary_max"]),
            ])

            # ------------------------------------------------------
            # STORAGE TEMPERATURES
            # ------------------------------------------------------

            constraints.extend([
                (
                    demand_params["T_top_min"],
                    T_top[sid] + slack_T_top[sid],
                    355.15,
                ),

                (
                    demand_params["T_bottom_min"],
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
        # SLACK COST for T_top constraints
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
    """
    Configuration class for the CSVPredictor module. 
    It defines the necessary parameters and data structures required for the predictor to function correctly.

    Attributes
    ----------
    outputs : list[al.AgentVariable]
        List of output variables that the predictor will provide to other modules.
    substation_ids : list[str]
        List of substation identifiers for which the predictor will provide demand data.
    shared_variable_fields : list[str]
        List of variable fields that are shared with other modules.
    df_demands : pd.DataFrame
        DataFrame containing the demand time series for each substation.
    ds_ground : pd.Series
        Series containing the ground temperature time series.
    ts : int
        Time step for the optimization in seconds.
    n : int
        Number of time steps to predict ahead in the simulation.
    """

    outputs: list[al.AgentVariable] = []

    substation_ids: list[str]

    shared_variable_fields: list[str] = ["outputs"]

    df_demands: pd.DataFrame
    ds_ground: pd.Series

    ts: int 
    n: int 

class CSVPredictor(al.BaseModule):
    """
    A dummy predictor module that loads demand and ground temperature data from CSV files 
    and provides it to the MPC module.
    
    Attributes
    ----------
    config : CSVPredictorConfig
        The configuration object for the predictor.
    """
    config: CSVPredictorConfig

    def register_callbacks(self):
        pass

    def process(self):
        logger.info("Predictor loads data in storage...")

        df_demands = self.config.df_demands
        ds_ground = self.config.ds_ground

        self.length_15 = len(df_demands)

        seconds_index = (
            np.arange(self.length_15, dtype=np.int64) * self.config.ts
        )

        # ==============================================================
        # GROUND TEMPERATURE SERIES
        # ==============================================================

        if len(ds_ground) != self.length_15:
            raise ValueError(
                f"Ground temperature series has {len(ds_ground)} values, "
                f"but demand data has {self.length_15} values."
            )

        self.t_ground_series = pd.Series(
            data=np.asarray(ds_ground, dtype=float),
            index=seconds_index,
            name="T_ground",
        )
        
        self.demands_series_dict = {}
        for station in self.config.substation_ids:
            
            col_name = station[0].upper() + station[1:]

            if col_name not in df_demands.columns:
                raise ValueError(
                    f"Demand-Spalte {col_name} "
                    f"für Station {station} fehlt."
                )

            self.demands_series_dict[station] = pd.Series(
                index=seconds_index,
                data=df_demands[col_name].values,
            )

        while True:
            now = self.env.now if (hasattr(self, "env") and self.env is not None) else 0
            ts = self.config.ts
            n = self.config.n
            
            logger.info(f"Predictor sends Update for t={now}")
            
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
    """
    A subclass of the MPC module that synchronizes its optimization steps with the simulation environment.
    """
    def process(self):
        """
        Overrides the process method to synchronize the optimization steps with the simulation environment.
        """
    
        # First optimization step at the beginning of the simulation
        self.do_step()

        while True:

            # Normal cycle: wait for the configured time step before performing the next optimization step
            yield self.env.timeout(self.config.time_step)

            # Wait for the simulation to complete its current step before reading the latest measurements and optimizing
            yield self.env.timeout(0)

            # Perform the optimization step
            self.do_step()

def MPC_simulation(network_data, 
                   q_init, t_ground_init, df_demands, ds_ground,
                   simulation_params, solver_params, 
                   save_at, FMU_PATH, 
                   logger=None):
    """
    Runs a Model Predictive Control (MPC) simulation for a district heating network.

    Parameters
    ----------
    network_data : dict
        Contains the configuration of the district heating network, including substations, pipes, and parameters
    q_init : pd.DataFrame
        Initial heat demand values for each substation
    t_ground_init : pd.Series
        Initial ground temperature values
    df_demands : pd.DataFrame
        DataFrame containing the heat demand time series for each substation
    ds_ground : pd.Series
        Series containing the ground temperature time series
    simulation_params : dict
        Contains parameters for the simulation, such as timestep and prediction horizon
    solver_params : dict
        Contains parameters for the optimization solver, such as discretization method and IPOPT options
    save_at : str or Path
        Directory path where simulation results and logs will be saved
    FMU_PATH : str or Path
        Path to the Functional Mock-up Unit (FMU) file for the district heating model
    logger : logging.Logger, optional
        Logger instance. If None, creates a new file logger in temp directory
    
    Returns
    -------
        ---


    """
    # set up logger if not provided
    if logger is None:
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)

    logger.info(
        "Main: Lade initialen Vorhersagehorizont (t=0)..."
    )

    save_at = Path(save_at).expanduser().resolve()

    # Create output directory if it does not exist
    save_at.mkdir(parents=True, exist_ok=True)

    # Create Logs directory for IPOPT logs
    logs_dir = save_at / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    ipopt_print_level = int(
        solver_params["ipopt.print_level"]
    )

    ipopt_options_file = save_at / "ipopt.opt"

    ipopt_options_file.write_text(
        "\n".join([
            "print_level 0",
            "sb yes",
            "output_file logs/ipopt.log",
            f"file_print_level {ipopt_print_level}",
            "file_append yes",
            "",
        ]),
        encoding="utf-8",
    )

    # Separate directories for results and generated model files
    RESULTS_DIR = save_at / "results"
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    substation_ids = [s["name"] for s in network_data["substations"]]

    # Build predictor outputs based on the network data
    predictor_outputs = []

    for output in build_predictor_outputs(network_data):

        if isinstance(output, al.AgentVariable):
            output = output.dict()
        else:
            output = dict(output)

        output["shared"] = True

        predictor_outputs.append(output)

    # ==============================================================
    # AGENT CONFIGURATION
    # ==============================================================
    
    model_inputs, model_states, model_parameters = build_model_variables(network_data)
    sim_inputs, sim_outputs = build_simulator_variables(network_data)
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
                    "ts": int(simulation_params["timestep"]),
                    "n": int(simulation_params["prediction_horizon"]),

                    "substation_ids": substation_ids,
                    "outputs": predictor_outputs,

                    "df_demands": df_demands,
                    "ds_ground": ds_ground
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

                    "t_sample_communication": int(simulation_params["communication_step_FMU"]),
                    "t_sample_simulation": int(simulation_params["simulation_step_FMU"]),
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
                            "demand_params": network_data["demand_params"]
                        },

                        "discretization_options": {
                            "method": solver_params["discretization_method"],
                            "collocation_order": int(solver_params["collocation_order"]),
                            "integrator": solver_params["integrator"],
                        },

                        "solver": {

                            "name": "ipopt",

                            "options": {

                                "print_time": False,

                                "ipopt.print_level": 0,
                                "ipopt.sb": "yes",

                                "ipopt.acceptable_tol": 1e-4,

                                "ipopt.acceptable_iter": 500,

                                "ipopt.max_iter": int(solver_params["ipopt.max_iter"]),

                                "ipopt.tol": float(solver_params["ipopt.tol"]),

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

                    "time_step": int(simulation_params["timestep"]),

                    "prediction_horizon": int(simulation_params["prediction_horizon"]),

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

    logger.info("Start Simulation...")

    start = time.perf_counter()

    # Store current working directory
    original_cwd = Path.cwd()
    mas = None

    try:
        # Temporarily change working directory
        os.chdir(save_at)

        # Initialize MAS
        mas = LocalMASAgency(
            agent_configs=AGENT_CONFIGS,
            env=ENV_CONFIG,
            variable_logging=False,
            use_direct_callback_databroker=True,
        )

        # Run simulation
        with tqdm(
            total=simulation_params["duration"]/simulation_params["timestep"],
            desc="MPC Simulation"
        ) as pbar:

            while mas.env.now < simulation_params["duration"]:

                current_time = float(mas.env.now)

                next_time = min(
                    current_time + simulation_params["timestep"],
                    simulation_params["duration"],
                )

                mas.env.run(until=next_time)

                pbar.update(1)

    finally:
        # Always restore original working directory
        os.chdir(original_cwd)

    elapsed = time.perf_counter() - start

    logger.info(
        f"Simulation completed in {elapsed / 60:.2f} minutes"
    )

    logger.info(f"Results saved in: {save_at}")
