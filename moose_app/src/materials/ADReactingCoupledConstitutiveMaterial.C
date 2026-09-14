//* SPDX-License-Identifier: LGPL-2.1-or-later
#include "ADReactingCoupledConstitutiveMaterial.h"
#include "metaphysicl/raw_type.h"
#include <cmath>

registerMooseObject("ReactingBiotADApp", ADReactingCoupledConstitutiveMaterial);

namespace
{
template <typename T>
T commonEnergy(const T & J,
               const T & Ihat,
               const T & p,
               const std::array<T, 2> & m,
               const std::array<T, 2> & z,
               const std::array<Real, 2> & K,
               const std::array<Real, 2> & Ksk,
               const std::array<Real, 2> & phi0,
               const std::array<Real, 2> & shear,
               const std::array<Real, 2> & chemical,
               const std::array<Real, 2> & rho0,
               Real h,
               unsigned phases)
{
  using std::exp;
  using std::log;
  T energy = -p * J;
  for (unsigned s = 0; s < phases; ++s)
  {
    const T y = J * z[s];
    const T q = -Ksk[s] * log(J) / (phi0[s] * J);
    energy += m[s] * K[s] * (y * log(y) - y + 1.) + m[s] * q * y +
              m[s] * K[s] * (exp(-q / K[s]) - 1.) +
              0.5 * Ksk[s] * log(J) * log(J) + p * m[s] * y +
              0.5 * m[s] / phi0[s] * shear[s] * (Ihat - 3.) +
              m[s] * rho0[s] * chemical[s];
  }
  if (phases == 2)
    energy += 0.5 * J * h * m[0] * m[1] * (z[0] - z[1]) * (z[0] - z[1]);
  return energy;
}
}

InputParameters
ADReactingCoupledConstitutiveMaterial::validParams()
{
  auto p = Material::validParams();
  p.addClassDescription("Coupled common-energy allocation, frozen Biot tangents, stress, "
                        "water storage and constrained chemical potentials for seeded A+B+w.");
  p.addRequiredCoupledVar("equivalent_pressure", "Compression-positive equivalent pressure.");
  p.addRequiredCoupledVar("reactant_mass", "Reference mass of A.");
  p.addRequiredCoupledVar("product_mass", "Reference mass of B.");
  p.addParam<MaterialPropertyName>("deformation_gradient_name", "solid_reference_F", "F.");
  p.addParam<MaterialPropertyName>("jacobian_name", "solid_reference_J", "det F.");
  p.addParam<MaterialPropertyName>("inverse_deformation_gradient_name", "solid_reference_F_inv", "Inverse F.");
  for (const auto & s : {std::string("A"), std::string("B")})
  {
    p.addRequiredRangeCheckedParam<Real>("rho0_" + s, "rho0_" + s + ">0", "Intrinsic reference density.");
    p.addRequiredRangeCheckedParam<Real>("phi0_" + s, "phi0_" + s + ">0 & phi0_" + s + "<1", "Fixed reference solid fraction; also positive in inactive verification mode.");
    p.addRequiredRangeCheckedParam<Real>("K_" + s, "K_" + s + ">0", "Intrinsic bulk modulus.");
    p.addRangeCheckedParam<Real>("Ksk_" + s, 0., "Ksk_" + s + ">=0", "Reference contact stiffness.");
    p.addRangeCheckedParam<Real>("G_" + s, 0., "G_" + s + ">=0", "Reference contribution to shear modulus.");
    p.addParam<Real>("chemical_" + s, 0., "Constant phase-specific chemical energy.");
  }
  p.addRangeCheckedParam<Real>("coupling_modulus", 0., "coupling_modulus>=0", "Allocation coupling h.");
  p.addRequiredRangeCheckedParam<Real>("water_density0", "water_density0>0", "Reference intrinsic water density.");
  p.addRequiredRangeCheckedParam<Real>("water_bulk_modulus", "water_bulk_modulus>0", "Exponential water EOS modulus.");
  p.addRangeCheckedParam<Real>("water_fraction_floor", 1e-8, "water_fraction_floor>0 & water_fraction_floor<1", "Interior saturation boundary, rejected without clipping.");
  p.addRangeCheckedParam<Real>("local_tolerance", 1e-12, "local_tolerance>0 & local_tolerance<1e-6", "Dimensionless allocation residual tolerance.");
  p.addParam<bool>("single_solid_verification", false, "Explicit reaction-off B-inactive reduction; no phase transition.");
  return p;
}

ADReactingCoupledConstitutiveMaterial::ADReactingCoupledConstitutiveMaterial(const InputParameters & p)
  : Material(p),
    _F(getADMaterialProperty<RankTwoTensor>("deformation_gradient_name")),
    _J(getADMaterialProperty<Real>("jacobian_name")),
    _Finv(getADMaterialProperty<RankTwoTensor>("inverse_deformation_gradient_name")),
    _p(adCoupledValue("equivalent_pressure")),
    _mass{{&adCoupledValue("reactant_mass"), &adCoupledValue("product_mass")}},
    _h(getParam<Real>("coupling_modulus")),
    _rhow0(getParam<Real>("water_density0")),
    _Kw(getParam<Real>("water_bulk_modulus")),
    _water_floor(getParam<Real>("water_fraction_floor")),
    _tol(getParam<Real>("local_tolerance")),
    _single_solid(getParam<bool>("single_solid_verification")),
    _P(declareADProperty<RankTwoTensor>("rbc_first_piola")),
    _Pdouble(declareADProperty<RankTwoTensor>("rbc_double_prime_first_piola"))
{
  unsigned i = 0;
  for (const auto & s : {std::string("A"), std::string("B")})
  {
    _rho0[i] = getParam<Real>("rho0_" + s);
    _phi0[i] = getParam<Real>("phi0_" + s);
    _K[i] = getParam<Real>("K_" + s);
    _Ksk[i] = getParam<Real>("Ksk_" + s);
    _G[i] = getParam<Real>("G_" + s);
    _chemical[i++] = getParam<Real>("chemical_" + s);
    for (const auto & field : {"z", "Jbar", "rho", "vbar", "phi", "a", "Bbar", "z_J", "z_p", "mu", "psi", "residual"})
      _scalar[std::string(field) + "_" + s] = &declareADProperty<Real>("rbc_" + std::string(field) + "_" + s);
  }
  for (const auto & field : {"B", "phi_w", "rho_w", "M_w", "V_w", "mu_w", "psi_w", "energy", "solid_energy", "sigma_mean", "K_AA", "K_AB", "K_BB", "hessian_determinant", "M_w_J", "M_w_p", "allocation_error"})
    _scalar[field] = &declareADProperty<Real>("rbc_" + std::string(field));
  _scalar["total_density"] = &declareADProperty<Real>("rbc_total_density");
}

void
ADReactingCoupledConstitutiveMaterial::computeQpProperties()
{
  using MetaPhysicL::raw_value;
  const ADReal J = _J[_qp], p = _p[_qp];
  const unsigned phases = _single_solid ? 1 : 2;
  if (!(raw_value(J) > 0.))
    mooseError(name(), ": requires positive J.");
  if (_single_solid && raw_value((*_mass[1])[_qp]) != 0.)
    mooseError(name(), ": inactive verification phase B must have exactly zero mass.");
  std::array<ADReal, 2> m{}, z{{1., 1.}}, q{}, qJ{}, R{}, zJ{}, zp{};
  for (unsigned s = 0; s < phases; ++s)
  {
    m[s] = (*_mass[s])[_qp] / _rho0[s];
    if (!(raw_value(m[s]) > 0.))
      mooseError(name(), ": requires positive active phase mass; disappearance is outside this model.");
    q[s] = -_Ksk[s] * log(J) / (_phi0[s] * J);
    qJ[s] = -_Ksk[s] * (1. - log(J)) / (_phi0[s] * J * J);
    z[s] = exp(-(p + q[s]) / _K[s]) / J;
  }
  const ADReal coupling = _h * m[0] * m[1];
  ADReal a{}, b{}, c{}, determinant{};
  auto evaluate = [&]() {
    for (unsigned s = 0; s < phases; ++s)
      R[s] = m[s] * (_K[s] * log(J * z[s]) + p + q[s]) +
             coupling * (z[s] - z[1 - s]);
    a = m[0] * _K[0] / z[0] + coupling;
    b = -coupling;
    c = phases == 2 ? ADReal(m[1] * _K[1] / z[1] + coupling) : ADReal(1.);
    determinant = a * c - b * b;
  };
  auto norm = [&]() {
    Real n = 0.;
    for (unsigned s = 0; s < phases; ++s)
      n = std::max(n, std::abs(raw_value(R[s] / (m[s] * _K[s]))));
    return n;
  };
  bool converged = false;
  for (unsigned iteration = 0; iteration < 60; ++iteration)
  {
    evaluate();
    const Real old_norm = norm();
    const std::array<ADReal, 2> step{{(c * R[0] - b * R[1]) / determinant,
                                     (a * R[1] - b * R[0]) / determinant}};
    // A final Newton correction at a converged value restores the complete
    // implicit outer derivative, including states initially at equilibrium.
    if (old_norm < _tol)
    {
      for (unsigned s = 0; s < phases; ++s)
        z[s] -= step[s];
      converged = true;
      break;
    }
    const auto previous = z;
    bool accepted = false;
    for (Real alpha = 1.; alpha >= 1e-10; alpha *= 0.5)
    {
      bool positive = true;
      for (unsigned s = 0; s < phases; ++s)
      {
        z[s] = previous[s] - alpha * step[s];
        positive = positive && raw_value(z[s]) > 0.;
      }
      if (!positive)
        continue;
      evaluate();
      if (norm() < old_norm)
      {
        accepted = true;
        break;
      }
    }
    if (!accepted)
      mooseError(name(), ": coupled allocation line search failed.");
  }
  if (!converged)
    mooseError(name(), ": coupled allocation did not converge.");
  evaluate();
  if (!(raw_value(a) > 0. && raw_value(determinant) > 0.))
    mooseError(name(), ": allocation Hessian is not positive definite.");
  std::array<ADReal, 2> load{};
  for (unsigned s = 0; s < phases; ++s)
    load[s] = m[s] * (_K[s] / J + qJ[s]);
  zJ = {{-(c * load[0] - b * load[1]) / determinant,
          -(a * load[1] - b * load[0]) / determinant}};
  zp = {{-(c * m[0] - b * m[1]) / determinant,
          -(a * m[1] - b * m[0]) / determinant}};
  const ADReal phi_w = 1. - m[0] * z[0] - m[1] * z[1];
  const ADReal B = phi_w - J * (m[0] * zJ[0] + m[1] * zJ[1]);
  if (!(raw_value(phi_w) >= _water_floor && raw_value(phi_w) < 1.))
    mooseError(name(), ": saturated water fraction outside declared interior domain.");
  const ADReal rho_w = _rhow0 * exp(p / _Kw);
  if (!(std::isfinite(raw_value(rho_w)) && raw_value(rho_w) > 0.))
    mooseError(name(), ": water EOS requires finite positive density.");
  auto set = [&](const std::string & key, const ADReal & value) { (*_scalar.at(key))[_qp] = value; };
  const ADReal Ihat = pow(J, -2. / 3.) * _F[_qp].doubleContraction(_F[_qp]);
  const ADReal energy = commonEnergy(J, Ihat, p, m, z, _K, _Ksk, _phi0, _G, _chemical, _rho0, _h, phases);
  std::array<ADReal, 2> volume_difference{};
  for (unsigned s = 0; s < phases; ++s)
    volume_difference[s] = exp(-q[s] / _K[s]) *
        expm1(-(p + _h * m[1 - s] * (z[s] - z[1 - s])) / _K[s]);
  // Envelope derivative after eliminating R_s=0. This equivalent expression
  // avoids subtracting intrinsic-modulus-sized terms at the unloaded state.
  ADReal mean = -p - 0.5 * coupling * (z[0] - z[1]) * (z[0] - z[1]);
  for (unsigned s = 0; s < phases; ++s)
    mean += _Ksk[s] * log(J) / J +
            m[s] * volume_difference[s] * qJ[s];
  ADReal shear = 0.;
  for (unsigned s = 0; s < 2; ++s)
  {
    const std::string suffix = s == 0 ? "_A" : "_B";
    const ADReal Bbar = s < phases ? ADReal(-J * zJ[s] / z[s]) : ADReal(0.);
    if (s < phases && !(raw_value(Bbar) >= -1e-10 && raw_value(Bbar) <= 1. + 1e-10))
      mooseError(name(), ": phase Biot coefficient outside declared [0,1] domain.");
    // Exact mass envelope derivative, simplified with R_s=0. Factoring the
    // difference of squares and using expm1 preserves small chemical forces.
    const ADReal mu = s < phases ? ADReal(_chemical[s] +
        (-_K[s] * volume_difference[s] +
         0.5 * _h * J * m[1 - s] * (z[1 - s] - z[s]) * (z[1 - s] + z[s]) +
         0.5 * _G[s] / _phi0[s] * (Ihat - 3.)) / _rho0[s]) : ADReal(0.);
    const ADReal y = J * z[s];
    set("z" + suffix, z[s]);
    set("Jbar" + suffix, y);
    set("rho" + suffix, _rho0[s] / y);
    set("vbar" + suffix, y / _rho0[s]);
    set("phi" + suffix, m[s] * z[s]);
    set("a" + suffix, 1. / z[s]);
    set("Bbar" + suffix, Bbar);
    set("z_J" + suffix, zJ[s]);
    set("z_p" + suffix, zp[s]);
    set("mu" + suffix, mu);
    // Assign each phase its contact and chemical energy and half of the pair
    // interaction. The mass-weighted phase sum is the complete solid energy.
    // Constituent potentials above differentiate that sum, including its
    // explicit mass dependence, rather than differentiating one phase alone.
    const ADReal psi = s < phases ? ADReal(
        (_K[s] * (y * log(y) - y + exp(-q[s] / _K[s])) + q[s] * y) / _rho0[s] +
        0.5 * _Ksk[s] * log(J) * log(J) / (m[s] * _rho0[s]) +
        _G[s] / (2. * _phi0[s] * _rho0[s]) * (Ihat - 3.) + _chemical[s] +
        0.25 * J * _h * m[1 - s] / _rho0[s] *
            (z[s] - z[1 - s]) * (z[s] - z[1 - s])) : ADReal(0.);
    set("psi" + suffix, psi);
    set("residual" + suffix, R[s]);
    if (s < phases)
      shear += m[s] / _phi0[s] * _G[s];
  }
  const ADReal water_v = 1. / rho_w, water_v0 = 1. / _rhow0;
  const ADReal psi_w = _Kw * (water_v * log(water_v / water_v0) - water_v + water_v0);
  set("B", B);
  set("phi_w", phi_w);
  set("rho_w", rho_w);
  set("total_density", (m[0] * _rho0[0] + m[1] * _rho0[1]) / J + phi_w * rho_w);
  set("M_w", J * phi_w * rho_w);
  set("V_w", J * phi_w);
  set("mu_w", psi_w + p * water_v);
  set("psi_w", psi_w);
  set("energy", energy);
  set("solid_energy", energy + p * J * phi_w);
  set("sigma_mean", mean);
  set("K_AA", a);
  set("K_AB", b);
  set("K_BB", phases == 2 ? c : ADReal(0.));
  set("hessian_determinant", determinant);
  set("M_w_J", rho_w * B);
  set("M_w_p", J * rho_w * (phi_w / _Kw - m[0] * zp[0] - m[1] * zp[1]));
  set("allocation_error", norm());
  const auto FiT = _Finv[_qp].transpose();
  _P[_qp] = mean * J * FiT + shear * pow(J, -2. / 3.) *
             (_F[_qp] - _F[_qp].doubleContraction(_F[_qp]) / 3. * FiT);
  _Pdouble[_qp] = _P[_qp] + B * p * J * FiT;
}
