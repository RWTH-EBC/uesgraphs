within ;
model SolarFassade
  "Strahlung auf eine vertikale Fassade aus dem Wetterbus (ReaderTMY3) im Format SolarRad_in der Wohneinheit"
  parameter Modelica.Units.SI.Angle azi
    "Azimut der Fassade (Sued=0, West=+90 deg, Nord=180 deg, Ost=-90 deg)";
  parameter Modelica.Units.SI.Angle til = Modelica.Constants.pi/2
    "Neigung (90 deg = senkrechte Wand)";
  parameter Real albedo = 0.2 "Bodenreflexion";

  Modelica.Blocks.Routing.RealPassThrough HGloHor
  annotation (Placement(transformation(extent={{-20,-80},{0,-60}})));

  AixLib.BoundaryConditions.WeatherData.Bus weaBus
    annotation (Placement(transformation(extent={{-120,-20},{-80,20}}),
        iconTransformation(extent={{-110,-10},{-90,10}})));
  AixLib.Utilities.Interfaces.SolarRad_out solarRad
    annotation (Placement(transformation(extent={{90,-10},{110,10}})));

  AixLib.BoundaryConditions.SolarIrradiation.DirectTiltedSurface HDir(
    til=til, azi=azi)
    annotation (Placement(transformation(extent={{-20,20},{0,40}})));
  AixLib.BoundaryConditions.SolarIrradiation.DiffusePerez HDif(
    til=til, azi=azi)
    annotation (Placement(transformation(extent={{-20,-40},{0,-20}})));
equation
  connect(weaBus, HDir.weaBus);
  connect(weaBus, HDif.weaBus);
  connect(weaBus.HGloHor, HGloHor.u);
  solarRad.HDir   = HDir.H;
  solarRad.HDif   = HDif.H;
  solarRad.HGrd   = albedo*HGloHor.y*(1 - cos(til))/2;
  solarRad.H      = solarRad.HDir + solarRad.HDif + solarRad.HGrd;
  solarRad.incAng = HDir.inc;

  annotation (Icon(graphics={Rectangle(extent={{-100,100},{100,-100}},
        lineColor={0,0,127}, fillColor={255,255,255}, fillPattern=FillPattern.Solid),
        Text(extent={{-100,20},{100,-20}}, textString="%name")}));
end SolarFassade;
