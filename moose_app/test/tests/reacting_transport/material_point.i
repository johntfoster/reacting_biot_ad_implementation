# Isolated transport closure with prescribed material-point thermodynamic inputs.
pgrad_x := 0.1
pgrad_y := -0.08
tgrad_x := 0.2
tgrad_y := 0.3
kr := 1
velocity := '0.1 -0.05 0.04'
gravity := '0.01 0.02 -0.03'
acceleration := '0.005 0 -0.01'
mu_A := 1
mu_B := 0.1
mu_w := 0.02
product_fraction := 0.1
[Mesh]
 type = GeneratedMesh
 dim = 2
 nx = 1
 ny = 1
 elem_type = QUAD9
[]
[Variables]
 [p]
  order = FIRST
 []
 [tau]
  order = FIRST
 []
[]
[Functions]
 [p_exact]
  type = ParsedFunction
  expression = '${pgrad_x}*x+${pgrad_y}*y'
 []
 [tau_exact]
  type = ParsedFunction
  expression = '${tgrad_x}*x+${tgrad_y}*y'
 []
[]
[ICs]
 [p]
  type = FunctionIC
  variable = p
  function = p_exact
 []
 [tau]
  type = FunctionIC
  variable = tau
  function = tau_exact
 []
[]
[Kernels]
 [p]
  type = ADDiffusion
  variable = p
 []
 [tau]
  type = ADDiffusion
  variable = tau
 []
[]
[BCs]
 [p]
  type = ADFunctionDirichletBC
  variable = p
  boundary = 'left right bottom top'
  function = p_exact
 []
 [tau]
  type = ADFunctionDirichletBC
  variable = tau
  boundary = 'left right bottom top'
  function = tau_exact
 []
[]
[Materials]
 [F]
  type = ADConstantDeformationGradientMaterial
  transverse_stretch = 1.2
  axial_stretch = 0.9
  out_of_plane_stretch = 1.1
 []
 [fixture]
  type = ADGenericConstantMaterial
  prop_names = 'rbc_phi_w rbc_phi_B rbc_rho_w rbc_total_density rbc_mu_A rbc_mu_B rbc_mu_w rbc_psi_A rbc_psi_B rbc_psi_w'
  prop_values = '0.5 ${product_fraction} 1 2 ${mu_A} ${mu_B} ${mu_w} 0.05 0.03 0.01'
 []
 [transport]
  type = ADReactingTransportMaterial
  equivalent_pressure = p
  transfer_potential = tau
  kinetic_coefficient = ${kr}
  permeability = 1
  viscosity = 1
  prescribed_skeleton_velocity = ${velocity}
  gravity = ${gravity}
  water_acceleration = ${acceleration}
 []
[]
[Postprocessors]
 [rate]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_rate
 []
 [G]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_G
 []
 [affinity]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_affinity
 []
 [dissipation]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_dissipation
 []
 [resistance]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_resistance
 []
 [resistance_ratio]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_resistance_ratio
 []
 [rate_error]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_rate_error
 []
 [rate_derivative]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_rate_derivative
 []
 [gauge_source]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_gauge_source
 []
 [water_tau_rate]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_water_tau_rate
 []
 [source_sum]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_source_sum
 []
 [source_A]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_source_A
 []
 [ell_A]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_ell_A
 []
 [source_B]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_source_B
 []
 [ell_B]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_ell_B
 []
 [source_w]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_source_w
 []
 [ell_w]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_ell_w
 []
 [flux_0]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_flux_0
 []
 [relative_velocity_0]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_relative_velocity_0
 []
 [momentum_0]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_momentum_0
 []
 [flux_1]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_flux_1
 []
 [relative_velocity_1]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_relative_velocity_1
 []
 [momentum_1]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_momentum_1
 []
 [flux_2]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_flux_2
 []
 [relative_velocity_2]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_relative_velocity_2
 []
 [momentum_2]
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_momentum_2
 []
[]
[Executioner]
 type = Steady
 solve_type = NEWTON
[]
[Outputs]
 csv = true
 execute_on = timestep_end
[]
