# Coupled common-energy material point. Physical quantities use consistent SI units.
sx := 1.02
sy := 0.97
sz := 1.01
p_value := 2e6
ma_value := 1215
mb_value := 160
rotation := 0
coupling := 5e10

[Mesh]
 type = GeneratedMesh
 dim = 2
 nx = 1
 ny = 1
 elem_type = QUAD9
[]
[Variables]
 [p_E]
  order = FIRST
  initial_condition = ${p_value}
 []
 [M_A]
  order = FIRST
  initial_condition = ${ma_value}
 []
 [M_B]
  order = FIRST
  initial_condition = ${mb_value}
 []
[]
[Kernels]
 [p_E]
  type = ADDiffusion
  variable = p_E
 []
 [M_A]
  type = ADDiffusion
  variable = M_A
 []
 [M_B]
  type = ADDiffusion
  variable = M_B
 []
[]
[BCs]
 [p_E]
  type = ADDirichletBC
  variable = p_E
  boundary = 'left right bottom top'
  value = ${p_value}
 []
 [M_A]
  type = ADDirichletBC
  variable = M_A
  boundary = 'left right bottom top'
  value = ${ma_value}
 []
 [M_B]
  type = ADDirichletBC
  variable = M_B
  boundary = 'left right bottom top'
  value = ${mb_value}
 []
[]
[Materials]
 [kinematics]
  type = ADConstantDeformationGradientMaterial
  transverse_stretch = ${sx}
  axial_stretch = ${sy}
  out_of_plane_stretch = ${sz}
  rotation_angle = ${rotation}
 []
 [state]
  type = ADReactingCoupledConstitutiveMaterial
  equivalent_pressure = p_E
  reactant_mass = M_A
  product_mass = M_B
  rho0_A = 2700
  rho0_B = 3200
  phi0_A = 0.45
  phi0_B = 0.05
  K_A = 1e10
  K_B = 3e10
  Ksk_A = 1.5e9
  Ksk_B = 6e8
  G_A = 1e9
  G_B = 2e8
  chemical_A = 1000
  coupling_modulus = ${coupling}
  water_density0 = 1000
  water_bulk_modulus = 2.2e9
 []
[]
[Postprocessors]
 [J]
  type = ADElementAverageMaterialProperty
  mat_prop = solid_reference_J
 []
 [B]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_B
 []
 [phi_w]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_phi_w
 []
 [rho_w]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_rho_w
 []
 [M_w]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_M_w
 []
 [V_w]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_V_w
 []
 [mu_w]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_mu_w
 []
 [psi_w]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_psi_w
 []
 [energy]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_energy
 []
 [solid_energy]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_solid_energy
 []
 [sigma_mean]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_sigma_mean
 []
 [K_AA]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_K_AA
 []
 [K_AB]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_K_AB
 []
 [K_BB]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_K_BB
 []
 [hessian_determinant]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_hessian_determinant
 []
 [M_w_J]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_M_w_J
 []
 [M_w_p]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_M_w_p
 []
 [allocation_error]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_allocation_error
 []
 [z_A]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_z_A
 []
 [Jbar_A]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_Jbar_A
 []
 [rho_A]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_rho_A
 []
 [vbar_A]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_vbar_A
 []
 [phi_A]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_phi_A
 []
 [a_A]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_a_A
 []
 [Bbar_A]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_Bbar_A
 []
 [z_J_A]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_z_J_A
 []
 [z_p_A]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_z_p_A
 []
 [mu_A]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_mu_A
 []
 [psi_A]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_psi_A
 []
 [residual_A]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_residual_A
 []
 [z_B]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_z_B
 []
 [Jbar_B]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_Jbar_B
 []
 [rho_B]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_rho_B
 []
 [vbar_B]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_vbar_B
 []
 [phi_B]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_phi_B
 []
 [a_B]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_a_B
 []
 [Bbar_B]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_Bbar_B
 []
 [z_J_B]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_z_J_B
 []
 [z_p_B]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_z_p_B
 []
 [mu_B]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_mu_B
 []
 [psi_B]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_psi_B
 []
 [residual_B]
  type = ADElementAverageMaterialProperty
  mat_prop = rbc_residual_B
 []
 [first_piola_00]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_first_piola
  index_i = 0
  index_j = 0
  use_displaced_mesh = false
 []
 [first_piola_01]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_first_piola
  index_i = 0
  index_j = 1
  use_displaced_mesh = false
 []
 [first_piola_02]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_first_piola
  index_i = 0
  index_j = 2
  use_displaced_mesh = false
 []
 [first_piola_10]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_first_piola
  index_i = 1
  index_j = 0
  use_displaced_mesh = false
 []
 [first_piola_11]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_first_piola
  index_i = 1
  index_j = 1
  use_displaced_mesh = false
 []
 [first_piola_12]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_first_piola
  index_i = 1
  index_j = 2
  use_displaced_mesh = false
 []
 [first_piola_20]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_first_piola
  index_i = 2
  index_j = 0
  use_displaced_mesh = false
 []
 [first_piola_21]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_first_piola
  index_i = 2
  index_j = 1
  use_displaced_mesh = false
 []
 [first_piola_22]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_first_piola
  index_i = 2
  index_j = 2
  use_displaced_mesh = false
 []
 [double_prime_first_piola_00]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_double_prime_first_piola
  index_i = 0
  index_j = 0
  use_displaced_mesh = false
 []
 [double_prime_first_piola_01]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_double_prime_first_piola
  index_i = 0
  index_j = 1
  use_displaced_mesh = false
 []
 [double_prime_first_piola_02]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_double_prime_first_piola
  index_i = 0
  index_j = 2
  use_displaced_mesh = false
 []
 [double_prime_first_piola_10]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_double_prime_first_piola
  index_i = 1
  index_j = 0
  use_displaced_mesh = false
 []
 [double_prime_first_piola_11]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_double_prime_first_piola
  index_i = 1
  index_j = 1
  use_displaced_mesh = false
 []
 [double_prime_first_piola_12]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_double_prime_first_piola
  index_i = 1
  index_j = 2
  use_displaced_mesh = false
 []
 [double_prime_first_piola_20]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_double_prime_first_piola
  index_i = 2
  index_j = 0
  use_displaced_mesh = false
 []
 [double_prime_first_piola_21]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_double_prime_first_piola
  index_i = 2
  index_j = 1
  use_displaced_mesh = false
 []
 [double_prime_first_piola_22]
  type = ADMaterialTensorAverage
  rank_two_tensor = rbc_double_prime_first_piola
  index_i = 2
  index_j = 2
  use_displaced_mesh = false
 []
[]
[Executioner]
 type = Steady
 solve_type = NEWTON
[]
[Outputs]
 csv = true
 execute_on = 'initial timestep_end'
[]
