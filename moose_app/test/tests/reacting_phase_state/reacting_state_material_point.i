# Material-point verification deck for the reacting two-solid (A+B+w)
# phase-state and frozen-reaction Biot tangent materials.
#
# One QUAD9 element at a uniform isotropic stretch F = s I (so J = s^3 and the
# isochoric part Fhat = F J^{-1/3} = I is exactly fixed), uniform compression-
# positive equivalent pressure p_E, and uniform reference masses M_A, M_B.
# The scalar fields are solved with dummy diffusion + Dirichlet conditions;
# all constitutive outputs are material properties sampled by AD postprocessors.
#
# Command-line overrides (used by validation/scripts/check_reacting_state_material.py):
#   stretch pressure_value M_A_value M_B_value
#   reactant_intrinsic_bulk_modulus_value product_intrinsic_bulk_modulus_value

stretch := 0.95
pressure_value := 2e6
M_A_value := 1215
M_B_value := 160

reactant_density0 := 2700
reactant_phi0 := 0.45
reactant_K := 1e10
reactant_Ksk := 1.5e9
product_density0 := 3200
product_phi0 := 0.05
product_K := 3e10
product_Ksk := 6e8
water_density0 := 1000
water_K := 2.2e9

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
  [M_A_value]
    type = DirichletBC
    variable = M_A
    boundary = 'left right bottom top'
    value = ${M_A_value}
  []
  [M_B_value]
    type = DirichletBC
    variable = M_B
    boundary = 'left right bottom top'
    value = ${M_B_value}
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
  [phase_state]
    type = ADReactingPhaseStateMaterial
    equivalent_pressure = p_E
    reactant_mass = M_A
    product_mass = M_B
    reactant_reference_intrinsic_density = ${reactant_density0}
    reactant_reference_volume_fraction = ${reactant_phi0}
    reactant_intrinsic_bulk_modulus = ${reactant_K}
    reactant_skeleton_coupling_modulus = ${reactant_Ksk}
    product_reference_intrinsic_density = ${product_density0}
    product_reference_volume_fraction = ${product_phi0}
    product_intrinsic_bulk_modulus = ${product_K}
    product_skeleton_coupling_modulus = ${product_Ksk}
    water_reference_density = ${water_density0}
    water_bulk_modulus = ${water_K}
  []
  [frozen_tangent]
    type = ADReactingBiotTangentMaterial
    reactant_reference_intrinsic_density = ${reactant_density0}
    product_reference_intrinsic_density = ${product_density0}
  []






  [aggregate_rollup_error]
    type = ADParsedMaterial
    material_property_names = 'reacting_aggregate_biot_coefficient reacting_reactant_volume_fraction reacting_product_volume_fraction reacting_reactant_phase_biot_coefficient reacting_product_phase_biot_coefficient'
    property_name = reacting_aggregate_rollup_error
    expression = 'reacting_aggregate_biot_coefficient-(1-reacting_reactant_volume_fraction*(1-reacting_reactant_phase_biot_coefficient)-reacting_product_volume_fraction*(1-reacting_product_phase_biot_coefficient))'
  []
[]

[Postprocessors]
  [J_value]
    type = ADElementAverageMaterialProperty
    mat_prop = solid_reference_J
  []
  [reactant_Jbar]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_intrinsic_jacobian
  []
  [reactant_density_ratio]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_intrinsic_density_ratio
  []
  [reactant_intrinsic_density]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_intrinsic_density
  []
  [reactant_specific_volume]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_intrinsic_specific_volume
  []
  [reactant_volume_fraction]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_volume_fraction
  []
  [reactant_distension]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_distension
  []
  [reactant_distension_rate]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_distension_rate
  []
  [reactant_accumulation]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_reference_mass_accumulation
  []
  [product_Jbar]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_product_intrinsic_jacobian
  []
  [product_density_ratio]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_product_intrinsic_density_ratio
  []
  [product_intrinsic_density]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_product_intrinsic_density
  []
  [product_specific_volume]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_product_intrinsic_specific_volume
  []
  [product_volume_fraction]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_product_volume_fraction
  []
  [product_distension]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_product_distension
  []
  [product_distension_rate]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_product_distension_rate
  []
  [product_accumulation]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_product_reference_mass_accumulation
  []
  [water_volume_fraction]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_water_volume_fraction
  []
  [water_intrinsic_density]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_water_intrinsic_density
  []
  [water_reference_storage]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_water_reference_storage
  []
  [phase_admissibility]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_phase_admissibility
  []
  [reactant_constraint_norm]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_constraint_norm
  []
  [product_constraint_norm]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_product_constraint_norm
  []
  [reactant_Jbar_tangent]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_frozen_jacobian_tangent
  []
  [reactant_phi_tangent]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_frozen_volume_fraction_tangent
  []
  [reactant_vbar_tangent]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_frozen_specific_volume_tangent
  []
  [reactant_phase_biot]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_reactant_phase_biot_coefficient
  []
  [product_Jbar_tangent]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_product_frozen_jacobian_tangent
  []
  [product_phi_tangent]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_product_frozen_volume_fraction_tangent
  []
  [product_vbar_tangent]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_product_frozen_specific_volume_tangent
  []
  [product_phase_biot]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_product_phase_biot_coefficient
  []
  [aggregate_biot]
    type = ADElementAverageMaterialProperty
    mat_prop = reacting_aggregate_biot_coefficient
  []
  [reactant_residual_l2]
    type = ADMaterialScalarL2Error
    property = reacting_reactant_mass_allocation_residual
    function = zero
  []
  [product_residual_l2]
    type = ADMaterialScalarL2Error
    property = reacting_product_mass_allocation_residual
    function = zero
  []
  [reactant_eos_residual_l2]
    type = ADMaterialScalarL2Error
    property = reacting_reactant_intrinsic_eos_residual
    function = zero
  []
  [product_eos_residual_l2]
    type = ADMaterialScalarL2Error
    property = reacting_product_intrinsic_eos_residual
    function = zero
  []
  [aggregate_rollup_error_l2]
    type = ADMaterialScalarL2Error
    property = reacting_aggregate_rollup_error
    function = zero
  []
[]

[Functions]
  [zero]
    type = ParsedFunction
    expression = '0'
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
