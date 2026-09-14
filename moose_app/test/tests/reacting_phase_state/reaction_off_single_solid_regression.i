# Exact reaction-off / single-solid regression.
#
# Product phase B is declared inactive (M_B = 0, phi_B0 = 0).  Phase A is
# configured with the same normalized constitutive data as the inherited
# nonreacting elastic mineral path (phi_A0 = 0.9, rho_bar_A0 = 1, K_A = 2.5e9,
# and the same skeleton-coupling pressure q(J) = -K_sk ln(J)/(phi_A0 J) with
# K_sk = 1e9) and M_A = phi_A0 rho_A0 (virgin reference mass).  On that data the
# reacting aggregate coefficient B = 1 - phi_A (1 - Bbar_A) reduces exactly to
# the inherited single-solid production coefficient
# B = 1 - phi_0 dJbar/dJ: the reacting frozen tangent must equal both the
# ADConstrainedSkeletonBiotMaterial production coefficient and the elastic
# closed-form oracle of the inherited path to machine precision at every state.
#
# Single element, uniform isotropic stretch (Fhat = I), uniform p_E; scalar
# fields solved with dummy diffusion + Dirichlet conditions.

stretch := 0.97
pressure_value := 1e7

reactant_density0 := 1
reactant_phi0 := 0.9
reactant_K := 2.5e9
reactant_Ksk := 1e9

[Mesh]
  type = GeneratedMesh
  dim = 2
  xmin = 0
  xmax = 1
  ymin = 0
  ymax = 0.1
  nx = 1
  ny = 1
  elem_type = QUAD9
[]

[Variables]
  [p_E]
    family = LAGRANGE
    order = FIRST
  []
  [r]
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

[Kernels]
  [p_diffusion]
    type = Diffusion
    variable = p_E
  []
  [r_diffusion]
    type = Diffusion
    variable = r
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

[BCs]
  [p_value]
    type = DirichletBC
    variable = p_E
    boundary = 'left right bottom top'
    value = ${pressure_value}
  []
  [r_value]
    type = DirichletBC
    variable = r
    boundary = 'left right bottom top'
    value = 1
  []
  [M_A_value]
    type = DirichletBC
    variable = M_A
    boundary = 'left right bottom top'
    value = ${reactant_phi0}
  []
  [M_B_value]
    type = DirichletBC
    variable = M_B
    boundary = 'left right bottom top'
    value = 0
  []
[]

[Materials]
  [const_f]
    type = ADConstantDeformationGradientMaterial
    transverse_stretch = ${stretch}
    axial_stretch = ${stretch}
    out_of_plane_stretch = ${stretch}
  []
  [jdot_zero]
    type = ADGenericConstantMaterial
    prop_names = solid_reference_J_dot
    prop_values = 0
  []
  # --- inherited nonreacting single-solid path ---
  [solid_spatial_mass]
    type = ADBinarySolidSpatialMassMaterial
    solid_spatial_mass_ratio = r
  []
  [double_prime]
    type = ADVolumetricBarotropicSkeletonStressMaterial
    equivalent_pressure = p_E
    shear_modulus = 0.75e9
    skeleton_bulk_modulus = 1e9
    mineral_bulk_modulus = 2.5e9
    reference_solid_volume_fraction = ${reactant_phi0}
  []
  [local_elastic]
    type = ADLocalElasticMineralBiotMaterial
    pressure = p_E
    solid_spatial_mass_ratio = r
    mineral_bulk_modulus = ${reactant_K}
    reference_solid_volume_fraction = ${reactant_phi0}
    biot_coefficient_name = elastic_biot_closed_form
    intrinsic_specific_volume_jacobian_tangent_name = elastic_specific_volume_jacobian_tangent
  []
  [solid_reference_accumulation_for_biot]
    type = ADParsedMaterial
    material_property_names = solid_component_reference_accumulation
    property_name = solid_reference_accumulation_for_biot
    constant_names = phi0
    constant_expressions = ${reactant_phi0}
    expression = 'phi0*solid_component_reference_accumulation'
  []
  [implicit_state_selectors]
    type = ADGenericConstantMaterial
    prop_names = 'implicit_state_zero implicit_state_one'
    prop_values = '0 1'
  []
  [constrained_biot_state]
    type = ADConstrainedSkeletonBiotMaterial
    constraint_residual_names = 'solid_local_material_mass_constraint solid_mineral_eos_constraint'
    implicit_state_symbols = 'solid_intrinsic_density_ratio solid_volume_fraction'
    constraint_residual_scales = '1 1'
    aggregate_solid_volume_fraction_name = solid_volume_fraction
    skeleton_component_reference_accumulation_names = solid_reference_accumulation_for_biot
    constraint_jacobian_derivative_names = 'solid_local_material_mass_d_jacobian solid_mineral_eos_d_jacobian'
    constraint_state_derivative_names = 'solid_local_material_mass_d_intrinsic_density_ratio solid_local_material_mass_d_volume_fraction solid_mineral_eos_d_intrinsic_density_ratio solid_mineral_eos_d_volume_fraction'
    volume_fraction_state_derivative_names = 'implicit_state_zero implicit_state_one'
    reference_specific_volume = '${fparse 1/reactant_phi0}'
    intrinsic_specific_volume_name = solid_intrinsic_specific_volume_from_constraints
    intrinsic_skeleton_density_name = solid_intrinsic_density_from_constraints
    constraint_norm_name = solid_biot_constraint_norm
  []
  # --- reacting two-solid path with the product phase inactive ---
  [phase_state]
    type = ADReactingPhaseStateMaterial
    equivalent_pressure = p_E
    reactant_mass = M_A
    product_mass = M_B
    reactant_reference_intrinsic_density = ${reactant_density0}
    reactant_reference_volume_fraction = ${reactant_phi0}
    reactant_intrinsic_bulk_modulus = ${reactant_K}
    reactant_skeleton_coupling_modulus = ${reactant_Ksk}
    product_reference_intrinsic_density = 1
    product_reference_volume_fraction = 0
    product_intrinsic_bulk_modulus = ${reactant_K}
    product_skeleton_coupling_modulus = 0
  []
  [frozen_tangent]
    type = ADReactingBiotTangentMaterial
    reactant_reference_intrinsic_density = ${reactant_density0}
    product_reference_intrinsic_density = 1
  []
[]

[Postprocessors]
  [J_value]
    type = ADElementAverageMaterialProperty
    mat_prop = solid_reference_J
  []
  [baseline_production_biot]
    type = ADElementAverageMaterialProperty
    mat_prop = solid_biot_coefficient
  []
  [baseline_oracle_biot]
    type = ADElementAverageMaterialProperty
    mat_prop = elastic_biot_closed_form
  []
  [reacting_aggregate_biot]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_aggregate_biot_coefficient
  []
  [reacting_phase_A_biot]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_phase_biot_coefficient
  []
  [reacting_phase_B_biot]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_product_phase_biot_coefficient
  []
  [reacting_phi_A]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_volume_fraction
  []
  [reacting_phi_B]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_product_volume_fraction
  []
  [baseline_phi]
    type = ADElementAverageMaterialProperty
    mat_prop = solid_volume_fraction
  []
  [reacting_phase_A_constraint_norm]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_constraint_norm
  []
[]

[Executioner]
  type = Steady
  solve_type = NEWTON
  petsc_options_iname = '-pc_type -pc_hypre_type'
  petsc_options_value = 'hypre boomeramg'
[]

[Outputs]
  csv = true
  execute_on = timestep_end
[]
