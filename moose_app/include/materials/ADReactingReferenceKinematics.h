//* SPDX-License-Identifier: LGPL-2.1-or-later
#pragma once
#include "ADSolidReferenceKinematics.h"

/** Initializes the inherited kinematics for conservative reacting mass history.
 * The inherited nonreactive object and its initialization remain unchanged.
 */
class ADReactingReferenceKinematics : public ADSolidReferenceKinematics
{
public:
  static InputParameters validParams();
  ADReactingReferenceKinematics(const InputParameters & parameters);
protected:
  void initQpStatefulProperties() override { computeQpProperties(); }
};
