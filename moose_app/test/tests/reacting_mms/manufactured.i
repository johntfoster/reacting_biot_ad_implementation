# Run through validation/scripts/check_reacting_mms.py, which generates independent forcing tables.
[Mesh]
 type = GeneratedMesh
 dim = 1
 nx = 8
 elem_type = EDGE3
[]
[Variables]
 [u]
  order = SECOND
 []
 [p_E]
  order = FIRST
 []
 [M_A]
  order = FIRST
 []
 [M_B]
  order = FIRST
 []
 [tau]
  order = FIRST
 []
[]
[Functions]
 [exact_u]
  type = ParsedFunction
  expression = '.04*t+.03*sin(pi*x)'
 []
 [exact_p_E]
  type = ParsedFunction
  expression = '.03+.01*cos(pi*x)'
 []
 [exact_M_A]
  type = ParsedFunction
  expression = '1.215+.02*sin(pi*x)'
 []
 [exact_M_B]
  type = ParsedFunction
  expression = '.16+.01*cos(pi*x)'
 []
 [exact_tau]
  type = ParsedFunction
  expression = '.02*sin(pi*x)+.0008*t'
 []
 [forcing_u]
  type = PiecewiseLinear
  axis = x
  data_file = forcing_u.csv
  format = columns
 []
 [forcing_p_E]
  type = PiecewiseLinear
  axis = x
  data_file = forcing_p_E.csv
  format = columns
 []
 [forcing_M_A]
  type = PiecewiseLinear
  axis = x
  data_file = forcing_M_A.csv
  format = columns
 []
 [forcing_M_B]
  type = PiecewiseLinear
  axis = x
  data_file = forcing_M_B.csv
  format = columns
 []
[]
[ICs]
 [u]
  type = FunctionIC
  variable = u
  function = exact_u
 []
 [p_E]
  type = FunctionIC
  variable = p_E
  function = exact_p_E
 []
 [M_A]
  type = FunctionIC
  variable = M_A
  function = exact_M_A
 []
 [M_B]
  type = FunctionIC
  variable = M_B
  function = exact_M_B
 []
 [tau]
  type = FunctionIC
  variable = tau
  function = exact_tau
 []
[]
[Materials]
 [kinematics]
  type = ADReactingReferenceKinematics
  displacements = u
 []
 [state]
  type = ADReactingCoupledConstitutiveMaterial
  equivalent_pressure = p_E
  reactant_mass = M_A
  product_mass = M_B
  rho0_A = 2.7
  rho0_B = 3.2
  phi0_A = 0.45
  phi0_B = 0.05
  K_A = 10
  K_B = 30
  Ksk_A = 1.5
  Ksk_B = 0.6
  G_A = 1
  G_B = 0.2
  coupling_modulus = 50
  chemical_A = 1
  water_density0 = 1
  water_bulk_modulus = 2.2
 []
 [transport]
  type = ADReactingTransportMaterial
  equivalent_pressure = p_E
  transfer_potential = tau
  displacements = u
  permeability = 0.5
  viscosity = 1
  kinetic_coefficient = 0.2
 []
[]
[Kernels]
 [momentum]
  type = ADReferenceSolidMomentum
  variable = u
  component = 0
  first_piola_stress_name = rbc_first_piola
  current_material_force = rbt_current_volume_force
  reference_body_force = forcing_u
 []
 [water_time]
  type = ADReactingStoredMassTimeDerivative
  variable = p_E
  stored_mass = rbc_M_w
 []
 [water_flux]
  type = ADReferenceComponentFluxTerm
  variable = p_E
  reference_flux_name = rbt_reference_water_flux
 []
 [M_A_time]
  type = ADTimeDerivative
  variable = M_A
 []
 [M_B_time]
  type = ADTimeDerivative
  variable = M_B
 []
 [tau_time]
  type = ADTimeDerivative
  variable = tau
 []
 [M_A_source]
  type = ADMaterialPropertyResidual
  variable = M_A
  property = rbt_source_A
  scale = -1
 []
 [M_B_source]
  type = ADMaterialPropertyResidual
  variable = M_B
  property = rbt_source_B
  scale = -1
 []
 [p_E_source]
  type = ADMaterialPropertyResidual
  variable = p_E
  property = rbt_source_w
  scale = -1
 []
 [tau_source]
  type = ADMaterialPropertyResidual
  variable = tau
  property = rbt_gauge_source
  scale = -1
 []
 [manufactured_p_E]
  type = ADBodyForce
  variable = p_E
  function = forcing_p_E
 []
 [manufactured_M_A]
  type = ADBodyForce
  variable = M_A
  function = forcing_M_A
 []
 [manufactured_M_B]
  type = ADBodyForce
  variable = M_B
  function = forcing_M_B
 []
[]
[BCs]
 [u]
  type = ADFunctionDirichletBC
  variable = u
  function = exact_u
  boundary = 'left right'
 []
 [p_E]
  type = ADFunctionDirichletBC
  variable = p_E
  function = exact_p_E
  boundary = 'left right'
 []
[]
[Preconditioning]
 [full]
  type = SMP
  full = true
 []
[]
[Postprocessors]
 [M_A]
  execute_on = 'initial timestep_end'
  type = ElementAverageValue
  variable = M_A
 []
 [M_B]
  execute_on = 'initial timestep_end'
  type = ElementAverageValue
  variable = M_B
 []
 [p_E]
  execute_on = 'initial timestep_end'
  type = ElementAverageValue
  variable = p_E
 []
 [tau]
  execute_on = 'initial timestep_end'
  type = ElementAverageValue
  variable = tau
 []
 [u]
  execute_on = 'initial timestep_end'
  type = ElementAverageValue
  variable = u
 []
 [M_w]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_M_w
 []
 [phi_A]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_phi_A
 []
 [phi_B]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_phi_B
 []
 [phi_w]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_phi_w
 []
 [B]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_B
 []
 [Bbar_A]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_Bbar_A
 []
 [Bbar_B]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_Bbar_B
 []
 [sigma_mean]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_sigma_mean
 []
 [rate]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_rate
 []
 [G]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_G
 []
 [affinity]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_affinity
 []
 [dissipation]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_dissipation
 []
 [resistance_ratio]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_resistance_ratio
 []
 [source_A]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_source_A
 []
 [source_B]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_source_B
 []
 [source_w]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_source_w
 []
 [source_sum]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_source_sum
 []
 [rate_error]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_rate_error
 []
 [gauge_source]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = rbt_gauge_source
 []
 [J]
  execute_on = 'initial timestep_end'
  type = ADElementAverageMaterialProperty
  mat_prop = solid_reference_J
 []
 [error_u]
  type = ElementL2Error
  variable = u
  function = exact_u
 []
 [error_p_E]
  type = ElementL2Error
  variable = p_E
  function = exact_p_E
 []
 [error_M_A]
  type = ElementL2Error
  variable = M_A
  function = exact_M_A
 []
 [error_M_B]
  type = ElementL2Error
  variable = M_B
  function = exact_M_B
 []
 [error_tau]
  type = ElementL2Error
  variable = tau
  function = exact_tau
 []
[]
[Executioner]
 type = Transient
 scheme = implicit-euler
 dt = 0.02
 end_time = 0.2
 solve_type = NEWTON
 nl_abs_tol = 1e-12
 nl_rel_tol = 1e-11
 l_tol = 1e-12
 nl_max_its = 20
 petsc_options_iname = '-pc_type'
 petsc_options_value = 'lu'
[]
[Outputs]
 csv = true
 execute_on = 'initial timestep_end'
[]
