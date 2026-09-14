#pragma once

#include "Material.h"

/**
 * Two-solid (A+B+w) reacting phase-state provider.
 *
 * Publishes the Drumheller allocation state for both solids at a fixed reacted
 * state: intrinsic Jacobians Jbar_s, intrinsic densities rho_bar_s, intrinsic
 * specific volumes vbar_s = 1/rho_bar_s, volume fractions phi_s, distensions
 * a_s = J/Jbar_s, the water volume fraction and storage, and the local
 * residuals and partial derivatives that define the frozen-reaction local
 * mechanical system consumed by ADReactingBiotTangentMaterial.
 *
 * Local system (per phase s, unknowns y_s = {Jbar_s, phi_s}; the distension is
 * then a_s = J/Jbar_s from the Drumheller J-split):
 *   R1_s = a_s phi_s rho_bar_s0 - M_s                  (mass-allocation identity)
 *   R2_s = K_s ln(Jbar_s) + p_E + q_s(J)               (intrinsic EOS equilibrium)
 * with the configurable compression-positive skeleton-coupling pressure
 *   q_s(J) = -K_sk,s ln(J) / (phi_s0 J)   when phi_s0 > 0 and K_sk,s > 0,
 *   q_s(J) = 0 otherwise.
 * R2_s is the mineral equilibrium K_s ln(Jbar_s) = -(p_E + q_s), i.e. the
 * barotropic intrinsic-density law rho_bar_s = rho_bar_s0 exp((p_E+q_s)/K_s)
 * written on Jbar_s = rho_bar_s0/rho_bar_s.  The state is closed in closed
 * form at the current quadrature point; the published residuals are zero there
 * and their explicit partial derivatives (AD-valued) support the implicit
 * frozen tangent in ADReactingBiotTangentMaterial.  No chemical equilibrium,
 * kinetics, or phase appearance/disappearance is modeled here: masses M_A, M_B
 * are fixed inputs of the local problem (reacted masses M_s = phi_s0 rho_s0 +
 * C_s), and disappearance of an active phase raises a hard error.
 *
 * This is a PHASE-DECOUPLED, PROVISIONAL packing/EOS specialization for the
 * first executable gate: each phase equilibrates independently under the
 * common J and p_E (phases couple only through saturation and the shared
 * deformation).  It is not yet derived from a single common-skeleton free
 * energy, and at fixed (J, p_E) the phase tangents are independent of the
 * reacted masses; reaction changes the aggregate Biot coefficient only through
 * the volume-fraction weights phi_s in the rollup.
 */
class ADReactingPhaseStateMaterial : public Material
{
public:
  static InputParameters validParams();

  ADReactingPhaseStateMaterial(const InputParameters & parameters);

protected:
  void computeQpProperties() override;

  /// Per-phase constitutive parameters and property handles.
  struct Phase
  {
    std::string name;
    Real rho0;   // reference intrinsic density rho_bar_s0
    Real phi0;   // reference volume fraction phi_s0 (0 => inactive phase)
    Real K;      // intrinsic bulk modulus K_s
    Real Ksk;    // skeleton-coupling modulus K_sk,s (0 => uncoupled)
    Real m0;     // reference mass per reference volume phi_s0 rho_s0

    const ADMaterialProperty<Real> * J = nullptr;
    const ADVariableValue * pressure = nullptr;
    const ADVariableValue * mass = nullptr;
    const ADMaterialProperty<Real> * Jdot = nullptr;

    ADMaterialProperty<Real> * intrinsic_density_ratio = nullptr;
    ADMaterialProperty<Real> * intrinsic_jacobian = nullptr;
    ADMaterialProperty<Real> * intrinsic_density = nullptr;
    ADMaterialProperty<Real> * intrinsic_specific_volume = nullptr;
    ADMaterialProperty<Real> * volume_fraction = nullptr;
    ADMaterialProperty<Real> * distension = nullptr;
    ADMaterialProperty<Real> * distension_rate = nullptr;
    ADMaterialProperty<Real> * reacted_mass_accumulation = nullptr;

    ADMaterialProperty<Real> * mass_residual = nullptr;
    ADMaterialProperty<Real> * eos_residual = nullptr;
    ADMaterialProperty<Real> * mass_d_jacobian = nullptr;
    ADMaterialProperty<Real> * mass_d_intrinsic_jacobian = nullptr;
    ADMaterialProperty<Real> * mass_d_volume_fraction = nullptr;
    ADMaterialProperty<Real> * eos_d_jacobian = nullptr;
    ADMaterialProperty<Real> * eos_d_intrinsic_jacobian = nullptr;
    ADMaterialProperty<Real> * eos_d_volume_fraction = nullptr;
  };

  std::vector<Phase> _phases;
  const ADVariableValue * _pressure_dot;

  ADMaterialProperty<Real> * _water_volume_fraction;
  ADMaterialProperty<Real> * _water_intrinsic_density;
  ADMaterialProperty<Real> * _water_reference_storage;
  ADMaterialProperty<Real> * _admissibility;

  const Real _water_reference_density;
  const Real _water_bulk_modulus;
};
