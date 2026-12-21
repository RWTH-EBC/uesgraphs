within ;
model Wohneinheit "Eine Wohneinheit (links): 9 Raeume, 6 Heizkoerper, Rohrnetz in der Wohnung"
  replaceable package Medium = AixLib.Media.Water
    constrainedby Modelica.Media.Interfaces.PartialMedium "Medium im Heizkreis";
  replaceable package MediumAir = AixLib.Media.Air
    constrainedby Modelica.Media.Interfaces.PartialMedium "Raumluft";

  // ---------------- Parameter ----------------
  // ---- Rohrnetz (Excel: Rohr_1 ... Rohr_11), gilt fuer Vor- und Ruecklauf ----
  parameter Modelica.Units.SI.Length L_Rohr_1 = 1.5 "Laenge Steigleitung_KnotenA";
  parameter Modelica.Units.SI.Length dh_Rohr_1 = 0.016 "Innendurchmesser Steigleitung_KnotenA";
  parameter Real V_Rohr_1(unit="l/h") = 137.7109 "Sollvolumenstrom Steigleitung_KnotenA";
  parameter Modelica.Units.SI.Length L_Rohr_2 = 0.8 "Laenge Steigleitung_8";
  parameter Modelica.Units.SI.Length dh_Rohr_2 = 0.0088 "Innendurchmesser Steigleitung_8";
  parameter Real V_Rohr_2(unit="l/h") = 37.3209 "Sollvolumenstrom Steigleitung_8";
  parameter Modelica.Units.SI.Length L_Rohr_3 = 4.93 "Laenge KnotenA_Kinder";
  parameter Modelica.Units.SI.Length dh_Rohr_3 = 0.0088 "Innendurchmesser KnotenA_Kinder";
  parameter Real V_Rohr_3(unit="l/h") = 21.3052 "Sollvolumenstrom KnotenA_Kinder";
  parameter Modelica.Units.SI.Length L_Rohr_4 = 4.0 "Laenge KnotenA_KnotenB";
  parameter Modelica.Units.SI.Length dh_Rohr_4 = 0.0125 "Innendurchmesser KnotenA_KnotenB";
  parameter Real V_Rohr_4(unit="l/h") = 79.0848 "Sollvolumenstrom KnotenA_KnotenB";
  parameter Modelica.Units.SI.Length L_Rohr_5 = 4.93 "Laenge KnotenB_Eltern";
  parameter Modelica.Units.SI.Length dh_Rohr_5 = 0.0088 "Innendurchmesser KnotenB_Eltern";
  parameter Real V_Rohr_5(unit="l/h") = 26.6438 "Sollvolumenstrom KnotenB_Eltern";
  parameter Modelica.Units.SI.Length L_Rohr_6 = 1.0 "Laenge KnotenB_AbzweigBad";
  parameter Modelica.Units.SI.Length dh_Rohr_6 = 0.0125 "Innendurchmesser KnotenB_AbzweigBad";
  parameter Real V_Rohr_6(unit="l/h") = 52.4411 "Sollvolumenstrom KnotenB_AbzweigBad";
  parameter Modelica.Units.SI.Length L_Rohr_7 = 0.3 "Laenge AbzweigBad_AbzweigEssen";
  parameter Modelica.Units.SI.Length dh_Rohr_7 = 0.0088 "Innendurchmesser AbzweigBad_AbzweigEssen";
  parameter Real V_Rohr_7(unit="l/h") = 36.8731 "Sollvolumenstrom AbzweigBad_AbzweigEssen";
  parameter Modelica.Units.SI.Length L_Rohr_8 = 2.2 "Laenge AbzweigEssen_AbzweigKueche";
  parameter Modelica.Units.SI.Length dh_Rohr_8 = 0.0088 "Innendurchmesser AbzweigEssen_AbzweigKueche";
  parameter Real V_Rohr_8(unit="l/h") = 15.5679 "Sollvolumenstrom AbzweigEssen_AbzweigKueche";
  parameter Modelica.Units.SI.Length L_Rohr_9 = 0.8 "Laenge AbzweigBad_Bad";
  parameter Modelica.Units.SI.Length dh_Rohr_9 = 0.0088 "Innendurchmesser AbzweigBad_Bad";
  parameter Real V_Rohr_9(unit="l/h") = 15.5679 "Sollvolumenstrom AbzweigBad_Bad";
  parameter Modelica.Units.SI.Length L_Rohr_10 = 0.9 "Laenge AbzweigEssen_Essen";
  parameter Modelica.Units.SI.Length dh_Rohr_10 = 0.0088 "Innendurchmesser AbzweigEssen_Essen";
  parameter Real V_Rohr_10(unit="l/h") = 21.3052 "Sollvolumenstrom AbzweigEssen_Essen";
  parameter Modelica.Units.SI.Length L_Rohr_11 = 0.8 "Laenge AbzweigKueche_Kueche";
  parameter Modelica.Units.SI.Length dh_Rohr_11 = 0.0088 "Innendurchmesser AbzweigKueche_Kueche";
  parameter Real V_Rohr_11(unit="l/h") = 15.5679 "Sollvolumenstrom AbzweigKueche_Kueche";
  parameter Modelica.Units.SI.Temperature T_start_Wasser = 323.15 "Starttemperatur Heizwasser";

  // ---- Raeume ----
  parameter Modelica.Units.SI.Length L_Raum_WC_Bad = 2.01 "Raumlaenge WC_Bad";
  parameter Modelica.Units.SI.Length B_Raum_WC_Bad = 1.83 "Raumbreite WC_Bad";
  parameter Modelica.Units.SI.Length H_Raum_WC_Bad = 2.5 "Raumhoehe WC_Bad";
  parameter Modelica.Units.SI.Area A_Fenster_WC_Bad = 0 "Fensterflaeche Aussenwand 1 WC_Bad (nur wirksam wenn Fenster vorhanden)";
  parameter Modelica.Units.SI.Temperature T0_Raum_WC_Bad = 293.15 "Anfangstemperatur Raumluft WC_Bad";
  parameter Modelica.Units.SI.Length L_Raum_Essen = 5.12 "Raumlaenge Essen";
  parameter Modelica.Units.SI.Length B_Raum_Essen = 1.97 "Raumbreite Essen";
  parameter Modelica.Units.SI.Length H_Raum_Essen = 2.5 "Raumhoehe Essen";
  parameter Modelica.Units.SI.Area A_Fenster_Essen = 5.1456 "Fensterflaeche Aussenwand 1 Essen (nur wirksam wenn Fenster vorhanden)";
  parameter Modelica.Units.SI.Temperature T0_Raum_Essen = 293.15 "Anfangstemperatur Raumluft Essen";
  parameter Modelica.Units.SI.Length L_Raum_Wohn = 5.12 "Raumlaenge Wohn";
  parameter Modelica.Units.SI.Length B_Raum_Wohn = 3.52 "Raumbreite Wohn";
  parameter Modelica.Units.SI.Length H_Raum_Wohn = 2.5 "Raumhoehe Wohn";
  parameter Modelica.Units.SI.Area A_Fenster_Wohn = 4.1976 "Fensterflaeche Aussenwand 1 Wohn (nur wirksam wenn Fenster vorhanden)";
  parameter Modelica.Units.SI.Temperature T0_Raum_Wohn = 293.15 "Anfangstemperatur Raumluft Wohn";
  parameter Modelica.Units.SI.Length L_Raum_Abst = 1.6 "Raumlaenge Abst";
  parameter Modelica.Units.SI.Length B_Raum_Abst = 0.63 "Raumbreite Abst";
  parameter Modelica.Units.SI.Length H_Raum_Abst = 2.5 "Raumhoehe Abst";
  parameter Modelica.Units.SI.Area A_Fenster_Abst = 0 "Fensterflaeche Aussenwand 1 Abst (nur wirksam wenn Fenster vorhanden)";
  parameter Modelica.Units.SI.Temperature T0_Raum_Abst = 293.15 "Anfangstemperatur Raumluft Abst";
  parameter Modelica.Units.SI.Length L_Raum_Flur2 = 1.6 "Raumlaenge Flur2";
  parameter Modelica.Units.SI.Length B_Raum_Flur2 = 1.05 "Raumbreite Flur2";
  parameter Modelica.Units.SI.Length H_Raum_Flur2 = 2.5 "Raumhoehe Flur2";
  parameter Modelica.Units.SI.Area A_Fenster_Flur2 = 0 "Fensterflaeche Aussenwand 1 Flur2 (nur wirksam wenn Fenster vorhanden)";
  parameter Modelica.Units.SI.Temperature T0_Raum_Flur2 = 293.15 "Anfangstemperatur Raumluft Flur2";
  parameter Modelica.Units.SI.Length L_Raum_Flur1 = 1.45 "Raumlaenge Flur1";
  parameter Modelica.Units.SI.Length B_Raum_Flur1 = 2.37 "Raumbreite Flur1";
  parameter Modelica.Units.SI.Length H_Raum_Flur1 = 2.5 "Raumhoehe Flur1";
  parameter Modelica.Units.SI.Area A_Fenster_Flur1 = 0 "Fensterflaeche Aussenwand 1 Flur1 (nur wirksam wenn Fenster vorhanden)";
  parameter Modelica.Units.SI.Temperature T0_Raum_Flur1 = 293.15 "Anfangstemperatur Raumluft Flur1";
  parameter Modelica.Units.SI.Length L_Raum_Eltern = 3.64 "Raumlaenge Eltern";
  parameter Modelica.Units.SI.Length B_Raum_Eltern = 3.67 "Raumbreite Eltern";
  parameter Modelica.Units.SI.Length H_Raum_Eltern = 2.5 "Raumhoehe Eltern";
  parameter Modelica.Units.SI.Area A_Fenster_Eltern = 2.2176 "Fensterflaeche Aussenwand 1 Eltern (nur wirksam wenn Fenster vorhanden)";
  parameter Modelica.Units.SI.Temperature T0_Raum_Eltern = 293.15 "Anfangstemperatur Raumluft Eltern";
  parameter Modelica.Units.SI.Length L_Raum_Kinder = 4.115 "Raumlaenge Kinder";
  parameter Modelica.Units.SI.Length B_Raum_Kinder = 2.69 "Raumbreite Kinder";
  parameter Modelica.Units.SI.Length H_Raum_Kinder = 2.5 "Raumhoehe Kinder";
  parameter Modelica.Units.SI.Area A_Fenster_Kinder = 2.2176 "Fensterflaeche Aussenwand 1 Kinder (nur wirksam wenn Fenster vorhanden)";
  parameter Modelica.Units.SI.Temperature T0_Raum_Kinder = 293.15 "Anfangstemperatur Raumluft Kinder";
  parameter Modelica.Units.SI.Length L_Raum_Kueche = 3.385 "Raumlaenge Kueche";
  parameter Modelica.Units.SI.Length B_Raum_Kueche = 1.83 "Raumbreite Kueche";
  parameter Modelica.Units.SI.Length H_Raum_Kueche = 2.5 "Raumhoehe Kueche";
  parameter Modelica.Units.SI.Area A_Fenster_Kueche = 1.4301 "Fensterflaeche Aussenwand 1 Kueche (nur wirksam wenn Fenster vorhanden)";
  parameter Modelica.Units.SI.Temperature T0_Raum_Kueche = 293.15 "Anfangstemperatur Raumluft Kueche";
  parameter Boolean use_Infiltration = false "Infiltration nach EN 12831 zusaetzlich zum Luftwechsel";

  // ---- Auslegung aus Excel v12 (Etage 1 links) ----
  parameter Modelica.Units.SI.Density rho_Auslegung = 981.3 "Dichte Heizwasser bei 63,75 degC (Excel)";
  parameter Real V_Soll_Wohn(unit="l/h") = 37.3209 "Sollvolumenstrom Wohn (Excel)";
  parameter Modelica.Units.SI.MassFlowRate m_flow_Soll_Wohn = V_Soll_Wohn*rho_Auslegung/3.6e6;
  parameter Modelica.Units.SI.Length B_HK_Wohn = 0.7 "Heizkoerperbreite Wohn (Excel)";
  parameter Modelica.Units.SI.Length H_HK_Wohn = 0.6 "Heizkoerperbauhoehe Wohn (Excel)";
  parameter Modelica.Units.SI.Power Q_Kat_Wohn = 762 "Normleistung 70/55/20 degC Wohn (Excel, Katalog wl21)";
  parameter Real n_HK_Wohn = 1.3406 "Heizkoerperexponent Wohn (Excel)";
  parameter Real V_Soll_Essen(unit="l/h") = 21.3052 "Sollvolumenstrom Essen (Excel)";
  parameter Modelica.Units.SI.MassFlowRate m_flow_Soll_Essen = V_Soll_Essen*rho_Auslegung/3.6e6;
  parameter Modelica.Units.SI.Length B_HK_Essen = 0.4 "Heizkoerperbreite Essen (Excel)";
  parameter Modelica.Units.SI.Length H_HK_Essen = 0.6 "Heizkoerperbauhoehe Essen (Excel)";
  parameter Modelica.Units.SI.Power Q_Kat_Essen = 435 "Normleistung 70/55/20 degC Essen (Excel, Katalog wl21)";
  parameter Real n_HK_Essen = 1.3406 "Heizkoerperexponent Essen (Excel)";
  parameter Real V_Soll_Kinder(unit="l/h") = 21.3052 "Sollvolumenstrom Kinder (Excel)";
  parameter Modelica.Units.SI.MassFlowRate m_flow_Soll_Kinder = V_Soll_Kinder*rho_Auslegung/3.6e6;
  parameter Modelica.Units.SI.Length B_HK_Kinder = 0.4 "Heizkoerperbreite Kinder (Excel)";
  parameter Modelica.Units.SI.Length H_HK_Kinder = 0.6 "Heizkoerperbauhoehe Kinder (Excel)";
  parameter Modelica.Units.SI.Power Q_Kat_Kinder = 435 "Normleistung 70/55/20 degC Kinder (Excel, Katalog wl21)";
  parameter Real n_HK_Kinder = 1.3406 "Heizkoerperexponent Kinder (Excel)";
  parameter Real V_Soll_Eltern(unit="l/h") = 26.6438 "Sollvolumenstrom Eltern (Excel)";
  parameter Modelica.Units.SI.MassFlowRate m_flow_Soll_Eltern = V_Soll_Eltern*rho_Auslegung/3.6e6;
  parameter Modelica.Units.SI.Length B_HK_Eltern = 0.5 "Heizkoerperbreite Eltern (Excel)";
  parameter Modelica.Units.SI.Length H_HK_Eltern = 0.6 "Heizkoerperbauhoehe Eltern (Excel)";
  parameter Modelica.Units.SI.Power Q_Kat_Eltern = 544 "Normleistung 70/55/20 degC Eltern (Excel, Katalog wl21)";
  parameter Real n_HK_Eltern = 1.3406 "Heizkoerperexponent Eltern (Excel)";
  parameter Real V_Soll_WC_Bad(unit="l/h") = 15.5679 "Sollvolumenstrom WC_Bad (Excel)";
  parameter Modelica.Units.SI.MassFlowRate m_flow_Soll_WC_Bad = V_Soll_WC_Bad*rho_Auslegung/3.6e6;
  parameter Modelica.Units.SI.Length B_HK_WC_Bad = 0.4 "Heizkoerperbreite WC_Bad (Excel)";
  parameter Modelica.Units.SI.Length H_HK_WC_Bad = 0.4 "Heizkoerperbauhoehe WC_Bad (Excel)";
  parameter Modelica.Units.SI.Power Q_Kat_WC_Bad = 318 "Normleistung 70/55/20 degC WC_Bad (Excel, Katalog wl21)";
  parameter Real n_HK_WC_Bad = 1.3223 "Heizkoerperexponent WC_Bad (Excel)";
  parameter Real V_Soll_Kueche(unit="l/h") = 15.5679 "Sollvolumenstrom Kueche (Excel)";
  parameter Modelica.Units.SI.MassFlowRate m_flow_Soll_Kueche = V_Soll_Kueche*rho_Auslegung/3.6e6;
  parameter Modelica.Units.SI.Length B_HK_Kueche = 0.4 "Heizkoerperbreite Kueche (Excel)";
  parameter Modelica.Units.SI.Length H_HK_Kueche = 0.4 "Heizkoerperbauhoehe Kueche (Excel)";
  parameter Modelica.Units.SI.Power Q_Kat_Kueche = 318 "Normleistung 70/55/20 degC Kueche (Excel, Katalog wl21)";
  parameter Real n_HK_Kueche = 1.3223 "Heizkoerperexponent Kueche (Excel)";
  parameter Real VolumeWater_je_mHoehe = 6.7 "Wasserinhalt je m Breite und m Bauhoehe [l/m/m] (Platzhalter Typ 21)";
  parameter Real MassSteel_je_mHoehe = 27 "Stahlmasse je m Breite und m Bauhoehe [kg/m/m] (Platzhalter Typ 21)";
  parameter Modelica.Units.SI.Area A_Tuer = 2 "Wohnungstuer zum Treppenhaus (Excel)";
  parameter Real U_Tuer(unit="W/(m2.K)") = 1.3 "U-Wert Wohnungstuer (Excel)";
  parameter Real Kv_Wohnraum  = 0.1078 "Kv Wohnzimmer [m3/h/bar^0.5]";
  parameter Real Kv_Essen = 0.0629 "Kv Essen [m3/h/bar^0.5]";
  parameter Real Kv_Kinder = 0.0616 "Kv Kinderzimmer [m3/h/bar^0.5]";
  parameter Real Kv_Eltern = 0.0799 "Kv Elternzimmer [m3/h/bar^0.5]";
  parameter Real Kv_WC_Bad = 0.0458 "Kv WC/Bad [m3/h/bar^0.5]";
  parameter Real Kv_Kueche = 0.0461 "Kv Kueche [m3/h/bar^0.5]";
  parameter Real y_Ventil(min=0, max=1) = 1 "Ventilstellung aller Heizkoerperventile (konstant, Regelung folgt spaeter)";
  parameter Real n_Luftwechsel(unit="1/h") = 1 "Zusaetzlicher Luftwechsel in allen Raeumen";
  parameter Modelica.Units.SI.Temperature T_Treppenhaus = 288.15 "Temperatur Treppenhaus (15 degC)";
  parameter Real U_Innenwand(unit="W/(m2.K)") = 0.21 "U-Wert der Innenwaende";
  parameter Modelica.Units.SI.Length h_Wand = 2.5 "Wandhoehe";
  parameter Modelica.Units.SI.Length h_Oeffnung = 2.1 "Hoehe der offenen Durchgaenge";
  parameter Real G_offen_je_m2(unit="W/(m2.K)") = 30
    "Waermeaustausch ueber offene Durchgaenge je m2 Oeffnung (grobe Schaetzung, Platzhalter)";
  parameter Modelica.Units.SI.Length L_Kueche_WC_Bad = 2.1 "gemeinsame Wand Kueche/WC_Bad (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length L_Kueche_Essen = 2.1 "gemeinsame Wand Kueche/Essen (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length L_WC_Bad_Essen = 2.39 "gemeinsame Wand WC_Bad/Essen (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length L_WC_Bad_Flur1 = 1.38 "gemeinsame Wand WC_Bad/Flur1 (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length L_WC_Bad_Abst = 1.17 "gemeinsame Wand WC_Bad/Abst (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length L_Essen_Flur1 = 2.91 "gemeinsame Wand Essen/Flur1 (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length L_Essen_Wohn = 1.05 "gemeinsame Wand Essen/Wohn (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length L_Wohn_Flur2 = 2.48 "gemeinsame Wand Wohn/Flur2 (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length L_Flur1_Abst = 1.43 "gemeinsame Wand Flur1/Abst (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length L_Flur1_Eltern = 3.25 "gemeinsame Wand Flur1/Eltern (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length L_Flur1_Kinder = 0.7 "gemeinsame Wand Flur1/Kinder (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length L_Flur2_Kinder = 2.48 "gemeinsame Wand Flur2/Kinder (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length L_Abst_Eltern = 1.63 "gemeinsame Wand Abst/Eltern (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length L_Eltern_Kinder = 4.33 "gemeinsame Wand Eltern/Kinder (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length B_offen_Essen_Wohn = 1.94 "Breite der Oeffnung: Durchgang Essen/Wohnzimmer (Platzhalter)";
  parameter Modelica.Units.SI.Length B_offen_Flur1_Flur2 = 1.43 "Breite der Oeffnung: Flur1/Flur2 (offen) (Platzhalter)";
  parameter Modelica.Units.SI.Length L_Kinder_Treppenhaus = 4.13 "gemeinsame Wand Kinder/Treppenhaus (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length L_Flur2_Treppenhaus = 0.65 "gemeinsame Wand Flur2/Treppenhaus (Platzhalter aus Grundriss)";
  parameter Modelica.Units.SI.Length L_Wohn_Treppenhaus = 1.13 "gemeinsame Wand Wohn/Treppenhaus (Platzhalter aus Grundriss)";

  // ---------------- Schnittstellen ----------------
  Modelica.Fluid.Interfaces.FluidPort_a port_a(redeclare package Medium = Medium)
    "Vorlauf (Anschluss Steigleitung)"
    annotation (Placement(transformation(extent={{480,-130},{500,-110}}),
        iconTransformation(extent={{-110,-10},{-90,10}})));
  Modelica.Fluid.Interfaces.FluidPort_b port_b(redeclare package Medium = Medium)
    "Ruecklauf (alle 6 Heizkoerperzweige parallel zusammengefuehrt)"
    annotation (Placement(transformation(extent={{478,-172},{498,-152}}),
        iconTransformation(extent={{90,-10},{110,10}})));
  Modelica.Thermal.HeatTransfer.Interfaces.HeatPort_a thermOutside
    "Aussenlufttemperatur (z.B. ueber PrescribedTemperature)"
    annotation (Placement(transformation(extent={{-10,480},{10,500}}),
        iconTransformation(extent={{-10,90},{10,110}})));
  Modelica.Blocks.Interfaces.RealInput WindSpeed(unit="m/s") "Windgeschwindigkeit"
    annotation (Placement(transformation(extent={{-520,200},{-480,240}}),
        iconTransformation(extent={{-120,30},{-80,70}})));
  AixLib.Utilities.Interfaces.SolarRad_in solarRad_A
    "Solarstrahlung Fassade A (obere Seite im Grundriss: Kueche, Bad, Essen, Wohnzimmer)"
    annotation (Placement(transformation(extent={{-510,150},{-490,170}}),
        iconTransformation(extent={{-110,-30},{-90,-10}})));
  AixLib.Utilities.Interfaces.SolarRad_in solarRad_B
    "Solarstrahlung Fassade B (untere Seite: Abstellkammer, Fluren, Eltern, Kinder)"
    annotation (Placement(transformation(extent={{-510,100},{-490,120}}),
        iconTransformation(extent={{-110,-60},{-90,-40}})));

  // ---------------- interne Hilfsbloecke ----------------
  Modelica.Blocks.Sources.Constant yVentil(k=y_Ventil) "Ventilstellung (konstant)"
    annotation (Placement(transformation(extent={{260,100},{276,116}})));
  Modelica.Blocks.Sources.Constant luftwechsel(k=n_Luftwechsel) "Luftwechsel in 1/h"
    annotation (Placement(transformation(extent={{260,76},{276,92}})));
  Modelica.Thermal.HeatTransfer.Sources.FixedTemperature TTreppenhaus(T=T_Treppenhaus)
    annotation (Placement(transformation(extent={{300,76},{316,92}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_Tuer_Treppenhaus(G=U_Tuer*A_Tuer)
    annotation (Placement(transformation(extent={{440,-80},{456,-68}})));
  // ---------------- Ruecklaufrohre (gleiche Struktur wie Vorlauf, Gegenrichtung) ----------------

  // ---------------- Waermekopplung der Raeume ----------------
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_Kueche_WC_Bad(G=U_Innenwand*L_Kueche_WC_Bad*h_Wand)
    annotation (Placement(transformation(extent={{260,40},{276,52}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_Kueche_Essen(G=U_Innenwand*L_Kueche_Essen*h_Wand)
    annotation (Placement(transformation(extent={{288,40},{304,52}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_WC_Bad_Essen(G=U_Innenwand*L_WC_Bad_Essen*h_Wand)
    annotation (Placement(transformation(extent={{316,40},{332,52}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_WC_Bad_Flur1(G=U_Innenwand*L_WC_Bad_Flur1*h_Wand)
    annotation (Placement(transformation(extent={{344,40},{360,52}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_WC_Bad_Abst(G=U_Innenwand*L_WC_Bad_Abst*h_Wand)
    annotation (Placement(transformation(extent={{372,40},{388,52}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_Essen_Flur1(G=U_Innenwand*L_Essen_Flur1*h_Wand)
    annotation (Placement(transformation(extent={{400,40},{416,52}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_Essen_Wohn(G=U_Innenwand*L_Essen_Wohn*h_Wand)
    annotation (Placement(transformation(extent={{428,40},{444,52}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_Wohn_Flur2(G=U_Innenwand*L_Wohn_Flur2*h_Wand)
    annotation (Placement(transformation(extent={{456,40},{472,52}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_Flur1_Abst(G=U_Innenwand*L_Flur1_Abst*h_Wand)
    annotation (Placement(transformation(extent={{260,12},{276,24}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_Flur1_Eltern(G=U_Innenwand*L_Flur1_Eltern*h_Wand)
    annotation (Placement(transformation(extent={{288,12},{304,24}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_Flur1_Kinder(G=U_Innenwand*L_Flur1_Kinder*h_Wand)
    annotation (Placement(transformation(extent={{316,12},{332,24}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_Flur2_Kinder(G=U_Innenwand*L_Flur2_Kinder*h_Wand)
    annotation (Placement(transformation(extent={{344,12},{360,24}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_Abst_Eltern(G=U_Innenwand*L_Abst_Eltern*h_Wand)
    annotation (Placement(transformation(extent={{372,12},{388,24}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_Eltern_Kinder(G=U_Innenwand*L_Eltern_Kinder*h_Wand)
    annotation (Placement(transformation(extent={{400,12},{416,24}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_offen_Essen_Wohn(G=G_offen_je_m2*B_offen_Essen_Wohn*h_Oeffnung)
    annotation (Placement(transformation(extent={{428,12},{444,24}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_offen_Flur1_Flur2(G=G_offen_je_m2*B_offen_Flur1_Flur2*h_Oeffnung)
    annotation (Placement(transformation(extent={{456,12},{472,24}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_Kinder_Treppenhaus(G=U_Innenwand*L_Kinder_Treppenhaus*h_Wand)
    annotation (Placement(transformation(extent={{260,-16},{276,-4}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_Flur2_Treppenhaus(G=U_Innenwand*L_Flur2_Treppenhaus*h_Wand)
    annotation (Placement(transformation(extent={{288,-16},{304,-4}})));
  Modelica.Thermal.HeatTransfer.Components.ThermalConductor G_Wohn_Treppenhaus(G=U_Innenwand*L_Wohn_Treppenhaus*h_Wand)
    annotation (Placement(transformation(extent={{316,-16},{332,-4}})));

  AixLib.ThermalZones.HighOrder.Rooms.OFD.Ow2IwL1IwS1Gr1Uf1 WC_Bad(
    redeclare AixLib.DataBase.Walls.Collections.OFD.EnEV2009Heavy wallTypes,
    energyDynamicsWalls=Modelica.Fluid.Types.Dynamics.SteadyStateInitial,
    redeclare package Medium = MediumAir,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    TWalls_start=290.15,
    redeclare model WindowModel =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.WindowSimple,
    redeclare AixLib.DataBase.WindowsDoors.Simple.WindowSimple_EnEV2002
      Type_Win,
    redeclare model CorrSolarGainWin =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.BaseClasses.CorrectionSolarGain.CorGSimple,
    use_infiltEN12831=use_Infiltration,
    n50=3,
    withDoor1=false,
    withDoor2=false,
    withWindow1=false,
    solar_absorptance_OW=0.6,
    room_length=L_Raum_WC_Bad,
    room_width=B_Raum_WC_Bad,
    room_height=H_Raum_WC_Bad,
    windowarea_OW1=A_Fenster_WC_Bad,
    withWindow2=false,
    windowarea_OW2=0,
    T0_air=T0_Raum_WC_Bad)
    annotation (Placement(transformation(extent={{-98,28},{-62,64}})));
  AixLib.Fluid.HeatExchangers.Radiators.Radiator radiator_ML_delta2(
    redeclare package Medium = Medium,
    m_flow_nominal=m_flow_Soll_WC_Bad,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    selectable=true,
    radiatorType=AixLib.DataBase.Radiators.RadiatorBaseDataDefinition(
      NominalPower=Q_Kat_WC_Bad/B_HK_WC_Bad,
      RT_nom={343.15,328.15,293.15},
      PressureDrop=548208,
      Exponent=n_HK_WC_Bad,
      VolumeWater=VolumeWater_je_mHoehe*H_HK_WC_Bad,
      MassSteel=MassSteel_je_mHoehe*H_HK_WC_Bad,
      Type=AixLib.Fluid.HeatExchangers.Radiators.BaseClasses.RadiatorTypes.PanelRadiator21,
      length=B_HK_WC_Bad,
      height=H_HK_WC_Bad),
    calc_dT=AixLib.Fluid.HeatExchangers.Radiators.BaseClasses.CalcExcessTemp.log,
    initDynamicsWall=Modelica.Fluid.Types.Dynamics.SteadyStateInitial)                                                       annotation(Placement(transformation(extent={{-90,-10},
            {-70,10}})));
  AixLib.Fluid.Sensors.TemperatureTwoPort senTemIn2(
    redeclare package Medium = Medium,
    m_flow_nominal=0.001,
    T_start=T_start_Wasser) "Temperature sensor"
    annotation (Placement(transformation(extent={{-126,-10},{-106,10}})));
  AixLib.Fluid.Actuators.Valves.TwoWayEqualPercentage
                                                  heatValve_new2(
    redeclare package Medium = Medium,
    CvData=AixLib.Fluid.Types.CvTypes.Kv,
    Kv=Kv_WC_Bad,
    m_flow_nominal=m_flow_Soll_WC_Bad)                                               annotation(Placement(transformation(extent={{-144,-6},
            {-136,4}})));
  AixLib.ThermalZones.HighOrder.Rooms.OFD.Ow2IwL1IwS1Gr1Uf1 Esszimmer(
    redeclare AixLib.DataBase.Walls.Collections.OFD.EnEV2009Heavy wallTypes,
    energyDynamicsWalls=Modelica.Fluid.Types.Dynamics.SteadyStateInitial,
    redeclare package Medium = MediumAir,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    TWalls_start=290.15,
    redeclare model WindowModel =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.WindowSimple,
    redeclare AixLib.DataBase.WindowsDoors.Simple.WindowSimple_EnEV2002
      Type_Win(Uw=1.3),
    redeclare model CorrSolarGainWin =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.BaseClasses.CorrectionSolarGain.CorGSimple,
    use_infiltEN12831=use_Infiltration,
    n50=3,
    withDoor1=false,
    withDoor2=false,
    withWindow1=true,
    solar_absorptance_OW=0.6,
    room_length=L_Raum_Essen,
    room_width=B_Raum_Essen,
    room_height=H_Raum_Essen,
    windowarea_OW1=A_Fenster_Essen,
    withWindow2=false,
    windowarea_OW2=1.73,
    T0_air=T0_Raum_Essen)
    annotation (Placement(transformation(extent={{32,30},{68,66}})));
  AixLib.Fluid.HeatExchangers.Radiators.Radiator radiator_ML_delta3(
    redeclare package Medium = Medium,
    m_flow_nominal=m_flow_Soll_Essen,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    selectable=true,
    radiatorType=AixLib.DataBase.Radiators.RadiatorBaseDataDefinition(
      NominalPower=Q_Kat_Essen/B_HK_Essen,
      RT_nom={343.15,328.15,293.15},
      PressureDrop=548208,
      Exponent=n_HK_Essen,
      VolumeWater=VolumeWater_je_mHoehe*H_HK_Essen,
      MassSteel=MassSteel_je_mHoehe*H_HK_Essen,
      Type=AixLib.Fluid.HeatExchangers.Radiators.BaseClasses.RadiatorTypes.PanelRadiator21,
      length=B_HK_Essen,
      height=H_HK_Essen),
    calc_dT=AixLib.Fluid.HeatExchangers.Radiators.BaseClasses.CalcExcessTemp.log,
    initDynamicsWall=Modelica.Fluid.Types.Dynamics.SteadyStateInitial)                                                       annotation(Placement(transformation(extent={{40,-8},
            {60,12}})));
  AixLib.Fluid.Sensors.TemperatureTwoPort senTemIn3(
    redeclare package Medium = Medium,
    m_flow_nominal=0.001,
    T_start=T_start_Wasser) "Temperature sensor"
    annotation (Placement(transformation(extent={{4,-8},{24,12}})));
  AixLib.Fluid.Actuators.Valves.TwoWayEqualPercentage
                                                  heatValve_new3(
    redeclare package Medium = Medium,
    CvData=AixLib.Fluid.Types.CvTypes.Kv,
    Kv=Kv_Essen,
    m_flow_nominal=m_flow_Soll_Essen)                                               annotation(Placement(transformation(extent={{-12,-4},
            {-4,6}})));
  AixLib.ThermalZones.HighOrder.Rooms.OFD.Ow2IwL1IwS1Gr1Uf1 Wohnzimmer(
    redeclare AixLib.DataBase.Walls.Collections.OFD.EnEV2009Heavy wallTypes,
    energyDynamicsWalls=Modelica.Fluid.Types.Dynamics.SteadyStateInitial,
    redeclare package Medium = MediumAir,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    TWalls_start=290.15,
    redeclare model WindowModel =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.WindowSimple,
    redeclare AixLib.DataBase.WindowsDoors.Simple.WindowSimple_EnEV2002
      Type_Win(Uw=1.3),
    redeclare model CorrSolarGainWin =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.BaseClasses.CorrectionSolarGain.CorGSimple,
    use_infiltEN12831=use_Infiltration,
    n50=3,
    withDoor1=false,
    withDoor2=false,
    withWindow1=true,
    solar_absorptance_OW=0.6,
    room_length=L_Raum_Wohn,
    room_width=B_Raum_Wohn,
    room_height=H_Raum_Wohn,
    windowarea_OW1=A_Fenster_Wohn,
    withWindow2=false,
    windowarea_OW2=1.73,
    T0_air=T0_Raum_Wohn)
    annotation (Placement(transformation(extent={{156,32},{192,68}})));
  AixLib.Fluid.HeatExchangers.Radiators.Radiator radiator_ML_delta4(
    redeclare package Medium = Medium,
    m_flow_nominal=m_flow_Soll_Wohn,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    selectable=true,
    radiatorType=AixLib.DataBase.Radiators.RadiatorBaseDataDefinition(
      NominalPower=Q_Kat_Wohn/B_HK_Wohn,
      RT_nom={343.15,328.15,293.15},
      PressureDrop=548208,
      Exponent=n_HK_Wohn,
      VolumeWater=VolumeWater_je_mHoehe*H_HK_Wohn,
      MassSteel=MassSteel_je_mHoehe*H_HK_Wohn,
      Type=AixLib.Fluid.HeatExchangers.Radiators.BaseClasses.RadiatorTypes.PanelRadiator21,
      length=B_HK_Wohn,
      height=H_HK_Wohn),
    calc_dT=AixLib.Fluid.HeatExchangers.Radiators.BaseClasses.CalcExcessTemp.log,
    initDynamicsWall=Modelica.Fluid.Types.Dynamics.SteadyStateInitial)                                                       annotation(Placement(transformation(extent={{164,-6},
            {184,14}})));
  AixLib.Fluid.Sensors.TemperatureTwoPort senTemIn4(
    redeclare package Medium = Medium,
    m_flow_nominal=0.001,
    T_start=T_start_Wasser) "Temperature sensor"
    annotation (Placement(transformation(extent={{128,-6},{148,14}})));
  AixLib.Fluid.Actuators.Valves.TwoWayEqualPercentage
                                                  heatValve_new4(
    redeclare package Medium = Medium,
    CvData=AixLib.Fluid.Types.CvTypes.Kv,
    Kv=Kv_Wohnraum,
    m_flow_nominal=m_flow_Soll_Wohn)                                               annotation(Placement(transformation(extent={{110,0},
            {118,10}})));
  AixLib.ThermalZones.HighOrder.Rooms.OFD.Ow2IwL1IwS1Gr1Uf1 Abstellkammer(
    redeclare AixLib.DataBase.Walls.Collections.OFD.EnEV2009Heavy wallTypes,
    energyDynamicsWalls=Modelica.Fluid.Types.Dynamics.SteadyStateInitial,
    redeclare package Medium = MediumAir,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    TWalls_start=290.15,
    redeclare model WindowModel =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.WindowSimple,
    redeclare AixLib.DataBase.WindowsDoors.Simple.WindowSimple_EnEV2002
      Type_Win,
    redeclare model CorrSolarGainWin =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.BaseClasses.CorrectionSolarGain.CorGSimple,
    use_infiltEN12831=use_Infiltration,
    n50=3,
    withDoor1=false,
    withDoor2=false,
    withWindow1=false,
    solar_absorptance_OW=0.6,
    room_length=L_Raum_Abst,
    room_width=B_Raum_Abst,
    room_height=H_Raum_Abst,
    windowarea_OW1=A_Fenster_Abst,
    withWindow2=false,
    windowarea_OW2=1.73,
    T0_air=T0_Raum_Abst)
    annotation (Placement(transformation(extent={{-98,-98},{-62,-62}})));
  AixLib.ThermalZones.HighOrder.Rooms.OFD.Ow2IwL1IwS1Gr1Uf1 Flur2(
    redeclare AixLib.DataBase.Walls.Collections.OFD.EnEV2009Heavy wallTypes,
    energyDynamicsWalls=Modelica.Fluid.Types.Dynamics.SteadyStateInitial,
    redeclare package Medium = MediumAir,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    TWalls_start=290.15,
    redeclare model WindowModel =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.WindowSimple,
    redeclare AixLib.DataBase.WindowsDoors.Simple.WindowSimple_EnEV2002
      Type_Win,
    redeclare model CorrSolarGainWin =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.BaseClasses.CorrectionSolarGain.CorGSimple,
    use_infiltEN12831=use_Infiltration,
    n50=3,
    withDoor1=false,
    withDoor2=false,
    withWindow1=false,
    solar_absorptance_OW=0.6,
    room_length=L_Raum_Flur2,
    room_width=B_Raum_Flur2,
    room_height=H_Raum_Flur2,
    windowarea_OW1=A_Fenster_Flur2,
    withWindow2=false,
    windowarea_OW2=1.73,
    T0_air=T0_Raum_Flur2)
    annotation (Placement(transformation(extent={{32,-96},{68,-60}})));
  AixLib.ThermalZones.HighOrder.Rooms.OFD.Ow2IwL1IwS1Gr1Uf1 Flur1(
    redeclare AixLib.DataBase.Walls.Collections.OFD.EnEV2009Heavy wallTypes,
    energyDynamicsWalls=Modelica.Fluid.Types.Dynamics.SteadyStateInitial,
    redeclare package Medium = MediumAir,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    TWalls_start=290.15,
    redeclare model WindowModel =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.WindowSimple,
    redeclare AixLib.DataBase.WindowsDoors.Simple.WindowSimple_EnEV2002
      Type_Win,
    redeclare model CorrSolarGainWin =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.BaseClasses.CorrectionSolarGain.CorGSimple,
    use_infiltEN12831=use_Infiltration,
    n50=3,
    withDoor1=false,
    withDoor2=false,
    withWindow1=false,
    solar_absorptance_OW=0.6,
    room_length=L_Raum_Flur1,
    room_width=B_Raum_Flur1,
    room_height=H_Raum_Flur1,
    windowarea_OW1=A_Fenster_Flur1,
    withWindow2=false,
    windowarea_OW2=1.73,
    T0_air=T0_Raum_Flur1)
    annotation (Placement(transformation(extent={{156,-94},{192,-58}})));
  AixLib.ThermalZones.HighOrder.Rooms.OFD.Ow2IwL1IwS1Gr1Uf1 Elternzimmer(
    redeclare AixLib.DataBase.Walls.Collections.OFD.EnEV2009Heavy wallTypes,
    energyDynamicsWalls=Modelica.Fluid.Types.Dynamics.SteadyStateInitial,
    redeclare package Medium = MediumAir,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    TWalls_start=290.15,
    redeclare model WindowModel =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.WindowSimple,
    redeclare AixLib.DataBase.WindowsDoors.Simple.WindowSimple_EnEV2002
      Type_Win(Uw=1.3),
    redeclare model CorrSolarGainWin =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.BaseClasses.CorrectionSolarGain.CorGSimple,
    use_infiltEN12831=use_Infiltration,
    n50=3,
    withDoor1=false,
    withDoor2=false,
    withWindow1=true,
    solar_absorptance_OW=0.6,
    room_length=L_Raum_Eltern,
    room_width=B_Raum_Eltern,
    room_height=H_Raum_Eltern,
    windowarea_OW1=A_Fenster_Eltern,
    withWindow2=false,
    windowarea_OW2=1.73,
    T0_air=T0_Raum_Eltern)
    annotation (Placement(transformation(extent={{-100,-214},{-64,-178}})));
  AixLib.Fluid.HeatExchangers.Radiators.Radiator radiator_ML_delta8(
    redeclare package Medium = Medium,
    m_flow_nominal=m_flow_Soll_Eltern,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    selectable=true,
    radiatorType=AixLib.DataBase.Radiators.RadiatorBaseDataDefinition(
      NominalPower=Q_Kat_Eltern/B_HK_Eltern,
      RT_nom={343.15,328.15,293.15},
      PressureDrop=548208,
      Exponent=n_HK_Eltern,
      VolumeWater=VolumeWater_je_mHoehe*H_HK_Eltern,
      MassSteel=MassSteel_je_mHoehe*H_HK_Eltern,
      Type=AixLib.Fluid.HeatExchangers.Radiators.BaseClasses.RadiatorTypes.PanelRadiator21,
      length=B_HK_Eltern,
      height=H_HK_Eltern),
    calc_dT=AixLib.Fluid.HeatExchangers.Radiators.BaseClasses.CalcExcessTemp.log,
    initDynamicsWall=Modelica.Fluid.Types.Dynamics.SteadyStateInitial)                                                       annotation(Placement(transformation(extent={{-92,
            -252},{-72,-232}})));
  AixLib.Fluid.Sensors.TemperatureTwoPort senTemIn8(
    redeclare package Medium = Medium,
    m_flow_nominal=0.001,
    T_start=T_start_Wasser) "Temperature sensor"
    annotation (Placement(transformation(extent={{-128,-252},{-108,-232}})));
  AixLib.Fluid.Actuators.Valves.TwoWayEqualPercentage
                                                  heatValve_new8(
    redeclare package Medium = Medium,
    CvData=AixLib.Fluid.Types.CvTypes.Kv,
    Kv=Kv_Eltern,
    m_flow_nominal=m_flow_Soll_Eltern)                                               annotation(Placement(transformation(extent={{-152,
            -246},{-144,-236}})));
  AixLib.ThermalZones.HighOrder.Rooms.OFD.Ow2IwL1IwS1Gr1Uf1 Kinderzimmer(
    redeclare AixLib.DataBase.Walls.Collections.OFD.EnEV2009Heavy wallTypes,
    energyDynamicsWalls=Modelica.Fluid.Types.Dynamics.SteadyStateInitial,
    calcMethodOut=AixLib.ThermalZones.HighOrder.Components.Types.CalcMethodConvectiveHeatTransfer.DIN_6946,
    redeclare package Medium = MediumAir,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    TWalls_start=290.15,
    redeclare model WindowModel =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.WindowSimple,
    redeclare AixLib.DataBase.WindowsDoors.Simple.WindowSimple_EnEV2002
      Type_Win(Uw=1.3),
    redeclare model CorrSolarGainWin =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.BaseClasses.CorrectionSolarGain.CorGSimple,
    use_infiltEN12831=use_Infiltration,
    n50=3,
    withDoor1=false,
    withDoor2=false,
    withWindow1=true,
    solar_absorptance_OW=0.6,
    room_length=L_Raum_Kinder,
    room_width=B_Raum_Kinder,
    room_height=H_Raum_Kinder,
    windowarea_OW1=A_Fenster_Kinder,
    withWindow2=false,
    windowarea_OW2=1.73,
    T0_air=T0_Raum_Kinder) annotation (Placement(transformation(
        extent={{-18,-18},{18,18}},
        rotation=0,
        origin={50,-196})));
  AixLib.Fluid.HeatExchangers.Radiators.Radiator radiator_ML_delta9(
    redeclare package Medium = Medium,
    m_flow_nominal=m_flow_Soll_Kinder,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    selectable=true,
    radiatorType=AixLib.DataBase.Radiators.RadiatorBaseDataDefinition(
      NominalPower=Q_Kat_Kinder/B_HK_Kinder,
      RT_nom={343.15,328.15,293.15},
      PressureDrop=548208,
      Exponent=n_HK_Kinder,
      VolumeWater=VolumeWater_je_mHoehe*H_HK_Kinder,
      MassSteel=MassSteel_je_mHoehe*H_HK_Kinder,
      Type=AixLib.Fluid.HeatExchangers.Radiators.BaseClasses.RadiatorTypes.PanelRadiator21,
      length=B_HK_Kinder,
      height=H_HK_Kinder),
    calc_dT=AixLib.Fluid.HeatExchangers.Radiators.BaseClasses.CalcExcessTemp.log,
    initDynamicsWall=Modelica.Fluid.Types.Dynamics.SteadyStateInitial)                                                       annotation(Placement(transformation(extent={{38,-250},
            {58,-230}})));
  AixLib.Fluid.Sensors.TemperatureTwoPort senTemIn9(
    redeclare package Medium = Medium,
    m_flow_nominal=0.001,
    T_start=T_start_Wasser) "Temperature sensor"
    annotation (Placement(transformation(extent={{2,-250},{22,-230}})));
  AixLib.Fluid.Actuators.Valves.TwoWayEqualPercentage
                                                  heatValve_new9(
    redeclare package Medium = Medium,
    CvData=AixLib.Fluid.Types.CvTypes.Kv,
    Kv=Kv_Kinder,
    m_flow_nominal=m_flow_Soll_Kinder)                                               annotation(Placement(transformation(extent={{-16,
            -244},{-8,-234}})));
  AixLib.ThermalZones.HighOrder.Rooms.OFD.Ow2IwL1IwS1Gr1Uf1 Kueche(
    redeclare AixLib.DataBase.Walls.Collections.OFD.EnEV2009Heavy wallTypes,
    energyDynamicsWalls=Modelica.Fluid.Types.Dynamics.SteadyStateInitial,
    redeclare package Medium = MediumAir,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    TWalls_start=290.15,
    redeclare model WindowModel =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.WindowSimple,
    redeclare AixLib.DataBase.WindowsDoors.Simple.WindowSimple_EnEV2002
      Type_Win(Uw=1.3),
    redeclare model CorrSolarGainWin =
        AixLib.ThermalZones.HighOrder.Components.WindowsDoors.BaseClasses.CorrectionSolarGain.CorGSimple,
    use_infiltEN12831=use_Infiltration,
    n50=3,
    withDoor1=false,
    withDoor2=false,
    withWindow1=true,
    solar_absorptance_OW=0.6,
    room_length=L_Raum_Kueche,
    room_width=B_Raum_Kueche,
    room_height=H_Raum_Kueche,
    windowarea_OW1=A_Fenster_Kueche,
    withWindow2=false,
    windowarea_OW2=1.73,
    T0_air=T0_Raum_Kueche)
    annotation (Placement(transformation(extent={{-98,138},{-62,174}})));
  AixLib.Fluid.HeatExchangers.Radiators.Radiator radiator_ML_delta10(
    redeclare package Medium = Medium,
    m_flow_nominal=m_flow_Soll_Kueche,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial,
    selectable=true,
    radiatorType=AixLib.DataBase.Radiators.RadiatorBaseDataDefinition(
      NominalPower=Q_Kat_Kueche/B_HK_Kueche,
      RT_nom={343.15,328.15,293.15},
      PressureDrop=548208,
      Exponent=n_HK_Kueche,
      VolumeWater=VolumeWater_je_mHoehe*H_HK_Kueche,
      MassSteel=MassSteel_je_mHoehe*H_HK_Kueche,
      Type=AixLib.Fluid.HeatExchangers.Radiators.BaseClasses.RadiatorTypes.PanelRadiator21,
      length=B_HK_Kueche,
      height=H_HK_Kueche),
    calc_dT=AixLib.Fluid.HeatExchangers.Radiators.BaseClasses.CalcExcessTemp.log,
    initDynamicsWall=Modelica.Fluid.Types.Dynamics.SteadyStateInitial)                                                       annotation(Placement(transformation(extent={{-90,100},
            {-70,120}})));
  AixLib.Fluid.Sensors.TemperatureTwoPort senTemIn10(
    redeclare package Medium = Medium,
    m_flow_nominal=0.001,
    T_start=T_start_Wasser) "Temperature sensor"
    annotation (Placement(transformation(extent={{-126,100},{-106,120}})));
  AixLib.Fluid.Actuators.Valves.TwoWayEqualPercentage
                                                  heatValve_new10(
    redeclare package Medium = Medium,
    CvData=AixLib.Fluid.Types.CvTypes.Kv,
    Kv=Kv_Kueche,
    m_flow_nominal=m_flow_Soll_Kueche)                                               annotation(Placement(transformation(extent={{-146,
            104},{-138,114}})));
  AixLib.Fluid.FixedResistances.SimplePipe Steigleitung_KnotenA(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_1,
    withHeattransfer=false,
    length=L_Rohr_1,
    lambda=0.0457,
    thickness=0.00265,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_1*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{10,-10},{-10,10}},
        rotation=0,
        origin={242,-116})));
  AixLib.Fluid.FixedResistances.SimplePipe KnotenA_KnotenB(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_4,
    withHeattransfer=false,
    length=L_Rohr_4,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_4*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{10,-10},{-10,10}},
        rotation=0,
        origin={-14,-116})));
  AixLib.Fluid.FixedResistances.SimplePipe KnotenB_Eltern(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_5,
    withHeattransfer=false,
    length=L_Rohr_5,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_5*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{10,-10},{-10,10}},
        rotation=90,
        origin={-218,-196})));
  AixLib.Fluid.FixedResistances.SimplePipe KnotenB_AbzweigBad(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_6,
    withHeattransfer=false,
    length=L_Rohr_6,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_6*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{10,-10},{-10,10}},
        rotation=270,
        origin={-220,-10})));
  AixLib.Fluid.FixedResistances.SimplePipe KnotenA_Kinder(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_3,
    withHeattransfer=false,
    length=L_Rohr_3,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_3*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{10,-10},{-10,10}},
        rotation=90,
        origin={6,-170})));
  AixLib.Fluid.FixedResistances.SimplePipe KnotenA_Wohnzimmer(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_2,
    withHeattransfer=false,
    length=L_Rohr_2,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_2*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{10,-10},{-10,10}},
        rotation=270,
        origin={112,-46})));
  AixLib.Fluid.FixedResistances.SimplePipe AbzweigBad_Bad(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_9,
    withHeattransfer=false,
    length=L_Rohr_9,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_9*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{-10,-10},{10,10}},
        rotation=0,
        origin={-178,0})));
  AixLib.Fluid.FixedResistances.SimplePipe AbzweigEssen_Essen(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_10,
    withHeattransfer=false,
    length=L_Rohr_10,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_10*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{-10,-10},{10,10}},
        rotation=0,
        origin={-178,42})));
  AixLib.Fluid.FixedResistances.SimplePipe AbzweigBad_AbzweigEssen(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_7,
    withHeattransfer=false,
    length=L_Rohr_7,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_7*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{10,-10},{-10,10}},
        rotation=270,
        origin={-220,28})));
  AixLib.Fluid.FixedResistances.SimplePipe AbzweigEssen_AbzweigKueche(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_8,
    withHeattransfer=false,
    length=L_Rohr_8,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_8*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{10,-10},{-10,10}},
        rotation=270,
        origin={-220,94})));
  AixLib.Fluid.FixedResistances.SimplePipe AbzweigKueche_Kueche(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_11,
    withHeattransfer=false,
    length=L_Rohr_11,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_11*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{-10,-10},{10,10}},
        rotation=0,
        origin={-184,108})));
  AixLib.Fluid.FixedResistances.SimplePipe KnotenA_Kinder_RL(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_3,
    withHeattransfer=false,
    length=L_Rohr_3,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_3*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{-10,-10},{10,10}},
        rotation=90,
        origin={-18,-170})));
  AixLib.Fluid.FixedResistances.SimplePipe KnotenB_Eltern_RL(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_5,
    withHeattransfer=false,
    length=L_Rohr_5,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_5*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{-10,-10},{10,10}},
        rotation=90,
        origin={-242,-196})));
  AixLib.Fluid.FixedResistances.SimplePipe KnotenA_KnotenB_RL(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_4,
    withHeattransfer=false,
    length=L_Rohr_4,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_4*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{-10,-10},{10,10}},
        rotation=0,
        origin={-14,-140})));
  AixLib.Fluid.FixedResistances.SimplePipe Steigleitung_KnotenA_RL(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_1,
    withHeattransfer=false,
    length=L_Rohr_1,
    lambda=0.0457,
    thickness=0.00265,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_1*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{-10,-10},{10,10}},
        rotation=0,
        origin={242,-152})));
  AixLib.Fluid.FixedResistances.SimplePipe KnotenA_Wohnzimmer_RL(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_2,
    withHeattransfer=false,
    length=L_Rohr_2,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_2*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{-10,-10},{10,10}},
        rotation=270,
        origin={132,-46})));
  AixLib.Fluid.FixedResistances.SimplePipe AbzweigBad_Bad_RL(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_9,
    withHeattransfer=false,
    length=L_Rohr_9,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_9*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{10,-10},{-10,10}},
        rotation=0,
        origin={-178,-24})));
  AixLib.Fluid.FixedResistances.SimplePipe AbzweigEssen_Essen_RL(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_10,
    withHeattransfer=false,
    length=L_Rohr_10,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_10*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{10,-10},{-10,10}},
        rotation=0,
        origin={50,-22})));
  AixLib.Fluid.FixedResistances.SimplePipe AbzweigKueche_Kueche_RL(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_11,
    withHeattransfer=false,
    length=L_Rohr_11,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_11*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{-10,-10},{10,10}},
        rotation=0,
        origin={-184,84})));
  AixLib.Fluid.FixedResistances.SimplePipe AbzweigEssen_AbzweigKueche_RL(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_8,
    withHeattransfer=false,
    length=L_Rohr_8,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_8*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{-10,-10},{10,10}},
        rotation=270,
        origin={-260,94})));
  AixLib.Fluid.FixedResistances.SimplePipe AbzweigBad_AbzweigEssen_RL(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_7,
    withHeattransfer=false,
    length=L_Rohr_7,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_7*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{-10,-10},{10,10}},
        rotation=270,
        origin={-260,28})));
  AixLib.Fluid.FixedResistances.SimplePipe KnotenB_AbzweigBad_RL(
    redeclare package Medium = Medium,
    nNodes=4,
    roughness=1e-4,
    dh=dh_Rohr_6,
    withHeattransfer=false,
    length=L_Rohr_6,
    lambda=0.035,
    thickness=0.001,
    T_start=T_start_Wasser,
    m_flow_nominal=V_Rohr_6*rho_Auslegung/3.6e6,
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial) annotation (
      Placement(transformation(
        extent={{-10,-10},{10,10}},
        rotation=270,
        origin={-260,-10})));
  AixLib.Fluid.FixedResistances.PressureDrop
                                      res(
    redeclare package Medium = Medium,
    m_flow_nominal=1,
    dp_nominal=100000)
    "Pipe"
    annotation (Placement(transformation(extent={{-60,102},{-46,118}})));
  AixLib.Fluid.FixedResistances.PressureDrop
                                      res1(
    redeclare package Medium = Medium,
    m_flow_nominal=1,
    dp_nominal=100000)
    "Pipe"
    annotation (Placement(transformation(extent={{-62,-8},{-48,8}})));
  AixLib.Fluid.FixedResistances.PressureDrop
                                      res2(
    redeclare package Medium = Medium,
    m_flow_nominal=1,
    dp_nominal=100000)
    "Pipe"
    annotation (Placement(transformation(extent={{68,-6},{82,10}})));
  AixLib.Fluid.FixedResistances.PressureDrop
                                      res3(
    redeclare package Medium = Medium,
    m_flow_nominal=1,
    dp_nominal=100000)
    "Pipe"
    annotation (Placement(transformation(extent={{192,-4},{206,12}})));
  AixLib.Fluid.FixedResistances.PressureDrop
                                      res4(
    redeclare package Medium = Medium,
    m_flow_nominal=1,
    dp_nominal=100000)
    "Pipe"
    annotation (Placement(transformation(extent={{66,-248},{80,-232}})));
  AixLib.Fluid.FixedResistances.PressureDrop
                                      res5(
    redeclare package Medium = Medium,
    m_flow_nominal=1,
    dp_nominal=100000)
    "Pipe"
    annotation (Placement(transformation(extent={{-64,-250},{-50,-234}})));
equation
  connect(Wohnzimmer.thermRoom, radiator_ML_delta4.ConvectiveHeat)
    annotation (Line(points={{171.48,50},{172,50},{172,6}}, color={191,0,0}));
  connect(Kinderzimmer.thermRoom, radiator_ML_delta9.ConvectiveHeat)
    annotation (Line(points={{47.48,-196},{46,-196},{46,-238}}, color={191,0,0}));
  connect(Elternzimmer.thermRoom, radiator_ML_delta8.ConvectiveHeat)
    annotation (Line(points={{-84.52,-196},{-84,-198},{-84,-240}}, color={191,0,
          0}));
  connect(Esszimmer.thermRoom, radiator_ML_delta3.ConvectiveHeat)
    annotation (Line(points={{47.48,48},{48,48},{48,4}}, color={191,0,0}));
  connect(WC_Bad.thermRoom, radiator_ML_delta2.ConvectiveHeat)
    annotation (Line(points={{-82.52,46},{-82,50},{-82,2}}, color={191,0,0}));
  connect(Kueche.thermRoom, radiator_ML_delta10.ConvectiveHeat) annotation (
      Line(points={{-82.52,156},{-82,154},{-82,112}}, color={191,0,0}));
  connect(senTemIn9.port_b,radiator_ML_delta9. port_a)
    annotation (Line(points={{22,-240},{38,-240}},   color={0,127,255}));
  connect(senTemIn8.port_b,radiator_ML_delta8. port_a)
    annotation (Line(points={{-108,-242},{-92,-242}},color={0,127,255}));
  connect(senTemIn2.port_b,radiator_ML_delta2. port_a)
    annotation (Line(points={{-106,0},{-90,0}},  color={0,127,255}));
  connect(senTemIn3.port_b,radiator_ML_delta3. port_a)
    annotation (Line(points={{24,2},{40,2}},   color={0,127,255}));
  connect(senTemIn4.port_b,radiator_ML_delta4. port_a)
    annotation (Line(points={{148,4},{164,4}}, color={0,127,255}));
  connect(heatValve_new4.port_b,senTemIn4. port_a)
    annotation (Line(points={{118,5},{118,4},{128,4}}, color={0,127,255}));
  connect(heatValve_new3.port_b,senTemIn3. port_a)
    annotation (Line(points={{-4,1},{-4,2},{4,2}},      color={0,127,255}));
  connect(heatValve_new2.port_b,senTemIn2. port_a)
    annotation (Line(points={{-136,-1},{-132,0},{-126,0}},color={0,127,255}));
  connect(senTemIn10.port_b,radiator_ML_delta10. port_a)
    annotation (Line(points={{-106,110},{-90,110}},color={0,127,255}));
  connect(heatValve_new10.port_b,senTemIn10. port_a) annotation (Line(points={{-138,
          109},{-138,110},{-126,110}},   color={0,127,255}));
  connect(heatValve_new8.port_b,senTemIn8. port_a) annotation (Line(points={{-144,
          -241},{-140,-242},{-128,-242}},
                                        color={0,127,255}));
  connect(heatValve_new9.port_b,senTemIn9. port_a) annotation (Line(points={{-8,-239},
          {-4,-240},{2,-240}},          color={0,127,255}));
  connect(Steigleitung_KnotenA.port_b, KnotenA_Wohnzimmer.port_a) annotation (
      Line(points={{232,-116},{112,-116},{112,-56}},                   color={0,
          127,255}));
  connect(Steigleitung_KnotenA.port_b, KnotenA_KnotenB.port_a)
    annotation (Line(points={{232,-116},{-4,-116}}, color={0,127,255}));
  connect(Steigleitung_KnotenA.port_b, KnotenA_Kinder.port_a) annotation (Line(
        points={{232,-116},{82,-116},{82,-148},{6,-148},{6,-160}}, color={0,127,
          255}));
  connect(KnotenA_KnotenB.port_b, KnotenB_Eltern.port_a) annotation (Line(
        points={{-24,-116},{-218,-116},{-218,-186}}, color={0,127,255}));
  connect(KnotenA_KnotenB.port_b, KnotenB_AbzweigBad.port_a) annotation (Line(
        points={{-24,-116},{-220,-116},{-220,-20}}, color={0,127,255}));
  connect(KnotenB_AbzweigBad.port_b, AbzweigBad_Bad.port_a)
    annotation (Line(points={{-220,0},{-188,0}}, color={0,127,255}));
  connect(AbzweigBad_Bad.port_b,heatValve_new2. port_a)
    annotation (Line(points={{-168,0},{-164,-1},{-144,-1}},
                                                          color={0,127,255}));
  connect(AbzweigEssen_Essen.port_b, heatValve_new3.port_a) annotation (Line(
        points={{-168,42},{-112,42},{-112,76},{-24,76},{-24,1},{-12,1}}, color=
          {0,127,255}));
  connect(KnotenA_Kinder.port_b,heatValve_new9. port_a) annotation (Line(points={{6,-180},
          {6,-192},{-20,-192},{-20,-239},{-16,-239}},              color={0,127,
          255}));
  connect(KnotenB_Eltern.port_b,heatValve_new8. port_a) annotation (Line(points={{-218,
          -206},{-218,-241},{-152,-241}},    color={0,127,255}));
  connect(KnotenB_AbzweigBad.port_b, AbzweigBad_AbzweigEssen.port_a)
    annotation (Line(points={{-220,0},{-220,18}}, color={0,127,255}));
  connect(AbzweigBad_AbzweigEssen.port_b, AbzweigEssen_Essen.port_a)
    annotation (Line(points={{-220,38},{-220,42},{-188,42}}, color={0,127,255}));
  connect(AbzweigBad_AbzweigEssen.port_b, AbzweigEssen_AbzweigKueche.port_a)
    annotation (Line(points={{-220,38},{-220,84}}, color={0,127,255}));
  connect(AbzweigKueche_Kueche.port_b, heatValve_new10.port_a) annotation (Line(
        points={{-174,108},{-172,109},{-146,109}}, color={0,127,255}));
  connect(AbzweigKueche_Kueche.port_a, AbzweigEssen_AbzweigKueche.port_b)
    annotation (Line(points={{-194,108},{-220,108},{-220,104}}, color={0,127,
          255}));
  connect(KnotenA_Wohnzimmer.port_b, heatValve_new4.port_a)
    annotation (Line(points={{112,-36},{110,-36},{110,5}}, color={0,127,255}));

  // ---------------- neue Verbindungen ----------------
  connect(TTreppenhaus.port, G_Tuer_Treppenhaus.port_a);
  connect(G_Tuer_Treppenhaus.port_b, Flur2.thermRoom);
  connect(yVentil.y, heatValve_new2.y);
  connect(yVentil.y, heatValve_new3.y);
  connect(yVentil.y, heatValve_new4.y);
  connect(yVentil.y, heatValve_new8.y);
  connect(yVentil.y, heatValve_new9.y);
  connect(yVentil.y, heatValve_new10.y);
  connect(Kueche.thermRoom, G_Kueche_WC_Bad.port_a);
  connect(G_Kueche_WC_Bad.port_b, WC_Bad.thermRoom);
  connect(Kueche.thermRoom, G_Kueche_Essen.port_a);
  connect(G_Kueche_Essen.port_b, Esszimmer.thermRoom);
  connect(WC_Bad.thermRoom, G_WC_Bad_Essen.port_a);
  connect(G_WC_Bad_Essen.port_b, Esszimmer.thermRoom);
  connect(WC_Bad.thermRoom, G_WC_Bad_Flur1.port_a);
  connect(G_WC_Bad_Flur1.port_b, Flur1.thermRoom);
  connect(WC_Bad.thermRoom, G_WC_Bad_Abst.port_a);
  connect(G_WC_Bad_Abst.port_b, Abstellkammer.thermRoom);
  connect(Esszimmer.thermRoom, G_Essen_Flur1.port_a);
  connect(G_Essen_Flur1.port_b, Flur1.thermRoom);
  connect(Esszimmer.thermRoom, G_Essen_Wohn.port_a);
  connect(G_Essen_Wohn.port_b, Wohnzimmer.thermRoom);
  connect(Wohnzimmer.thermRoom, G_Wohn_Flur2.port_a);
  connect(G_Wohn_Flur2.port_b, Flur2.thermRoom);
  connect(Flur1.thermRoom, G_Flur1_Abst.port_a);
  connect(G_Flur1_Abst.port_b, Abstellkammer.thermRoom);
  connect(Flur1.thermRoom, G_Flur1_Eltern.port_a);
  connect(G_Flur1_Eltern.port_b, Elternzimmer.thermRoom);
  connect(Flur1.thermRoom, G_Flur1_Kinder.port_a);
  connect(G_Flur1_Kinder.port_b, Kinderzimmer.thermRoom);
  connect(Flur2.thermRoom, G_Flur2_Kinder.port_a);
  connect(G_Flur2_Kinder.port_b, Kinderzimmer.thermRoom);
  connect(Abstellkammer.thermRoom, G_Abst_Eltern.port_a);
  connect(G_Abst_Eltern.port_b, Elternzimmer.thermRoom);
  connect(Elternzimmer.thermRoom, G_Eltern_Kinder.port_a);
  connect(G_Eltern_Kinder.port_b, Kinderzimmer.thermRoom);
  connect(Esszimmer.thermRoom, G_offen_Essen_Wohn.port_a);
  connect(G_offen_Essen_Wohn.port_b, Wohnzimmer.thermRoom);
  connect(Flur1.thermRoom, G_offen_Flur1_Flur2.port_a);
  connect(G_offen_Flur1_Flur2.port_b, Flur2.thermRoom);
  connect(TTreppenhaus.port, G_Kinder_Treppenhaus.port_a);
  connect(G_Kinder_Treppenhaus.port_b, Kinderzimmer.thermRoom);
  connect(TTreppenhaus.port, G_Flur2_Treppenhaus.port_a);
  connect(G_Flur2_Treppenhaus.port_b, Flur2.thermRoom);
  connect(TTreppenhaus.port, G_Wohn_Treppenhaus.port_a);
  connect(G_Wohn_Treppenhaus.port_b, Wohnzimmer.thermRoom);
  connect(thermOutside, Kueche.thermOutside);
  connect(WindSpeed, Kueche.WindSpeedPort);
  connect(luftwechsel.y, Kueche.AirExchangePort);
  connect(solarRad_A, Kueche.SolarRadiationPort_OW1);
  connect(solarRad_A, Kueche.SolarRadiationPort_OW2);
  connect(thermOutside, WC_Bad.thermOutside);
  connect(WindSpeed, WC_Bad.WindSpeedPort);
  connect(luftwechsel.y, WC_Bad.AirExchangePort);
  connect(solarRad_A, WC_Bad.SolarRadiationPort_OW1);
  connect(solarRad_A, WC_Bad.SolarRadiationPort_OW2);
  connect(thermOutside, Esszimmer.thermOutside);
  connect(WindSpeed, Esszimmer.WindSpeedPort);
  connect(luftwechsel.y, Esszimmer.AirExchangePort);
  connect(solarRad_A, Esszimmer.SolarRadiationPort_OW1);
  connect(solarRad_A, Esszimmer.SolarRadiationPort_OW2);
  connect(thermOutside, Wohnzimmer.thermOutside);
  connect(WindSpeed, Wohnzimmer.WindSpeedPort);
  connect(luftwechsel.y, Wohnzimmer.AirExchangePort);
  connect(solarRad_A, Wohnzimmer.SolarRadiationPort_OW1);
  connect(solarRad_A, Wohnzimmer.SolarRadiationPort_OW2);
  connect(thermOutside, Abstellkammer.thermOutside);
  connect(WindSpeed, Abstellkammer.WindSpeedPort);
  connect(luftwechsel.y, Abstellkammer.AirExchangePort);
  connect(solarRad_B, Abstellkammer.SolarRadiationPort_OW1);
  connect(solarRad_B, Abstellkammer.SolarRadiationPort_OW2);
  connect(thermOutside, Flur1.thermOutside);
  connect(WindSpeed, Flur1.WindSpeedPort);
  connect(luftwechsel.y, Flur1.AirExchangePort);
  connect(solarRad_B, Flur1.SolarRadiationPort_OW1);
  connect(solarRad_B, Flur1.SolarRadiationPort_OW2);
  connect(thermOutside, Flur2.thermOutside);
  connect(WindSpeed, Flur2.WindSpeedPort);
  connect(luftwechsel.y, Flur2.AirExchangePort);
  connect(solarRad_B, Flur2.SolarRadiationPort_OW1);
  connect(solarRad_B, Flur2.SolarRadiationPort_OW2);
  connect(thermOutside, Elternzimmer.thermOutside);
  connect(WindSpeed, Elternzimmer.WindSpeedPort);
  connect(luftwechsel.y, Elternzimmer.AirExchangePort);
  connect(solarRad_B, Elternzimmer.SolarRadiationPort_OW1);
  connect(solarRad_B, Elternzimmer.SolarRadiationPort_OW2);
  connect(thermOutside, Kinderzimmer.thermOutside);
  connect(WindSpeed, Kinderzimmer.WindSpeedPort);
  connect(luftwechsel.y, Kinderzimmer.AirExchangePort);
  connect(solarRad_B, Kinderzimmer.SolarRadiationPort_OW1);
  connect(solarRad_B, Kinderzimmer.SolarRadiationPort_OW2);
  connect(radiator_ML_delta2.RadiativeHeat, WC_Bad.starRoom);
  connect(radiator_ML_delta3.RadiativeHeat, Esszimmer.starRoom);
  connect(radiator_ML_delta4.RadiativeHeat, Wohnzimmer.starRoom);
  connect(radiator_ML_delta8.RadiativeHeat, Elternzimmer.starRoom);
  connect(radiator_ML_delta9.RadiativeHeat, Kinderzimmer.starRoom);
  connect(radiator_ML_delta10.RadiativeHeat, Kueche.starRoom);
  connect(port_a, Steigleitung_KnotenA.port_a);
  connect(Steigleitung_KnotenA_RL.port_b, port_b);
  connect(radiator_ML_delta10.port_b, res.port_a)
    annotation (Line(points={{-70,110},{-60,110}}, color={0,127,255}));
  connect(radiator_ML_delta8.port_b, res5.port_a)
    annotation (Line(points={{-72,-242},{-64,-242}}, color={0,127,255}));
  connect(radiator_ML_delta9.port_b, res4.port_a)
    annotation (Line(points={{58,-240},{66,-240}}, color={0,127,255}));
  connect(radiator_ML_delta2.port_b, res1.port_a)
    annotation (Line(points={{-70,0},{-62,0}}, color={0,127,255}));
  connect(radiator_ML_delta3.port_b, res2.port_a)
    annotation (Line(points={{60,2},{68,2}}, color={0,127,255}));
  connect(radiator_ML_delta4.port_b, res3.port_a)
    annotation (Line(points={{184,4},{192,4}}, color={0,127,255}));
  connect(res5.port_b, KnotenB_Eltern_RL.port_a) annotation (Line(points={{-50,-242},
          {-44,-242},{-44,-260},{-242,-260},{-242,-206}}, color={0,127,255}));
  connect(res2.port_b, AbzweigEssen_Essen_RL.port_a) annotation (Line(points={{82,
          2},{92,2},{92,-22},{60,-22}}, color={0,127,255}));
  connect(res1.port_b, AbzweigBad_Bad_RL.port_a) annotation (Line(points={{-48,0},
          {-40,0},{-40,-24},{-168,-24}}, color={0,127,255}));
  connect(AbzweigEssen_AbzweigKueche_RL.port_b, AbzweigBad_AbzweigEssen_RL.port_a)
    annotation (Line(points={{-260,84},{-260,38}}, color={0,127,255}));
  connect(AbzweigBad_Bad_RL.port_b, KnotenB_AbzweigBad_RL.port_a) annotation (
      Line(points={{-188,-24},{-200,-24},{-200,8},{-260,8},{-260,0}}, color={0,127,
          255}));
  connect(AbzweigBad_AbzweigEssen_RL.port_b, KnotenB_AbzweigBad_RL.port_a)
    annotation (Line(points={{-260,18},{-260,0}}, color={0,127,255}));
  connect(AbzweigEssen_Essen_RL.port_b, AbzweigBad_AbzweigEssen_RL.port_a)
    annotation (Line(points={{40,-22},{-132,-22},{-132,56},{-260,56},{-260,38}},
        color={0,127,255}));
  connect(KnotenB_Eltern_RL.port_b, KnotenA_KnotenB_RL.port_a) annotation (Line(
        points={{-242,-186},{-242,-140},{-24,-140}}, color={0,127,255}));
  connect(KnotenB_AbzweigBad_RL.port_b, KnotenA_KnotenB_RL.port_a) annotation (
      Line(points={{-260,-20},{-260,-140},{-24,-140}}, color={0,127,255}));
  connect(KnotenA_KnotenB_RL.port_b, Steigleitung_KnotenA_RL.port_a)
    annotation (Line(points={{-4,-140},{132,-140},{132,-152},{232,-152}}, color
        ={0,127,255}));
  connect(KnotenA_Kinder_RL.port_b, Steigleitung_KnotenA_RL.port_a) annotation
    (Line(points={{-18,-160},{-36,-160},{-36,-268},{212,-268},{212,-152},{232,
          -152}},                                               color={0,127,
          255}));
  connect(res4.port_b, KnotenA_Kinder_RL.port_a) annotation (Line(points={{80,
          -240},{88,-240},{88,-264},{-28,-264},{-28,-188},{-18,-188},{-18,-180}},
        color={0,127,255}));
  connect(res3.port_b, KnotenA_Wohnzimmer_RL.port_a) annotation (Line(points={{206,4},
          {222,4},{222,-32},{130,-32},{130,-36},{132,-36}},        color={0,127,
          255}));
  connect(KnotenA_Wohnzimmer_RL.port_b, Steigleitung_KnotenA_RL.port_a)
    annotation (Line(points={{132,-56},{132,-152},{232,-152}},
                                       color={0,127,255}));
  connect(res.port_b, AbzweigKueche_Kueche_RL.port_b) annotation (Line(points={
          {-46,110},{-40,110},{-40,84},{-174,84}}, color={0,127,255}));
  connect(AbzweigKueche_Kueche_RL.port_a, AbzweigEssen_AbzweigKueche_RL.port_a)
    annotation (Line(points={{-194,84},{-204,84},{-204,112},{-260,112},{-260,
          104}}, color={0,127,255}));
  annotation (
    Icon(coordinateSystem(preserveAspectRatio=false, extent={{-100,-100},{100,100}}),
      graphics={
        Rectangle(extent={{-100,100},{100,-100}}, lineColor={0,0,0},
          fillColor={255,255,255}, fillPattern=FillPattern.Solid),
        Text(extent={{-90,20},{90,-20}}, textColor={0,0,0}, textString="Wohneinheit"),
        Text(extent={{-150,140},{150,110}}, textColor={0,0,255}, textString="%name")}),
    Diagram(coordinateSystem(preserveAspectRatio=false, extent={{-500,-500},{500,500}})),
    uses(AixLib(version="3.0.1")),
    experiment(StopTime=5184000, __Dymola_Algorithm="Dassl"));
end Wohneinheit;
