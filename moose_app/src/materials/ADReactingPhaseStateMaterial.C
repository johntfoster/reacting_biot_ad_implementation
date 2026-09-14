#include "ADReactingPhaseStateMaterial.h"

#include "metaphysicl/raw_type.h"

#include <cmath>

registerMooseObject("MulticomponentReactiveFlowApp", ADReactingPhaseStateMaterial);

InputParameters
ADReactingPhaseStateMaterial::validParams()
{
  InputParameters params = Material::validParams();
  params.addClassDescription(
      "Two-solid (A+B+w) reacting phase-state provider at a fixed reacted state. "
      "For each solid s the local mechanical system (unknowns y_s = {Jbar_s, phi_s}, "
      "with a_s = J/Jbar_s from the Drumheller J-split) is "
      "R1_s = a_s phi_s rho_bar_s0 - M_s (mass-allocation identity) and "
      "R2_s = K_s ln(Jbar_s) + p_E + q_s(J) (intrinsic EOS equilibrium) with the "
      "configurable compression-positive skeleton-coupling pressure "
      "q_s(J) = -K_sk,s ln(J)/(phi_s0 J) when phi_s0 > 0 and K_sk,s > 0, and q_s = 0 "
      "otherwise.  The state is closed in closed form; the published residuals vanish "
      "there and their AD partial derivatives define the frozen-reaction local system "
      "for ADReactingBiotTangentMaterial.  M_A and M_B are fixed inputs: no chemical "
      "equilibrium, kinetics, or phase appearance/disappearance is modeled.  This is a "
      "phase-decoupled provisional packing/EOS specialization of the first executable "
      "gate (each phase equilibrates independently under the common J and p_E); it is not "
      "derived from a single common-skeleton free energy, and at fixed (J, p_E) reaction "
      "changes the aggregate coefficient only through the volume-fraction weights.");
  params.addRequiredCoupledVar("equivalent_pressure",
                               "Compression-positive equivalent water/exchange pressure p_E.");
  params.addRequiredCoupledVar("reactant_mass",
                               "Reference reactant mass per reference volume M_A.");
  params.addRequiredCoupledVar("product_mass",
                               "Reference product mass per reference volume M_B.");
  params.addParam<MaterialPropertyName>("jacobian_name",
                                        "solid_reference_J",
                                        "Material property name for J = det(F).");
  params.addParam<MaterialPropertyName>(
      "jacobian_rate_name", "solid_reference_J_dot", "Material property name for dJ/dt.");

  params.addRequiredRangeCheckedParam<Real>("reactant_reference_intrinsic_density",
                                            "reactant_reference_intrinsic_density>0",
                                            "Reference intrinsic density rho_bar_A0.");
  params.addRequiredRangeCheckedParam<Real>(
      "reactant_reference_volume_fraction",
      "reactant_reference_volume_fraction>0 & reactant_reference_volume_fraction<1",
      "Reference volume fraction phi_A0 of reactant A.");
  params.addRequiredRangeCheckedParam<Real>("reactant_intrinsic_bulk_modulus",
                                            "reactant_intrinsic_bulk_modulus>0",
                                            "Reactant intrinsic bulk modulus K_A.");
  params.addRangeCheckedParam<Real>("reactant_skeleton_coupling_modulus",
                                    0.0,
                                    "reactant_skeleton_coupling_modulus>=0",
                                    "Reactant skeleton-coupling modulus K_sk,A used in the "
                                    "packing pressure q_A(J); 0 decouples A from the skeleton.");

  params.addRequiredRangeCheckedParam<Real>("product_reference_intrinsic_density",
                                            "product_reference_intrinsic_density>0",
                                            "Reference intrinsic density rho_bar_B0.");
  params.addRangeCheckedParam<Real>(
      "product_reference_volume_fraction",
      0.0,
      "product_reference_volume_fraction>=0 & product_reference_volume_fraction<1",
      "Reference volume fraction phi_B0 of product B.  Zero declares B inactive: M_B must "
      "then be identically zero and phi_B = 0.");
  params.addRequiredRangeCheckedParam<Real>("product_intrinsic_bulk_modulus",
                                            "product_intrinsic_bulk_modulus>0",
                                            "Product intrinsic bulk modulus K_B.");
  params.addRangeCheckedParam<Real>("product_skeleton_coupling_modulus",
                                    0.0,
                                    "product_skeleton_coupling_modulus>=0",
                                    "Product skeleton-coupling modulus K_sk,B used in the "
                                    "packing pressure q_B(J); 0 decouples B from the skeleton.");

  params.addRangeCheckedParam<Real>("water_reference_density",
                                    0.0,
                                    "water_reference_density>=0",
                                    "Reference water intrinsic density rho_w0.  Zero disables "
                                    "the water storage outputs (rho_w and M_w are then zero).");
  params.addRangeCheckedParam<Real>(
      "water_bulk_modulus",
      0.0,
      "water_bulk_modulus>=0",
      "Water bulk modulus K_w in the barotropic law rho_w = rho_w0 (1 + p_E/K_w).  "
      "Zero selects the incompressible law rho_w = rho_w0.");

  params.addParam<MaterialPropertyName>("reactant_intrinsic_density_ratio_name",
                                        "reacting_reactant_intrinsic_density_ratio",
                                        "rho_bar_A/rho_bar_A0 output.");
  params.addParam<MaterialPropertyName>("reactant_intrinsic_jacobian_name",
                                        "reacting_reactant_intrinsic_jacobian",
                                        "Intrinsic Jacobian Jbar_A output.");
  params.addParam<MaterialPropertyName>("reactant_intrinsic_density_name",
                                        "reacting_reactant_intrinsic_density",
                                        "Intrinsic density rho_bar_A output.");
  params.addParam<MaterialPropertyName>("reactant_intrinsic_specific_volume_name",
                                        "reacting_reactant_intrinsic_specific_volume",
                                        "Intrinsic specific volume vbar_A output.");
  params.addParam<MaterialPropertyName>("reactant_volume_fraction_name",
                                        "reacting_reactant_volume_fraction",
                                        "Volume fraction phi_A output.");
  params.addParam<MaterialPropertyName>("reactant_distension_name",
                                        "reacting_reactant_distension",
                                        "Distension a_A = J/Jbar_A output.");
  params.addParam<MaterialPropertyName>("reactant_distension_rate_name",
                                        "reacting_reactant_distension_rate",
                                        "Skeleton-following (Da_A/Dt)/a_A output.");
  params.addParam<MaterialPropertyName>("reactant_reference_mass_accumulation_name",
                                        "reacting_reactant_reference_mass_accumulation",
                                        "Reacted reference mass accumulation C_A = M_A - "
                                        "phi_A0 rho_bar_A0 output.");
  params.addParam<MaterialPropertyName>(
      "reactant_mass_allocation_residual_name",
      "reacting_reactant_mass_allocation_residual",
      "Local mass-allocation residual R1_A (zero at the state).");
  params.addParam<MaterialPropertyName>(
      "reactant_intrinsic_eos_residual_name",
      "reacting_reactant_intrinsic_eos_residual",
      "Local intrinsic-EOS residual R2_A (zero at the state).");
  params.addParam<MaterialPropertyName>(
      "reactant_mass_allocation_d_jacobian_name",
      "reacting_reactant_mass_allocation_d_jacobian",
      "Partial dR1_A/dJ at fixed local state.");
  params.addParam<MaterialPropertyName>(
      "reactant_mass_allocation_d_intrinsic_jacobian_name",
      "reacting_reactant_mass_allocation_d_intrinsic_jacobian",
      "Partial dR1_A/dJbar_A at fixed local state.");
  params.addParam<MaterialPropertyName>(
      "reactant_mass_allocation_d_volume_fraction_name",
      "reacting_reactant_mass_allocation_d_volume_fraction",
      "Partial dR1_A/dphi_A at fixed local state.");
  params.addParam<MaterialPropertyName>(
      "reactant_intrinsic_eos_d_jacobian_name",
      "reacting_reactant_intrinsic_eos_d_jacobian",
      "Partial dR2_A/dJ at fixed local state.");
  params.addParam<MaterialPropertyName>(
      "reactant_intrinsic_eos_d_intrinsic_jacobian_name",
      "reacting_reactant_intrinsic_eos_d_intrinsic_jacobian",
      "Partial dR2_A/dJbar_A at fixed local state.");
  params.addParam<MaterialPropertyName>(
      "reactant_intrinsic_eos_d_volume_fraction_name",
      "reacting_reactant_intrinsic_eos_d_volume_fraction",
      "Partial dR2_A/dphi_A at fixed local state.");

  params.addParam<MaterialPropertyName>("product_intrinsic_density_ratio_name",
                                        "reacting_product_intrinsic_density_ratio",
                                        "rho_bar_B/rho_bar_B0 output.");
  params.addParam<MaterialPropertyName>("product_intrinsic_jacobian_name",
                                        "reacting_product_intrinsic_jacobian",
                                        "Intrinsic Jacobian Jbar_B output.");
  params.addParam<MaterialPropertyName>("product_intrinsic_density_name",
                                        "reacting_product_intrinsic_density",
                                        "Intrinsic density rho_bar_B output.");
  params.addParam<MaterialPropertyName>("product_intrinsic_specific_volume_name",
                                        "reacting_product_intrinsic_specific_volume",
                                        "Intrinsic specific volume vbar_B output.");
  params.addParam<MaterialPropertyName>("product_volume_fraction_name",
                                        "reacting_product_volume_fraction",
                                        "Volume fraction phi_B output.");
  params.addParam<MaterialPropertyName>("product_distension_name",
                                        "reacting_product_distension",
                                        "Distension a_B = J/Jbar_B output.");
  params.addParam<MaterialPropertyName>("product_distension_rate_name",
                                        "reacting_product_distension_rate",
                                        "Skeleton-following (Da_B/Dt)/a_B output.");
  params.addParam<MaterialPropertyName>("product_reference_mass_accumulation_name",
                                        "reacting_product_reference_mass_accumulation",
                                        "Reacted reference mass accumulation C_B = M_B - "
                                        "phi_B0 rho_bar_B0 output.");
  params.addParam<MaterialPropertyName>(
      "product_mass_allocation_residual_name",
      "reacting_product_mass_allocation_residual",
      "Local mass-allocation residual R1_B (zero at the state).");
  params.addParam<MaterialPropertyName>(
      "product_intrinsic_eos_residual_name",
      "reacting_product_intrinsic_eos_residual",
      "Local intrinsic-EOS residual R2_B (zero at the state).");
  params.addParam<MaterialPropertyName>(
      "product_mass_allocation_d_jacobian_name",
      "reacting_product_mass_allocation_d_jacobian",
      "Partial dR1_B/dJ at fixed local state.");
  params.addParam<MaterialPropertyName>(
      "product_mass_allocation_d_intrinsic_jacobian_name",
      "reacting_product_mass_allocation_d_intrinsic_jacobian",
      "Partial dR1_B/dJbar_B at fixed local state.");
  params.addParam<MaterialPropertyName>(
      "product_mass_allocation_d_volume_fraction_name",
      "reacting_product_mass_allocation_d_volume_fraction",
      "Partial dR1_B/dphi_B at fixed local state.");
  params.addParam<MaterialPropertyName>(
      "product_intrinsic_eos_d_jacobian_name",
      "reacting_product_intrinsic_eos_d_jacobian",
      "Partial dR2_B/dJ at fixed local state.");
  params.addParam<MaterialPropertyName>(
      "product_intrinsic_eos_d_intrinsic_jacobian_name",
      "reacting_product_intrinsic_eos_d_intrinsic_jacobian",
      "Partial dR2_B/dJbar_B at fixed local state.");
  params.addParam<MaterialPropertyName>(
      "product_intrinsic_eos_d_volume_fraction_name",
      "reacting_product_intrinsic_eos_d_volume_fraction",
      "Partial dR2_B/dphi_B at fixed local state.");

  params.addParam<MaterialPropertyName>("water_volume_fraction_name",
                                        "reacting_water_volume_fraction",
                                        "Water volume fraction phi_w = 1 - phi_A - phi_B.");
  params.addParam<MaterialPropertyName>("water_intrinsic_density_name",
                                        "reacting_water_intrinsic_density",
                                        "Barotropic water intrinsic density rho_w(p_E).");
  params.addParam<MaterialPropertyName>("water_reference_storage_name",
                                        "reacting_water_reference_storage",
                                        "Reference water storage M_w = J phi_w rho_w(p_E).");
  params.addParam<MaterialPropertyName>("phase_admissibility_name",
                                        "reacting_phase_admissibility",
                                        "Phase-state admissibility flag (1 when all positivity "
                                        "and saturation checks pass).");
  return params;
}

ADReactingPhaseStateMaterial::ADReactingPhaseStateMaterial(const InputParameters & parameters)
  : Material(parameters),
    _pressure_dot(_fe_problem.isTransient() ? &adCoupledDot("equivalent_pressure") : nullptr),
    _water_reference_density(getParam<Real>("water_reference_density")),
    _water_bulk_modulus(getParam<Real>("water_bulk_modulus"))
{
  const ADMaterialProperty<Real> & jacobian = getADMaterialProperty<Real>("jacobian_name");
  const ADMaterialProperty<Real> & jacobian_rate = getADMaterialProperty<Real>("jacobian_rate_name");
  const ADVariableValue & pressure = adCoupledValue("equivalent_pressure");
  const ADVariableValue & reactant_mass = adCoupledValue("reactant_mass");
  const ADVariableValue & product_mass = adCoupledValue("product_mass");

  const auto declare_property = [this](const std::string & param) {
    return &declareADProperty<Real>(getParam<MaterialPropertyName>(param));
  };
  const auto declare_phase = [&](Phase & phase,
                                 const std::string & prefix,
                                 const ADVariableValue * mass_property) {
    phase.J = &jacobian;
    phase.pressure = &pressure;
    phase.Jdot = &jacobian_rate;
    phase.mass = mass_property;
    phase.rho0 = getParam<Real>(prefix + "_reference_intrinsic_density");
    phase.phi0 = getParam<Real>(prefix + "_reference_volume_fraction");
    phase.K = getParam<Real>(prefix + "_intrinsic_bulk_modulus");
    phase.Ksk = getParam<Real>(prefix + "_skeleton_coupling_modulus");
    phase.m0 = phase.phi0 * phase.rho0;
    phase.intrinsic_density_ratio =
        declare_property(prefix + "_intrinsic_density_ratio_name");
    phase.intrinsic_jacobian = declare_property(prefix + "_intrinsic_jacobian_name");
    phase.intrinsic_density = declare_property(prefix + "_intrinsic_density_name");
    phase.intrinsic_specific_volume =
        declare_property(prefix + "_intrinsic_specific_volume_name");
    phase.volume_fraction = declare_property(prefix + "_volume_fraction_name");
    phase.distension = declare_property(prefix + "_distension_name");
    phase.distension_rate = declare_property(prefix + "_distension_rate_name");
    phase.reacted_mass_accumulation =
        declare_property(prefix + "_reference_mass_accumulation_name");
    phase.mass_residual = declare_property(prefix + "_mass_allocation_residual_name");
    phase.eos_residual = declare_property(prefix + "_intrinsic_eos_residual_name");
    phase.mass_d_jacobian = declare_property(prefix + "_mass_allocation_d_jacobian_name");
    phase.mass_d_intrinsic_jacobian =
        declare_property(prefix + "_mass_allocation_d_intrinsic_jacobian_name");
    phase.mass_d_volume_fraction =
        declare_property(prefix + "_mass_allocation_d_volume_fraction_name");
    phase.eos_d_jacobian = declare_property(prefix + "_intrinsic_eos_d_jacobian_name");
    phase.eos_d_intrinsic_jacobian =
        declare_property(prefix + "_intrinsic_eos_d_intrinsic_jacobian_name");
    phase.eos_d_volume_fraction =
        declare_property(prefix + "_intrinsic_eos_d_volume_fraction_name");
  };

  _phases.resize(2);
  _phases[0].name = "reactant A";
  declare_phase(_phases[0], "reactant", &reactant_mass);
  _phases[1].name = "product B";
  declare_phase(_phases[1], "product", &product_mass);

  if (_phases[0].phi0 + _phases[1].phi0 > 1.0)
    paramError("reactant_reference_volume_fraction",
               "Reference volume fractions phi_A0 + phi_B0 must not exceed 1.");

  _water_volume_fraction = declare_property("water_volume_fraction_name");
  _water_intrinsic_density = declare_property("water_intrinsic_density_name");
  _water_reference_storage = declare_property("water_reference_storage_name");
  _admissibility = declare_property("phase_admissibility_name");
}

void
ADReactingPhaseStateMaterial::computeQpProperties()
{
  const ADReal & J = (*_phases[0].J)[_qp];
  if (MetaPhysicL::raw_value(J) <= 0.0)
    mooseError(name(), ": requires J > 0.");

  const ADReal & p_E = (*_phases[0].pressure)[_qp];

  // Phase masses are fixed inputs of the local problem.
  for (const auto & phase : _phases)
    if (MetaPhysicL::raw_value((*phase.mass)[_qp]) < 0.0)
      mooseError(name(), ": negative reference mass for ", phase.name,
                 " (M_s < 0); reacted masses must be nonnegative.");

  ADReal phi_sum = 0.0;
  for (const auto & phase : _phases)
  {
    const ADReal & M_s = (*phase.mass)[_qp];
    const ADReal M_s_raw = MetaPhysicL::raw_value(M_s);
    const Real phi0 = phase.phi0;

    // Configurable compression-positive packing pressure q_s(J) and its
    // fixed-state partial q'_s = dq_s/dJ.
    ADReal q = 0.0;
    ADReal qprime = 0.0;
    if (phi0 > 0.0 && phase.Ksk > 0.0)
    {
      q = -phase.Ksk * log(J) / (phi0 * J);
      qprime = -phase.Ksk * (1.0 - log(J)) / (phi0 * J * J);
    }

    // Closed-form solution of the local system at the current state:
    //   R2_s = 0  =>  Jbar_s = exp(-(p_E + q_s)/K_s)
    //   R1_s = 0  =>  phi_s = M_s Jbar_s / (J rho_bar_s0)
    const ADReal Jbar = exp(-(p_E + q) / phase.K);
    const ADReal phi = M_s * Jbar / (J * phase.rho0);
    const ADReal a = J / Jbar;
    const ADReal rho = phase.rho0 / Jbar;
    const ADReal vbar = Jbar / phase.rho0;

    if (phi0 > 0.0)
    {
      // Active phase: a vanishing volume fraction is disappearance, which is
      // outside this gate (a deferred active-set policy).
      if (MetaPhysicL::raw_value(phi) <= 0.0)
        mooseError(name(), ": active ", phase.name,
                   " volume fraction phi_s = ", MetaPhysicL::raw_value(phi),
                   " is nonpositive; phase appearance/disappearance requires a separately "
                   "verified active-set or regularization policy.");
    }
    else
    {
      // Declared-inactive phase may not carry mass.
      if (M_s_raw != 0.0)
        mooseError(name(), ": product B is declared inactive (phi_B0 = 0) but carries "
                           "reference mass M_B = ",
                   M_s_raw, "; set product_reference_volume_fraction > 0 to activate B.");
    }

    (*phase.intrinsic_density_ratio)[_qp] = 1.0 / Jbar;
    (*phase.intrinsic_jacobian)[_qp] = Jbar;
    (*phase.intrinsic_density)[_qp] = rho;
    (*phase.intrinsic_specific_volume)[_qp] = vbar;
    (*phase.volume_fraction)[_qp] = phi;
    (*phase.distension)[_qp] = a;
    (*phase.reacted_mass_accumulation)[_qp] = M_s - phase.m0;

    // Local residuals evaluated at the (closed-form) state: zero up to machine
    // precision, published with their AD partials for the frozen tangent.
    (*phase.mass_residual)[_qp] = a * phi * phase.rho0 - M_s;
    (*phase.eos_residual)[_qp] = phase.K * log(Jbar) + p_E + q;
    (*phase.mass_d_jacobian)[_qp] = phi * phase.rho0 / Jbar;
    (*phase.mass_d_intrinsic_jacobian)[_qp] = -J * phi * phase.rho0 / (Jbar * Jbar);
    (*phase.mass_d_volume_fraction)[_qp] = J * phase.rho0 / Jbar;
    (*phase.eos_d_jacobian)[_qp] = qprime;
    (*phase.eos_d_intrinsic_jacobian)[_qp] = phase.K / Jbar;
    (*phase.eos_d_volume_fraction)[_qp] = 0.0;

    // Skeleton-following distension rate (T2): (Da_s/Dt)/a_s = (DJ/Dt)/J -
    // (DJbar_s/Dt)/Jbar_s with (DJbar_s/Dt)/Jbar_s = -(Dp_E/Dt + q'_s DJ/Dt)/K_s.
    if (_fe_problem.isTransient())
    {
      const ADReal & Jdot = (*phase.Jdot)[_qp];
      const ADReal p_E_dot = (*_pressure_dot)[_qp];
      (*phase.distension_rate)[_qp] = Jdot / J + (p_E_dot + qprime * Jdot) / phase.K;
    }
    else
      (*phase.distension_rate)[_qp] = 0.0;

    phi_sum += phi;
  }

  const ADReal phi_w = 1.0 - phi_sum;
  if (MetaPhysicL::raw_value(phi_w) < 0.0)
    mooseError(name(), ": solid phases oversaturate the mixture (phi_A + phi_B = ",
               MetaPhysicL::raw_value(phi_sum), " > 1); the current packing closure is "
               "admissible only for phi_w >= 0.");

  (*(_water_volume_fraction))[_qp] = phi_w;
  if (_water_reference_density > 0.0)
  {
    ADReal rho_w = _water_reference_density;
    if (_water_bulk_modulus > 0.0)
    {
      const ADReal argument = 1.0 + p_E / _water_bulk_modulus;
      if (MetaPhysicL::raw_value(argument) <= 0.0)
        mooseError(name(), ": barotropic water density argument 1 + p_E/K_w is nonpositive.");
      rho_w *= argument;
    }
    (*(_water_intrinsic_density))[_qp] = rho_w;
    (*(_water_reference_storage))[_qp] = J * phi_w * rho_w;
  }
  else
  {
    (*(_water_intrinsic_density))[_qp] = 0.0;
    (*(_water_reference_storage))[_qp] = 0.0;
  }
  (*(_admissibility))[_qp] = 1.0;
}
