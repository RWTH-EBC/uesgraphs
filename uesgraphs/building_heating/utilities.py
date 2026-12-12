"This module collects the functions for calculating the heat demand of the apartments in the building."

from uesgraphs.uesgraph import UESGraph
from uesgraphs.utilities import set_up_file_logger, set_up_terminal_logger 
import pandas as pd

import logging
import tempfile
import pickle
import os
from datetime import datetime
import warnings
from pathlib import Path
import copy
import numpy as np
import math

from typing import Optional



def set_up_file_logger(name: str, log_dir: Optional[str] = None, level: int = logging.ERROR) -> logging.Logger:
    """
    Set up a full file+console logger for major functions.

    Args:
        name: Logger name
        log_dir: Directory for log files (default: temp directory)
        level: Logging level (default: ERROR)

    Returns:
        Configured file+console logger
    """
    logger = logging.getLogger(name)

   # if logger.handlers:
    #    return logger

    logger.setLevel(level)
    if log_dir is None:
        log_dir = tempfile.gettempdir()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(log_dir, f"{name}{timestamp}.log")
    print(f"Logfile findable here: {log_file}")

    # File handler
    file_handler = logging.FileHandler(log_file)
    file_formatter = logging.Formatter('%(asctime)s - %(name)s - [%(filename)s:%(lineno)d] - %(levelname)s - %(message)s')
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    logger.propagate = False

    return logger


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


class BuildingHeatingCalculator:

    def __init__(self, graph, parameters=None):
        self.graph = graph
        self.parameters = parameters

        # Heat load parameters
        self.u_value_outer_wall = 0.21
        self.u_value_window = 1.3
        self.u_value_roof = 0.15
        self.u_value_basement = 0.26
        self.air_exchange_rate = 1
        self.room_height = 2.5
        self.indoor_temp = 20
        self.norm_outdoor_temp = -8.1
        self.f_roof = 1.0
        self.cp_air = 0.34
        self.basement_temp = 15
        self.heat_demand_bldg = 0

        # Radiator parameters
        self.supply_temp_HUES = 73
        self.return_temp_HUES = 54.5
        self.cp_water = 4183
        self.rho_water = 981.3

        # Pipe parameters
        self.u_max = 0.5
        self.R_max = 150
        self.Re_critical = 2300
        self.dyn_viscosity_water = 0.000443
        self.k_roughness = 0.00015

        # Katalog parameters
        self.KATALOG_WL21 = {
            300: {
                400: 251, 500: 314, 600: 377, 700: 439, 800: 502,
                900: 565, 1000: 628, 1100: 690, 1200: 753, 1400: 879,
                1600: 1004, 1800: 1130, 2000: 1255, 2200: 1381
            },
            400: {
                400: 318, 500: 398, 600: 477, 700: 557, 800: 636,
                900: 716, 1000: 795, 1100: 875, 1200: 954, 1400: 1113,
                1600: 1273, 1800: 1432, 2000: 1591, 2200: 1750
            },
            500: {
                400: 380, 500: 474, 600: 569, 700: 664, 800: 759,
                900: 854, 1000: 949, 1100: 1044, 1200: 1139, 1400: 1328,
                1600: 1518, 1800: 1708, 2000: 1898, 2200: 2087
            },
            600: {
                400: 435, 500: 544, 600: 653, 700: 762, 800: 870,
                900: 979, 1000: 1088, 1100: 1197, 1200: 1306, 1400: 1523,
                1600: 1741, 1800: 1959, 2000: 2176, 2200: 2394
            },
            900: {
                400: 578, 500: 722, 600: 867, 700: 1011, 800: 1155,
                900: 1300, 1000: 1444, 1100: 1589, 1200: 1733, 1400: 2022,
                1600: 2311, 1800: 2600, 2000: 2888, 2200: 3177
            }
        }

        self.EXPONENT_WL21 = {
            300: 1.3132,
            400: 1.3223,
            500: 1.3315,
            600: 1.3406,
            900: 1.3516
        }

        self.DIN_EN_10255_ROHRKATALOG = [
            {"dn": 8,  "da_mm": 13.5, "wand_mm": 2.35, "di_mm": 8.8},
            {"dn": 10, "da_mm": 17.2, "wand_mm": 2.35, "di_mm": 12.5},
            {"dn": 15, "da_mm": 21.3, "wand_mm": 2.65, "di_mm": 16.0},
            {"dn": 20, "da_mm": 26.9, "wand_mm": 2.65, "di_mm": 21.6},
            {"dn": 25, "da_mm": 33.7, "wand_mm": 3.25, "di_mm": 27.2},
            {"dn": 32, "da_mm": 42.4, "wand_mm": 3.25, "di_mm": 35.9},
            {"dn": 40, "da_mm": 48.3, "wand_mm": 3.25, "di_mm": 41.8},
            {"dn": 50, "da_mm": 60.3, "wand_mm": 3.65, "di_mm": 53.0},
            {"dn": 65, "da_mm": 76.1, "wand_mm": 3.65, "di_mm": 68.8}
        ]

    def calculate_apartment_heat_loads(self):
        """Aggregate room heating loads per apartment."""

        delta_T = self.indoor_temp - self.norm_outdoor_temp
        area_building = 0
        sum_outer_wall = 0
        sum_outer_windows = 0
        area_first_floor = 0
        area_last_floor = 0
        number_floors = 4

        for node in self.graph.nodes:
            node_data = self.graph.nodes[node]
            if node_data["node_type"] == "apartment":
                room_data = node_data["apartment_data"]["raeume"]
                area_rooms = 0
                area_windows = 0
                area_outerwall = 0
                for room in room_data:
                    area_rooms += room["raum_flaeche_m2"]
                    for window in room.get("fenster", []):
                        area_windows += window.get("fenster_flaeche_m2") or 0
                    for wall in room.get("aussenwaende", []):
                        area_outerwall += wall.get("wand_flaeche_m2") or 0
                if node_data["floor"] == 1:
                    area_first_floor += area_rooms
                if node_data["floor"] == number_floors:
                    area_last_floor += area_rooms

                sum_outer_wall += area_outerwall
                sum_outer_windows += area_windows
                area_building += area_rooms

        transmission_outerwall = sum_outer_wall * delta_T * self.u_value_outer_wall
        transmission_windows = sum_outer_windows * delta_T * self.u_value_window
        transmission_basement = area_first_floor * (self.indoor_temp - self.basement_temp) * self.u_value_basement
        transmission_roof = area_last_floor * delta_T * self.u_value_roof * self.f_roof

        Q_transmission = transmission_basement + transmission_windows + transmission_outerwall + transmission_roof
        Q_air = self.cp_air * delta_T * area_building * self.room_height * self.air_exchange_rate

        self.heat_demand_bldg = Q_transmission + Q_air

        for node in self.graph.nodes:
            node_data = self.graph.nodes[node]
            if node_data["node_type"] == "apartment":
                room_data = node_data["apartment_data"]["raeume"]
                for room in room_data:
                    heat_demand_room = self.heat_demand_bldg*room["raum_flaeche_m2"]/area_building
                    room["heizlast_W"] = heat_demand_room

    def berechne_log_uebertemperatur(self, t_vorlauf, t_ruecklauf, t_raum):
        delta_v = t_vorlauf - t_raum
        delta_r = t_ruecklauf - t_raum

        if delta_v <= 0 or delta_r <= 0:
            raise ValueError("Heizmitteltemperaturen müssen über der Raumtemperatur liegen.")

        if math.isclose(delta_v, delta_r):
            return delta_v

        return (delta_v - delta_r) / math.log(delta_v / delta_r)

    def katalog_w21(self, height, heat_load):
        if heat_load <= 0:
            raise ValueError("Die Heizlast muss größer als 0 sein.")

        if height not in self.KATALOG_WL21:
            raise ValueError(f"Die Bauhöhe {height} mm ist nicht im Katalog vorhanden.")

        katalog = self.KATALOG_WL21[height]

        # Alle Heizkörper herausfiltern, deren Leistung die Heizlast erreicht
        passende_heizkoerper = [
            (breite, q_katalog)
            for breite, q_katalog in katalog.items()
            if q_katalog >= heat_load
        ]

        if not passende_heizkoerper:
            raise ValueError("Die Heizlast überschreitet die maximale Katalogleistung.")

        # Kleinsten passenden Katalogwert auswählen
        breite, q_katalog = min(passende_heizkoerper, key=lambda x: x[1])

        return breite, q_katalog 

    def calculate_radiator_operation_load(self):
        """Calculate radiators operation loads."""

        delta_katalog = self.berechne_log_uebertemperatur(70.0, 55.0, 20.0)

        delta_aktuell = self.berechne_log_uebertemperatur(self.supply_temp_HUES, self.return_temp_HUES, self.indoor_temp)

        calc_factor = 3600*10**3/(self.cp_water*(self.supply_temp_HUES - self.return_temp_HUES)*self.rho_water)

        for node in self.graph.nodes:
            node_data = self.graph.nodes[node]
            if node_data["node_type"] == "apartment":
                room_data = node_data["apartment_data"]["raeume"]
                vsoll_lh_apartment = 0
                for room in room_data:
                    if room["raumbezeichnung"] in ("Wohnraum", "Essen", "Kinder", "Eltern"):
                        bauhoehe = 600
                    elif room["raumbezeichnung"] in ("WC; Bad", "Kueche"):
                        bauhoehe = 400
                    else:
                        continue
                    n = self.EXPONENT_WL21[bauhoehe]
                    q_needed = room["heizlast_W"] / (delta_aktuell / delta_katalog) ** n
                    breite, q_katalog = self.katalog_w21(bauhoehe, q_needed)
                    q_operation = q_katalog * (delta_aktuell / delta_katalog) ** n
                    vsoll_lh_apartment += q_operation*calc_factor
                    room["heizung"] = {
                        "typ": "WL21",
                        "bauhoehe": bauhoehe,
                        "breite": breite,
                        "katalogleistung_w": q_katalog,
                        "leistung_w": q_operation,
                        "v_soll_lh": q_operation*calc_factor
                    }
                node_data["v_soll_lh_ges"] = vsoll_lh_apartment

    def Rohrkatalog(self, v_soll_lh):

        for rohr in self.DIN_EN_10255_ROHRKATALOG:

            di_m = rohr["di_mm"] / 1000
            querschnitt = math.pi * di_m**2 / 4
            u_ms = v_soll_lh / (querschnitt * 1000 * 3600)
            Re = self.rho_water*u_ms*di_m/self.dyn_viscosity_water

            if Re < self.Re_critical:
                lambda_number = 64/Re
            else:
                lambda_number = 0.25/(math.log10((self.k_roughness/(3.7*di_m)+5.74/(Re**0.9)))**2)

            R = lambda_number*self.rho_water*u_ms**2/(2*di_m)

            if u_ms <= self.u_max and R <= self.R_max:
                return rohr

    def calculate_pipe_volume_flows(self):
        supply = next(
            node for node, data in self.graph.nodes(data=True)
            if data.get("node_type") == "supply"
        )

        parent = {supply: None}
        order = [supply]

        for node in order:
            for neighbor in self.graph.neighbors(node):
                if neighbor not in parent:
                    parent[neighbor] = node
                    order.append(neighbor)

        subtree_flows = {}

        for node in reversed(order):
            node_data = self.graph.nodes[node]

            total_flow = (
                node_data["v_soll_lh_ges"]
                if node_data.get("node_type") == "apartment"
                else 0.0
            )

            total_flow += sum(
                subtree_flows[child]
                for child in self.graph.neighbors(node)
                if parent.get(child) == node
            )

            subtree_flows[node] = total_flow

            if node != supply:
                self.graph.edges[parent[node], node]["v_soll_lh"] = total_flow

        self.graph.nodes[supply]["v_soll_lh_ges"] = subtree_flows[supply]

        return subtree_flows[supply]
                
    def calculate_diameters_pipes(self):
        """Calculate diameters of pipes to building."""

        self.calculate_pipe_volume_flows()

        for edge in self.graph.edges:
            edge_data = self.graph.edges[edge]
            rohr = self.Rohrkatalog(edge_data["v_soll_lh"])
            edge_data["diameter_m"] = rohr["di_mm"]/1000
            edge_data["DN"] = rohr["dn"]
            
        

