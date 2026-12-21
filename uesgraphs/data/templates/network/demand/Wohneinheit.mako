## Template for the building apartment model

Wohneinheit demand${str(name)}(
    redeclare package Medium = Medium,
    redeclare package MediumAir = MediumAir
% for parameter_name, kv in kv_parameters.items():
    , ${parameter_name}=${"%.10g" % kv}
% endfor
    )
    annotation(Placement(transformation(
        extent={{-10,-10},{10,10}},
        rotation=0,
        origin={${str(round(x, 10))},${str(round(y, 10))}})));

<%def name="get_main_parameters()">
</%def>
<%def name="get_aux_parameters()">
kv_parameters
</%def>
<%def name="get_connector_names()">
</%def>