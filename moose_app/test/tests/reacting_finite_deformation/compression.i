# Finite compression of a reacting reference column; select drained or sealed water boundaries.
dt_value := 0.02
end_time := 1.5
kr := 0.2
[Mesh]
 type = GeneratedMesh
 dim = 1
 nx = 16
 elem_type = EDGE3
[]
[Variables]
 [u]
  order = SECOND
 []
 [p_E]
  order = FIRST
  initial_condition = 0
 []
 [M_A]
  order = FIRST
  initial_condition = 1.215
 []
 [M_B]
  order = FIRST
  initial_condition = 0.16
 []
 [tau]
  order = FIRST
 []
[]
[Functions]
 [compression]
  type = PiecewiseLinear
  x = '0 0.5 1.5'
  y = '0 -0.15 -0.15'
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
  permeability = 0.2
  viscosity = 1
  kinetic_coefficient = ${kr}
 []
[]
[Kernels]
 [momentum]
  type = ADReferenceSolidMomentum
  variable = u
  component = 0
  first_piola_stress_name = rbc_first_piola
  current_material_force = rbt_current_volume_force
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
[]
[BCs]
 [fixed_left]
  type = ADDirichletBC
  variable = u
  boundary = left
  value = 0
 []
 [compressed_right]
  type = ADFunctionDirichletBC
  variable = u
  boundary = right
  function = compression
  # Enforce the displacement in the Newton system. Presetting only the end
  # node creates an inadmissible local strain before the interior can respond.
  preset = false
 []
 [drained]
  type = ADDirichletBC
  variable = p_E
  boundary = 'left right'
  value = 0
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
 [flux_left]
  execute_on = 'initial timestep_end'
  type = ADSideAverageMaterialProperty
  property = rbt_flux_0
  boundary = left
 []
 [flux_right]
  execute_on = 'initial timestep_end'
  type = ADSideAverageMaterialProperty
  property = rbt_flux_0
  boundary = right
 []
 [minimum_water_fraction]
  execute_on = 'initial timestep_end'
  type = ADElementExtremeMaterialProperty
  mat_prop = rbc_phi_w
  value_type = min
 []
 [minimum_dissipation]
  execute_on = 'initial timestep_end'
  type = ADElementExtremeMaterialProperty
  mat_prop = rbt_dissipation
  value_type = min
 []
 [minimum_resistance]
  execute_on = 'initial timestep_end'
  type = ADElementExtremeMaterialProperty
  mat_prop = rbt_resistance_ratio
  value_type = min
 []
 [minimum_J]
  execute_on = 'initial timestep_end'
  type = ADElementExtremeMaterialProperty
  mat_prop = solid_reference_J
  value_type = min
 []
 [maximum_pressure]
  execute_on = 'initial timestep_end'
  type = ElementExtremeValue
  variable = p_E
  value_type = max
 []
 [minimum_pressure]
  execute_on = 'initial timestep_end'
  type = ElementExtremeValue
  variable = p_E
  value_type = min
 []
 [end_displacement]
  execute_on = 'initial timestep_end'
  type = PointValue
  variable = u
  point = '1 0 0'
 []
[]
[Executioner]
 type = Transient
 scheme = implicit-euler
 dt = ${dt_value}
 end_time = ${end_time}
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
