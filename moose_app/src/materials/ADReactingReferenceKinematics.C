//* SPDX-License-Identifier: LGPL-2.1-or-later
#include "ADReactingReferenceKinematics.h"
registerMooseObject("ReactingBiotADApp", ADReactingReferenceKinematics);

InputParameters
ADReactingReferenceKinematics::validParams()
{
  auto p = ADSolidReferenceKinematics::validParams();
  p.addClassDescription("Solid-reference kinematics initialized from displacement ICs for conservative mass history.");
  return p;
}

ADReactingReferenceKinematics::ADReactingReferenceKinematics(const InputParameters & p)
  : ADSolidReferenceKinematics(p)
{
  // Promote J to stateful so the dependency-ordered initialization computes
  // F and J before the water-storage material initializes its old mass.
  getMaterialPropertyOld<Real>(getParam<MaterialPropertyName>("jacobian_name"));
}
