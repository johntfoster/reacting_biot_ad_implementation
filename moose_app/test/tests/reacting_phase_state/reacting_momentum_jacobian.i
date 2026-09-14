# Outer AD Jacobian verification of the new coupled material path: the
# aggregate frozen-reaction coefficient B (ADReactingBiotTangentMaterial on top
# of ADReactingPhaseStateMaterial) feeds ADReferenceSolidStressMaterial and the
# solid momentum residual.  B depends on J (through the packing closure), on
# p_E, and on the reacted masses M_A, M_B (through the volume-fraction weights),
# so the momentum Jacobian exercises the full outer AD chain of the frozen
# tangent material with respect to every primary field.  Toy units mirror the
# inherited implicit-jacobian deck.

[Mesh]
  type = GeneratedMesh
  dim = 1
  xmin = 0
  xmax = 1
  nx = 2
  elem_type = EDGE3
[]

[Variables]
  [ux]
    family = LAGRANGE
    order = SECOND
  []
  [p_E]
    family = LAGRANGE
    order = FIRST
  []
  [M_A]
    family = LAGRANGE
    order = FIRST
  []
  [M_B]
    family = LAGRANGE
    order = FIRST
  []
[]

[Functions]
  [ux_ic]
    type = ParsedFunction
    expression = '0.02*x*(1-x)'
  []
  [p_ic]
    type = ParsedFunction
    expression = '0.3'
  []
  [m_a_ic]
    type = ParsedFunction
    expression = '0.48'
  []
  [m_b_ic]
    type = ParsedFunction
    expression = '0.06'
  []
[]

[ICs]
  [ux]
    type = FunctionIC
    variable = ux
    function = ux_ic
  []
  [p_E]
    type = FunctionIC
    variable = p_E
    function = p_ic
  []
  [M_A]
    type = FunctionIC
    variable = M_A
    function = m_a_ic
  []
  [M_B]
    type = FunctionIC
    variable = M_B
    function = m_b_ic
  []
[]

[BCs]
  [ux_fixed]
    type = DirichletBC
    variable = ux
    boundary = 'left right'
    value = 0
  []
  [p_pin]
    type = DirichletBC
    variable = p_E
    boundary = 'left right'
    value = 0.3
  []
  [m_a_pin]
    type = DirichletBC
    variable = M_A
    boundary = 'left right'
    value = 0.48
  []
  [m_b_pin]
    type = DirichletBC
    variable = M_B
    boundary = 'left right'
    value = 0.06
  []
[]

[Materials]
  [solid_kinematics]
    type = ADSolidReferenceKinematics
    displacements = ux
  []
  [double_prime_skeleton]
    type = ADVolumetricBarotropicSkeletonStressMaterial
    equivalent_pressure = p_E
    shear_modulus = 0.3
    skeleton_bulk_modulus = 0.5
    mineral_bulk_modulus = 2
    reference_solid_volume_fraction = 0.5
  []
  [phase_state]
    type = ADReactingPhaseStateMaterial
    equivalent_pressure = p_E
    reactant_mass = M_A
    product_mass = M_B
    reactant_reference_intrinsic_density = 1
    reactant_reference_volume_fraction = 0.45
    reactant_intrinsic_bulk_modulus = 2
    reactant_skeleton_coupling_modulus = 0.5
    product_reference_intrinsic_density = 1
    product_reference_volume_fraction = 0.05
    product_intrinsic_bulk_modulus = 30
    product_skeleton_coupling_modulus = 0.4
  []
  [frozen_tangent]
    type = ADReactingBiotTangentMaterial
    reactant_reference_intrinsic_density = 1
    product_reference_intrinsic_density = 1
  []
  [total_stress]
    type = ADReferenceSolidStressMaterial
    equivalent_pressure = p_E
    biot_coefficient_name = reacting_aggregate_biot_coefficient
  []
[]

[Kernels]
  [solid_momentum]
    type = ADReferenceSolidMomentum
    variable = ux
    component = 0
  []
  [p_diffusion]
    type = Diffusion
    variable = p_E
  []
  [M_A_diffusion]
    type = Diffusion
    variable = M_A
  []
  [M_B_diffusion]
    type = Diffusion
    variable = M_B
  []
[]

[Executioner]
  type = Steady
  solve_type = NEWTON
  nl_abs_tol = 1e-10
  nl_rel_tol = 1e-10
  nl_max_its = 20
[]

[Outputs]
  console = false
[]
