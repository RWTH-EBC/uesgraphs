## Template for AixLib SimplePipe

  AixLib.Fluid.FixedResistances.SimplePipe pipe${str(name)}(
    redeclare package Medium = Medium,
    nNodes=4,
    dh=${str(round(dh, 10))},
    withHeattransfer=true,
    length=${str(round(length, 10))},
    lambda=0.035,
    thickness=0.001,
    T_start=${str(round(T_start, 10))},
    m_flow_nominal=${str(round(m_flow_nominal, 10))},
    energyDynamics=Modelica.Fluid.Types.Dynamics.FixedInitial)
    annotation(Placement(transformation(
      extent={{-10,-10},{10,10}},
      rotation=${str(round(rotation, 10))},
      origin={${str(round(x, 10))},${str(round(y, 10))}})));

<%def name="get_main_parameters()">
    length dh m_flow_nominal T_start
</%def>
<%def name="get_aux_parameters()">
</%def>
<%def name="get_connector_names()">
</%def>