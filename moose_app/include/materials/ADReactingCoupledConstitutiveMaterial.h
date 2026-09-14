//* SPDX-License-Identifier: LGPL-2.1-or-later
#pragma once

#include "Material.h"
#include "RankTwoTensor.h"
#include <array>
#include <map>

/** Interior A+B+w energy specialization. See equation_to_moose_map.yml,
 * explicit_energy_coupled_constitutive_state. This is independent of the
 * preserved, phase-decoupled ADReactingPhaseStateMaterial harness.
 */
class ADReactingCoupledConstitutiveMaterial : public Material
{
public:
  static InputParameters validParams();
  ADReactingCoupledConstitutiveMaterial(const InputParameters & parameters);

protected:
  void initQpStatefulProperties() override { computeQpProperties(); }
  void computeQpProperties() override;
  const ADMaterialProperty<RankTwoTensor> & _F;
  const ADMaterialProperty<Real> & _J;
  const ADMaterialProperty<RankTwoTensor> & _Finv;
  const ADVariableValue & _p;
  std::array<const ADVariableValue *, 2> _mass;
  std::array<Real, 2> _rho0, _phi0, _K, _Ksk, _G, _chemical;
  const Real _h, _rhow0, _Kw, _water_floor, _tol;
  const bool _single_solid;
  std::map<std::string, ADMaterialProperty<Real> *> _scalar;
  ADMaterialProperty<RankTwoTensor> & _P;
  ADMaterialProperty<RankTwoTensor> & _Pdouble;
};
