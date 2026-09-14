# Jacobian probe of the coupled energy, momentum, storage, and chemical potentials.
# Algebraic scalar probes test derivatives; this deck is not a transport solution.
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
    expression = '0.03'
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
    value = 0.03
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
  [state]
    type = ADReactingCoupledConstitutiveMaterial
    equivalent_pressure = p_E
    reactant_mass = M_A
    product_mass = M_B
    rho0_A = 1
    rho0_B = 1
    phi0_A = 0.45
    phi0_B = 0.05
    K_A = 10
    K_B = 30
    Ksk_A = 1.5
    Ksk_B = 0.6
    G_A = 1
    G_B = 0.2
    chemical_A = 0.1
    coupling_modulus = 50
    water_density0 = 1
    water_bulk_modulus = 2.2
  []

[]

[Kernels]
  [solid_momentum]
    type = ADReferenceSolidMomentum
    variable = ux
    component = 0
    first_piola_stress_name = rbc_first_piola
  []
  [p_diffusion]
    type = ADMaterialPropertyResidual
    variable = p_E
    property = rbc_M_w
  []
  [M_A_diffusion]
    type = ADMaterialPropertyResidual
    variable = M_A
    property = rbc_mu_A
  []
  [M_B_diffusion]
    type = ADMaterialPropertyResidual
    variable = M_B
    property = rbc_mu_B
  []
[]

[Preconditioning]
 [full]
  type = SMP
  full = true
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
