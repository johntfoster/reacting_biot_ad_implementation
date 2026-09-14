//* SPDX-License-Identifier: LGPL-2.1-or-later
#pragma once
#include "ADTimeKernel.h"

/** Backward Euler on the stored reference mass itself, including its AD
 * dependence on all primary fields. This is not a discrete chain rule.
 */
class ADReactingStoredMassTimeDerivative : public ADTimeKernel
{
public:
  static InputParameters validParams();
  ADReactingStoredMassTimeDerivative(const InputParameters & parameters);
  void initialSetup() override;
protected:
  ADReal computeQpResidual() override;
  const ADMaterialProperty<Real> & _mass;
  const MaterialProperty<Real> & _mass_old;
};
