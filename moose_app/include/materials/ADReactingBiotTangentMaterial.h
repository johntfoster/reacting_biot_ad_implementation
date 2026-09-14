#pragma once

#include "DerivativeMaterialInterface.h"
#include "Material.h"

/**
 * Frozen-reaction phase and aggregate nonlinear-Biot tangent material.
 *
 * At each quadrature point the local frozen-reaction system of
 * ADReactingPhaseStateMaterial,
 *   R_s(y_s; J, p_E, M_A, M_B, Fhat, chem, hist) = 0,  y_s = {Jbar_s, phi_s},
 * is differentiated implicitly at fixed p_E, fixed reacted masses M_A, M_B,
 * fixed isochoric Fhat, and fixed declared chemical/mechanical history:
 *   y_J = -R_y^{-1} R_J
 * using the AD-valued partial derivatives published by the phase-state
 * provider.  The per-phase frozen coefficient follows the phase definition
 *   Bbar_s = 1 - a_s dJbar_s/dJ
 * (the distension a_s is evaluated at the unperturbed state), and the
 * aggregate coefficient is the volume-fraction-weighted rollup
 *   B = 1 - phi_A (1 - Bbar_A) - phi_B (1 - Bbar_B).
 * All published quantities are AD material properties retaining dependence on
 * the global primary fields (outer AD), while the inner tangent is the dense
 * implicit solve at the local state.  The material consumes only material
 * properties; it does not implement kinetics, chemical equilibrium, or phase
 * appearance/disappearance.
 */
class ADReactingBiotTangentMaterial : public DerivativeMaterialInterface<Material>
{
public:
  static InputParameters validParams();

  ADReactingBiotTangentMaterial(const InputParameters & parameters);

protected:
  void computeQpProperties() override;

  /// Dense AD pivot solve for y_J = -R_y^{-1} R_J.
  std::vector<ADReal> solveImplicitTangent(std::vector<std::vector<ADReal>> matrix,
                                           std::vector<ADReal> rhs) const;

  struct PhaseTangent
  {
    std::string name;
    Real rho0;

    const ADMaterialProperty<Real> * mass_residual = nullptr;
    const ADMaterialProperty<Real> * eos_residual = nullptr;
    const ADMaterialProperty<Real> * mass_d_jacobian = nullptr;
    const ADMaterialProperty<Real> * mass_d_intrinsic_jacobian = nullptr;
    const ADMaterialProperty<Real> * mass_d_volume_fraction = nullptr;
    const ADMaterialProperty<Real> * eos_d_jacobian = nullptr;
    const ADMaterialProperty<Real> * eos_d_intrinsic_jacobian = nullptr;
    const ADMaterialProperty<Real> * eos_d_volume_fraction = nullptr;
    const ADMaterialProperty<Real> * volume_fraction = nullptr;
    const ADMaterialProperty<Real> * distension = nullptr;

    ADMaterialProperty<Real> * intrinsic_jacobian_tangent = nullptr;
    ADMaterialProperty<Real> * volume_fraction_tangent = nullptr;
    ADMaterialProperty<Real> * specific_volume_tangent = nullptr;
    ADMaterialProperty<Real> * phase_biot_coefficient = nullptr;
    ADMaterialProperty<Real> * constraint_norm = nullptr;
  };

  std::vector<PhaseTangent> _phases;
  const Real _pivot_tolerance;
  const Real _biot_bounds_tolerance;
  const bool _enforce_biot_admissibility;

  ADMaterialProperty<Real> * _aggregate_biot_coefficient;
  ADMaterialProperty<Real> * _biot_admissibility;
};
