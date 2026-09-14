//* SPDX-License-Identifier: LGPL-2.1-or-later
#include "ADReactingStoredMassTimeDerivative.h"
#include "NonlinearSystemBase.h"
#include "TimeIntegrator.h"

registerMooseObject("ReactingBiotADApp", ADReactingStoredMassTimeDerivative);

InputParameters
ADReactingStoredMassTimeDerivative::validParams()
{
  auto p = ADTimeKernel::validParams();
  p.addClassDescription("Conservative backward Euler difference of a reference stored-mass material property.");
  p.addRequiredParam<MaterialPropertyName>("stored_mass", "Reference mass per reference volume.");
  return p;
}

ADReactingStoredMassTimeDerivative::ADReactingStoredMassTimeDerivative(const InputParameters & p)
  : ADTimeKernel(p),
    _mass(getADMaterialProperty<Real>("stored_mass")),
    _mass_old(getMaterialPropertyOld<Real>("stored_mass"))
{
}

void
ADReactingStoredMassTimeDerivative::initialSetup()
{
  ADTimeKernel::initialSetup();
  if (_sys.getTimeIntegrator(_var.number()).type() != "ImplicitEuler")
    mooseError(name(), ": requires implicit-euler for consistent phase mass balances.");
}

ADReal
ADReactingStoredMassTimeDerivative::computeQpResidual()
{
  return _test[_i][_qp] * (_mass[_qp] - _mass_old[_qp]) / _dt;
}
