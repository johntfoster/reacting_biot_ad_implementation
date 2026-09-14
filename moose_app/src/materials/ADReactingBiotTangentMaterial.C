#include "ADReactingBiotTangentMaterial.h"

#include "metaphysicl/raw_type.h"

#include <algorithm>
#include <cmath>

registerMooseObject("MulticomponentReactiveFlowApp", ADReactingBiotTangentMaterial);

InputParameters
ADReactingBiotTangentMaterial::validParams()
{
  InputParameters params = Material::validParams();
  params.addClassDescription(
      "Frozen-reaction per-phase and aggregate nonlinear-Biot tangent.  For each phase s the "
      "local system R_s = {R1_s, R2_s} of ADReactingPhaseStateMaterial is differentiated "
      "implicitly at fixed p_E, M_A, M_B, isochoric F-hat, and declared chemical/mechanical "
      "history: y_J = -R_y^{-1} R_J with the AD partials published by the phase-state "
      "provider.  Reports dJbar_s/dJ, dphi_s/dJ, dvbar_s/dJ, the phase coefficient "
      "Bbar_s = 1 - a_s dJbar_s/dJ, and the aggregate coefficient "
      "B = 1 - phi_A(1 - Bbar_A) - phi_B(1 - Bbar_B) as AD material properties.  The local "
      "mechanical allocation responds; reacted masses and chemical state do not.  This is "
      "a phase-decoupled provisional packing/EOS specialization of the first executable "
      "gate: each phase equilibrates independently under the common J and p_E (coupling "
      "only through saturation and the shared deformation), no common-skeleton free energy "
      "is claimed, and reaction changes the aggregate coefficient only through the "
      "volume-fraction weights phi_s.");
  params.addRangeCheckedParam<Real>("pivot_tolerance",
                                    1e-12,
                                    "pivot_tolerance>0",
                                    "Raw-value pivot tolerance for the local dense implicit "
                                    "tangent solve.");
  params.addRangeCheckedParam<Real>(
      "biot_bounds_tolerance",
      1e-8,
      "biot_bounds_tolerance>=0",
      "Tolerance on the phase and aggregate Biot-coefficient admissibility checks.  The "
      "phase coefficient Bbar_s = 1 - a_s dJbar_s/dJ is the fixed-pressure allocation "
      "sensitivity d ln a_s/d ln J (reactive_biot_coefficient_theory "
      "eq:phase_biot_allocation_sensitivity); its fixed-allocation and intrinsically "
      "incompressible endpoints are 0 and 1, so Bbar_s outside [0,1] means the true-solid "
      "specific volume absorbs more than the entire common volumetric perturbation and the "
      "local allocation problem is not a physical split.  With "
      "enforce_biot_admissibility = true (the project default) such states raise a hard "
      "error; setting it false is exploratory only and is not an endorsed constitutive "
      "regime.");
  params.addParam<bool>("enforce_biot_admissibility",
                        true,
                        "Enforce 0 <= Bbar_A, Bbar_B, B <= 1 with a hard error (project "
                        "default).  Disabling the guard is for exploratory runs only; the "
                        "admissibility diagnostic property is always reported.");
  params.addParam<MaterialPropertyName>("biot_admissibility_name",
                                        "reacting_biot_admissibility",
                                        "Admissibility diagnostic: 1 when every phase "
                                        "coefficient and the aggregate lie in [0,1] within "
                                        "the declared tolerance, 0 otherwise (with the guard "
                                        "disabled).");

  const auto add_phase_params = [&params](const std::string & prefix) {
    params.addRequiredRangeCheckedParam<Real>(prefix + "_reference_intrinsic_density",
                                              prefix + "_reference_intrinsic_density>0",
                                              "Reference intrinsic density rho_bar_s0 used to "
                                              "convert dJbar_s/dJ into dvbar_s/dJ.");
    params.addParam<MaterialPropertyName>(prefix + "_mass_residual_name",
                                          prefix == "reactant"
                                              ? "reacting_reactant_mass_allocation_residual"
                                              : "reacting_product_mass_allocation_residual",
                                          "Local mass-allocation residual R1_s.");
    params.addParam<MaterialPropertyName>(
        prefix + "_eos_residual_name",
        prefix == "reactant" ? "reacting_reactant_intrinsic_eos_residual"
                             : "reacting_product_intrinsic_eos_residual",
        "Local intrinsic-EOS residual R2_s.");
    params.addParam<MaterialPropertyName>(
        prefix + "_mass_d_jacobian_name",
        prefix == "reactant" ? "reacting_reactant_mass_allocation_d_jacobian"
                             : "reacting_product_mass_allocation_d_jacobian",
        "Partial dR1_s/dJ at fixed local state.");
    params.addParam<MaterialPropertyName>(
        prefix + "_mass_d_intrinsic_jacobian_name",
        prefix == "reactant" ? "reacting_reactant_mass_allocation_d_intrinsic_jacobian"
                             : "reacting_product_mass_allocation_d_intrinsic_jacobian",
        "Partial dR1_s/dJbar_s at fixed local state.");
    params.addParam<MaterialPropertyName>(
        prefix + "_mass_d_volume_fraction_name",
        prefix == "reactant" ? "reacting_reactant_mass_allocation_d_volume_fraction"
                             : "reacting_product_mass_allocation_d_volume_fraction",
        "Partial dR1_s/dphi_s at fixed local state.");
    params.addParam<MaterialPropertyName>(
        prefix + "_eos_d_jacobian_name",
        prefix == "reactant" ? "reacting_reactant_intrinsic_eos_d_jacobian"
                             : "reacting_product_intrinsic_eos_d_jacobian",
        "Partial dR2_s/dJ at fixed local state.");
    params.addParam<MaterialPropertyName>(
        prefix + "_eos_d_intrinsic_jacobian_name",
        prefix == "reactant" ? "reacting_reactant_intrinsic_eos_d_intrinsic_jacobian"
                             : "reacting_product_intrinsic_eos_d_intrinsic_jacobian",
        "Partial dR2_s/dJbar_s at fixed local state.");
    params.addParam<MaterialPropertyName>(
        prefix + "_eos_d_volume_fraction_name",
        prefix == "reactant" ? "reacting_reactant_intrinsic_eos_d_volume_fraction"
                             : "reacting_product_intrinsic_eos_d_volume_fraction",
        "Partial dR2_s/dphi_s at fixed local state.");
    params.addParam<MaterialPropertyName>(prefix + "_volume_fraction_name",
                                          prefix == "reactant"
                                              ? "reacting_reactant_volume_fraction"
                                              : "reacting_product_volume_fraction",
                                          "Current volume fraction phi_s.");
    params.addParam<MaterialPropertyName>(prefix + "_distension_name",
                                          prefix == "reactant" ? "reacting_reactant_distension"
                                                               : "reacting_product_distension",
                                          "Current distension a_s = J/Jbar_s.");
    params.addParam<MaterialPropertyName>(
        prefix + "_intrinsic_jacobian_tangent_name",
        prefix == "reactant" ? "reacting_reactant_frozen_jacobian_tangent"
                             : "reacting_product_frozen_jacobian_tangent",
        "Frozen dJbar_s/dJ output.");
    params.addParam<MaterialPropertyName>(
        prefix + "_volume_fraction_tangent_name",
        prefix == "reactant" ? "reacting_reactant_frozen_volume_fraction_tangent"
                             : "reacting_product_frozen_volume_fraction_tangent",
        "Frozen dphi_s/dJ output.");
    params.addParam<MaterialPropertyName>(
        prefix + "_specific_volume_tangent_name",
        prefix == "reactant" ? "reacting_reactant_frozen_specific_volume_tangent"
                             : "reacting_product_frozen_specific_volume_tangent",
        "Frozen dvbar_s/dJ output.");
    params.addParam<MaterialPropertyName>(
        prefix + "_phase_biot_coefficient_name",
        prefix == "reactant" ? "reacting_reactant_phase_biot_coefficient"
                             : "reacting_product_phase_biot_coefficient",
        "Phase frozen-reaction coefficient Bbar_s output.");
    params.addParam<MaterialPropertyName>(
        prefix + "_constraint_norm_name",
        prefix == "reactant" ? "reacting_reactant_constraint_norm"
                             : "reacting_product_constraint_norm",
        "Raw Euclidean norm of the local residual pair output.");
  };

  add_phase_params("reactant");
  add_phase_params("product");

  params.addParam<MaterialPropertyName>("aggregate_biot_coefficient_name",
                                        "reacting_aggregate_biot_coefficient",
                                        "Aggregate frozen-reaction Biot coefficient "
                                        "B = 1 - sum_s phi_s(1 - Bbar_s) output.");
  return params;
}

ADReactingBiotTangentMaterial::ADReactingBiotTangentMaterial(const InputParameters & parameters)
  : DerivativeMaterialInterface<Material>(parameters),
    _pivot_tolerance(getParam<Real>("pivot_tolerance")),
    _biot_bounds_tolerance(getParam<Real>("biot_bounds_tolerance")),
    _enforce_biot_admissibility(getParam<bool>("enforce_biot_admissibility"))
{
  const auto get_property = [this](const std::string & param) {
    return &getADMaterialProperty<Real>(getParam<MaterialPropertyName>(param));
  };
  const auto declare_property = [this](const std::string & param) {
    return &declareADProperty<Real>(getParam<MaterialPropertyName>(param));
  };

  const auto init_phase = [&](PhaseTangent & phase, const std::string & prefix) {
    phase.name = prefix;
    phase.rho0 = getParam<Real>(prefix + "_reference_intrinsic_density");
    phase.mass_residual = get_property(prefix + "_mass_residual_name");
    phase.eos_residual = get_property(prefix + "_eos_residual_name");
    phase.mass_d_jacobian = get_property(prefix + "_mass_d_jacobian_name");
    phase.mass_d_intrinsic_jacobian = get_property(prefix + "_mass_d_intrinsic_jacobian_name");
    phase.mass_d_volume_fraction = get_property(prefix + "_mass_d_volume_fraction_name");
    phase.eos_d_jacobian = get_property(prefix + "_eos_d_jacobian_name");
    phase.eos_d_intrinsic_jacobian = get_property(prefix + "_eos_d_intrinsic_jacobian_name");
    phase.eos_d_volume_fraction = get_property(prefix + "_eos_d_volume_fraction_name");
    phase.volume_fraction = get_property(prefix + "_volume_fraction_name");
    phase.distension = get_property(prefix + "_distension_name");
    phase.intrinsic_jacobian_tangent =
        declare_property(prefix + "_intrinsic_jacobian_tangent_name");
    phase.volume_fraction_tangent = declare_property(prefix + "_volume_fraction_tangent_name");
    phase.specific_volume_tangent = declare_property(prefix + "_specific_volume_tangent_name");
    phase.phase_biot_coefficient = declare_property(prefix + "_phase_biot_coefficient_name");
    phase.constraint_norm = declare_property(prefix + "_constraint_norm_name");
  };

  _phases.resize(2);
  init_phase(_phases[0], "reactant");
  init_phase(_phases[1], "product");

  _aggregate_biot_coefficient = declare_property("aggregate_biot_coefficient_name");
  _biot_admissibility = declare_property("biot_admissibility_name");
}

std::vector<ADReal>
ADReactingBiotTangentMaterial::solveImplicitTangent(std::vector<std::vector<ADReal>> matrix,
                                                   std::vector<ADReal> rhs) const
{
  const unsigned int n = rhs.size();
  for (const auto k : make_range(n))
  {
    unsigned int pivot = k;
    Real pivot_abs = std::abs(MetaPhysicL::raw_value(matrix[k][k]));
    for (unsigned int i = k + 1; i < n; ++i)
    {
      const Real candidate = std::abs(MetaPhysicL::raw_value(matrix[i][k]));
      if (candidate > pivot_abs)
      {
        pivot = i;
        pivot_abs = candidate;
      }
    }
    if (pivot_abs <= _pivot_tolerance)
      mooseError("ADReactingBiotTangentMaterial encountered a singular local R_y tangent.");
    if (pivot != k)
    {
      std::swap(matrix[pivot], matrix[k]);
      std::swap(rhs[pivot], rhs[k]);
    }

    for (unsigned int i = k + 1; i < n; ++i)
    {
      const ADReal factor = matrix[i][k] / matrix[k][k];
      matrix[i][k] = 0.0;
      for (unsigned int j = k + 1; j < n; ++j)
        matrix[i][j] -= factor * matrix[k][j];
      rhs[i] -= factor * rhs[k];
    }
  }

  std::vector<ADReal> solution(n, 0.0);
  for (int i = static_cast<int>(n) - 1; i >= 0; --i)
  {
    ADReal value = rhs[i];
    for (unsigned int j = i + 1; j < n; ++j)
      value -= matrix[i][j] * solution[j];
    solution[i] = value / matrix[i][i];
  }
  return solution;
}

void
ADReactingBiotTangentMaterial::computeQpProperties()
{
  // Pass 1: solve each phase tangent and publish the phase outputs.
  std::vector<Real> phase_biot_raw(_phases.size(), 0.0);
  ADReal aggregate_biot = 1.0;
  for (const auto i : index_range(_phases))
  {
    const PhaseTangent & phase = _phases[i];
    // Local frozen-reaction linearization at the current state:
    //   R_y y_J + R_J = 0  with  y = {Jbar_s, phi_s}, ordered rows {R2_s, R1_s}.
    std::vector<std::vector<ADReal>> ry(2, std::vector<ADReal>(2, 0.0));
    std::vector<ADReal> rhs(2, 0.0);
    ry[0][0] = (*phase.eos_d_intrinsic_jacobian)[_qp];
    ry[0][1] = (*phase.eos_d_volume_fraction)[_qp];
    ry[1][0] = (*phase.mass_d_intrinsic_jacobian)[_qp];
    ry[1][1] = (*phase.mass_d_volume_fraction)[_qp];
    rhs[0] = -(*phase.eos_d_jacobian)[_qp];
    rhs[1] = -(*phase.mass_d_jacobian)[_qp];

    const std::vector<ADReal> y_jacobian = solveImplicitTangent(ry, rhs);
    const ADReal & dJbar_dJ = y_jacobian[0];
    const ADReal & dphi_dJ = y_jacobian[1];

    const ADReal residual_square =
        (*phase.mass_residual)[_qp] * (*phase.mass_residual)[_qp] +
        (*phase.eos_residual)[_qp] * (*phase.eos_residual)[_qp];

    const ADReal & a_s = (*phase.distension)[_qp];
    const ADReal & phi_s = (*phase.volume_fraction)[_qp];
    const ADReal phase_biot = 1.0 - a_s * dJbar_dJ;
    phase_biot_raw[i] = MetaPhysicL::raw_value(phase_biot);
    (*phase.intrinsic_jacobian_tangent)[_qp] = dJbar_dJ;
    (*phase.volume_fraction_tangent)[_qp] = dphi_dJ;
    (*phase.specific_volume_tangent)[_qp] = dJbar_dJ / phase.rho0;
    (*phase.phase_biot_coefficient)[_qp] = phase_biot;
    (*phase.constraint_norm)[_qp] = std::sqrt(MetaPhysicL::raw_value(residual_square));

    aggregate_biot -= phi_s * (1.0 - phase_biot);
  }
  const Real aggregate_biot_raw = MetaPhysicL::raw_value(aggregate_biot);

  // Admissibility: Bbar_s is the fixed-pressure allocation sensitivity
  // d ln a_s/d ln J (reactive_biot_coefficient_theory
  // eq:phase_biot_allocation_sensitivity) with fixed-allocation and
  // incompressible endpoints 0 and 1.  Outside [0,1] the true-solid specific
  // volume absorbs more than the whole common volumetric perturbation, which is
  // not a physical split of the increment.  The aggregate is checked first: with
  // phase coefficients in [0,1] and phi_w >= 0 the aggregate is bounded by
  // [phi_w, 1] subset [0,1], so an aggregate violation flags a downstream
  // inconsistency of the rollup even before the offending phase is named.
  bool admissible = true;
  if (aggregate_biot_raw < -_biot_bounds_tolerance ||
      aggregate_biot_raw > 1.0 + _biot_bounds_tolerance)
  {
    admissible = false;
    if (_enforce_biot_admissibility)
      mooseError(name(), ": aggregate frozen-reaction Biot coefficient B = ",
                 aggregate_biot_raw,
                 " is outside the admissible range [0, 1] (tolerance ",
                 _biot_bounds_tolerance,
                 "); B = 1 - sum_s phi_s (1 - Bbar_s) must be the volume-fraction-weighted "
                 "rollup of physical phase splits.  Check the per-phase coupling/intrinsic "
                 "moduli (see the phase diagnostics in the next guard).");
  }
  if (admissible)
    for (const auto i : index_range(_phases))
    {
      const Real value = phase_biot_raw[i];
      if (value < -_biot_bounds_tolerance || value > 1.0 + _biot_bounds_tolerance)
      {
        admissible = false;
        if (_enforce_biot_admissibility)
          mooseError(name(), ": ", _phases[i].name,
                     " frozen-reaction Biot coefficient Bbar_s = ", value,
                     " is outside the admissible range [0, 1] (tolerance ",
                     _biot_bounds_tolerance,
                     ").  Bbar_s = d ln a_s/d ln J at fixed p_E, M_A, M_B, F-hat, and "
                     "chemical state; its fixed-allocation and intrinsically incompressible "
                     "endpoints are 0 and 1.  At this state admissibility requires "
                     "approximately K_sk,s <= K_s phi_s0 J/(1 - ln J); reduce the phase "
                     "skeleton_coupling_modulus or increase the phase intrinsic_bulk_modulus.");
      }
    }
  (*(_aggregate_biot_coefficient))[_qp] = aggregate_biot;
  (*(_biot_admissibility))[_qp] = admissible ? 1.0 : 0.0;
}
