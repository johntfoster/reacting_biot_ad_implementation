//* SPDX-License-Identifier: LGPL-2.1-or-later
#include "ADReactingTransportMaterial.h"
#include "metaphysicl/raw_type.h"
#include <cmath>

registerMooseObject("ReactingBiotADApp", ADReactingTransportMaterial);

InputParameters
ADReactingTransportMaterial::validParams()
{
  auto p = Material::validParams();
  p.addClassDescription("Simultaneous generalized reaction kinetics, full neutral isotropic "
                        "Darcy flux and reaction-momentum insertion on positive resistance.");
  p.addRequiredCoupledVar("equivalent_pressure", "Equivalent water pressure.");
  p.addRequiredCoupledVar("transfer_potential", "Solid-reference transfer gauge tau.");
  p.addCoupledVar("displacements", "Skeleton displacement components; time derivatives give velocity.");
  p.addParam<RealVectorValue>("prescribed_skeleton_velocity", RealVectorValue(), "Material-point velocity when displacement is not coupled.");
  p.addParam<RealVectorValue>("gravity", RealVectorValue(), "Current body acceleration.");
  p.addParam<RealVectorValue>("water_acceleration", RealVectorValue(), "Declared current water acceleration; zero in quasi-static tests.");
  p.addRangeCheckedParam<Real>("reactant_mass_fraction", 0.8, "reactant_mass_fraction>0 & reactant_mass_fraction<1", "Positive mass fraction zeta_A; nu=(-zeta_A,1,zeta_A-1).");
  p.addRangeCheckedParam<Real>("kinetic_coefficient", 0., "kinetic_coefficient>=0", "Nonnegative Onsager coefficient, r=K_r G.");
  p.addRequiredRangeCheckedParam<Real>("permeability", "permeability>0", "Isotropic intrinsic permeability.");
  p.addRequiredRangeCheckedParam<Real>("viscosity", "viscosity>0", "Water dynamic viscosity.");
  p.addRangeCheckedParam<Real>("local_tolerance", 1e-12, "local_tolerance>0 & local_tolerance<1e-6", "Scaled rate residual tolerance.");
  p.addRangeCheckedParam<Real>("relative_resistance_floor", 1e-12, "relative_resistance_floor>0 & relative_resistance_floor<1", "Minimum corrected resistance divided by uncorrected resistance.");
  return p;
}

ADReactingTransportMaterial::ADReactingTransportMaterial(const InputParameters & p)
  : Material(p),
    _J(getADMaterialProperty<Real>("solid_reference_J")),
    _Finv(getADMaterialProperty<RankTwoTensor>("solid_reference_F_inv")),
    _phi(getADMaterialProperty<Real>("rbc_phi_w")),
    _phi_B(getADMaterialProperty<Real>("rbc_phi_B")),
    _rho(getADMaterialProperty<Real>("rbc_rho_w")),
    _total_density(getADMaterialProperty<Real>("rbc_total_density")),
    _gradp(adCoupledGradient("equivalent_pressure")),
    _gradtau(adCoupledGradient("transfer_potential")),
    _prescribed_velocity(getParam<RealVectorValue>("prescribed_skeleton_velocity")),
    _gravity(getParam<RealVectorValue>("gravity")),
    _acceleration(getParam<RealVectorValue>("water_acceleration")),
    _Kr(getParam<Real>("kinetic_coefficient")),
    _permeability(getParam<Real>("permeability")),
    _viscosity(getParam<Real>("viscosity")),
    _tol(getParam<Real>("local_tolerance")),
    _resistance_floor(getParam<Real>("relative_resistance_floor")),
    _nu{{-getParam<Real>("reactant_mass_fraction"), 1., getParam<Real>("reactant_mass_fraction") - 1.}},
    _flux(declareADProperty<RealVectorValue>("rbt_reference_water_flux")),
    _relative_velocity(declareADProperty<RealVectorValue>("rbt_relative_velocity")),
    _momentum(declareADProperty<RealVectorValue>("rbt_current_momentum_insertion")),
    _force(declareADProperty<RealVectorValue>("rbt_current_volume_force"))
{
  unsigned i = 0;
  for (const auto & s : {std::string("A"), std::string("B"), std::string("w")})
  {
    _mu[i] = &getADMaterialProperty<Real>("rbc_mu_" + s);
    _psi[i++] = &getADMaterialProperty<Real>("rbc_psi_" + s);
    _scalar["source_" + s] = &declareADProperty<Real>("rbt_source_" + s);
    _scalar["ell_" + s] = &declareADProperty<Real>("rbt_ell_" + s);
  }
  for (const auto & s : {"rate", "G", "affinity", "dissipation", "resistance", "resistance_ratio", "rate_error", "rate_derivative", "gauge_source", "water_tau_rate", "source_sum"})
    _scalar[s] = &declareADProperty<Real>("rbt_" + std::string(s));
  for (unsigned i = 0; i < 3; ++i)
    for (const auto & field : {"flux", "relative_velocity", "momentum"})
      _scalar[std::string(field) + "_" + std::to_string(i)] =
          &declareADProperty<Real>("rbt_" + std::string(field) + "_" + std::to_string(i));
  if (coupledComponents("displacements") > 3)
    paramError("displacements", "At most three skeleton components are supported.");
  if (isCoupled("displacements") && isParamSetByUser("prescribed_skeleton_velocity"))
    paramError("prescribed_skeleton_velocity", "Choose displacement velocity or prescribed velocity, not both.");
  if (_fe_problem.isTransient())
    for (unsigned s = 0; s < coupledComponents("displacements"); ++s)
      _velocity.push_back(&adCoupledDot("displacements", s));
}

void
ADReactingTransportMaterial::computeQpProperties()
{
  using MetaPhysicL::raw_value;
  if (_Kr > 0. && !(raw_value(_phi_B[_qp]) > 0.))
    mooseError(name(), ": reacting kinetics requires a positive product reference phase.");
  const ADReal phi = _phi[_qp], rho = phi * _rho[_qp];
  if (!(raw_value(phi) > 0. && raw_value(rho) > 0.))
    mooseError(name(), ": requires positive water fraction and bulk density.");
  ADRealVectorValue vS(_prescribed_velocity);
  if (isCoupled("displacements"))
    vS.zero();
  for (unsigned i = 0; i < _velocity.size(); ++i)
    vS(i) = (*_velocity[i])[_qp];
  const ADRealVectorValue gradtau = _Finv[_qp].transpose() * _gradtau[_qp];
  const ADRealVectorValue t = gradtau - vS;
  const ADRealVectorValue f0 = rho * (_gravity - _acceleration) -
                              phi * (_Finv[_qp].transpose() * _gradp[_qp]);
  const ADReal D = phi * phi * _viscosity / _permeability;
  ADReal affinity = 0.;
  for (unsigned s = 0; s < 3; ++s)
    affinity -= _nu[s] * (*_mu[s])[_qp];
  ADReal r = 0., resistance{}, G{}, residual{}, derivative{};
  ADRealVectorValue d;
  auto evaluate = [&]() {
    resistance = D + _nu[2] * r;
    d = (f0 + _nu[2] * r * t) / resistance;
    G = affinity - _nu[2] * (d * t - 0.5 * (d * d));
    residual = r - _Kr * G;
    const ADRealVectorValue difference = t - d;
    derivative = 1. + _Kr * _nu[2] * _nu[2] * (difference * difference) / resistance;
  };
  evaluate();
  const Real scale = std::max({1e-30, std::abs(raw_value(_Kr * affinity)), std::abs(raw_value(_Kr * G))});
  bool converged = false;
  for (unsigned iteration = 0; iteration < 100; ++iteration)
  {
    evaluate();
    const Real old_norm = std::abs(raw_value(residual)) / scale;
    const ADReal step = residual / derivative;
    if (old_norm < _tol)
    {
      // Preserve outer derivatives even when zero rate is the initial root.
      r -= step;
      converged = true;
      break;
    }
    const ADReal previous = r;
    bool accepted = false;
    for (Real alpha = 1.; alpha >= 1e-12; alpha *= 0.5)
    {
      r = previous - alpha * step;
      if (raw_value(D + _nu[2] * r) <= _resistance_floor * raw_value(D))
        continue;
      evaluate();
      if (std::abs(raw_value(residual)) / scale < old_norm)
      {
        accepted = true;
        break;
      }
    }
    if (!accepted)
      mooseError(name(), ": rate-flux solve has no resolved interior positive-resistance root.");
  }
  evaluate();
  if (!converged || !(raw_value(resistance) > _resistance_floor * raw_value(D)))
    mooseError(name(), ": rate-flux solve failed its convergence or resistance condition.");
  _relative_velocity[_qp] = d;
  _flux[_qp] = _J[_qp] * rho * (_Finv[_qp] * d);
  _momentum[_qp] = -_nu[2] * r * d;
  _force[_qp] = _momentum[_qp] + _total_density[_qp] * _gravity;
  auto set = [&](const std::string & key, const ADReal & value) { (*_scalar.at(key))[_qp] = value; };
  for (unsigned s = 0; s < 3; ++s)
  {
    const std::string phase = s == 0 ? "A" : (s == 1 ? "B" : "w");
    set("source_" + phase, _J[_qp] * _nu[s] * r);
    set("ell_" + phase, (*_mu[s])[_qp] - (*_psi[s])[_qp] +
                           (s == 2 ? ADReal(d * t - 0.5 * (d * d)) : ADReal(0.)));
    set("flux_" + std::to_string(s), _flux[_qp](s));
    set("relative_velocity_" + std::to_string(s), d(s));
    set("momentum_" + std::to_string(s), _momentum[_qp](s));
  }
  set("rate", r);
  set("G", G);
  set("affinity", affinity);
  set("dissipation", r * G);
  set("resistance", resistance);
  set("resistance_ratio", resistance / D);
  set("rate_error", residual / scale);
  set("rate_derivative", derivative);
  set("gauge_source", 0.5 * (vS * vS));
  set("water_tau_rate", 0.5 * (vS * vS) + d * gradtau);
  set("source_sum", _J[_qp] * (_nu[0] + _nu[1] + _nu[2]) * r);
}
