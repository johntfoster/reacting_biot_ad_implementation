//* SPDX-License-Identifier: LGPL-2.1-or-later
#pragma once
#include "Material.h"
#include "RankTwoTensor.h"
#include <array>
#include <map>

/** Simultaneous generalized kinetics and isotropic conversion-corrected Darcy
 * closure; all sources use nu=(-reactant_fraction,1,reactant_fraction-1).
 */
class ADReactingTransportMaterial : public Material
{
public:
  static InputParameters validParams();
  ADReactingTransportMaterial(const InputParameters & parameters);

protected:
  void computeQpProperties() override;
  const ADMaterialProperty<Real> & _J;
  const ADMaterialProperty<RankTwoTensor> & _Finv;
  const ADMaterialProperty<Real> & _phi;
  const ADMaterialProperty<Real> & _phi_B;
  const ADMaterialProperty<Real> & _rho;
  const ADMaterialProperty<Real> & _total_density;
  std::array<const ADMaterialProperty<Real> *, 3> _mu, _psi;
  const ADVariableGradient & _gradp;
  const ADVariableGradient & _gradtau;
  std::vector<const ADVariableValue *> _velocity;
  const RealVectorValue _prescribed_velocity, _gravity, _acceleration;
  const Real _Kr, _permeability, _viscosity, _tol, _resistance_floor;
  const std::array<Real, 3> _nu;
  std::map<std::string, ADMaterialProperty<Real> *> _scalar;
  ADMaterialProperty<RealVectorValue> & _flux;
  ADMaterialProperty<RealVectorValue> & _relative_velocity;
  ADMaterialProperty<RealVectorValue> & _momentum;
  ADMaterialProperty<RealVectorValue> & _force;
};
