"""Independent numerical constitutive oracle for manufactured reference fields.

Uses scipy's logarithmic hybrid allocation solve and bracketed scalar kinetics,
and direct partial derivatives of the unreduced energy. No application code or
automatic differentiation is imported. Constants match the dimensionless
verification decks, not a calibration to a mineral experiment.
"""
import numpy as np
from scipy.optimize import root, brentq

RHO = np.array([2.7, 3.2])
PHI0 = np.array([.45, .05])
K = np.array([10., 30.])
KSK = np.array([1.5, .6])
SHEAR = np.array([1., .2])
NU = np.array([-.8, 1., -.2])


def constitutive(J, p, masses, p_X=0., tau_X=0., velocity=0., kr=.2, permeability=.5):
    m = np.asarray(masses) / RHO
    q = -KSK * np.log(J) / (PHI0 * J)
    q_J = -KSK * (1. - np.log(J)) / (PHI0 * J**2)
    coupling = 50. * m[0] * m[1]
    def residual(logz):
        z = np.exp(logz)
        return (m * (K * (np.log(J) + logz) + p + q) + coupling * (z - z[::-1])) / (m * K)
    answer = root(residual, -(p + q) / K - np.log(J), tol=1e-11)
    if np.max(np.abs(residual(answer.x))) > 2e-12:
        raise AssertionError(f'Allocation oracle failed: {answer.message}')
    z = np.exp(answer.x)
    y = J * z
    phi = m * z
    phi_w = 1. - sum(phi)
    rho_w = np.exp(p / 2.2)
    if phi_w <= 1e-8:
        raise AssertionError('Oracle outside saturated interior')
    Ihat = J**(-2/3) * (J*J + 2.)
    mean = -p + np.sum(m * (K * z * np.log(y) + (q + J*q_J) * z -
                            np.exp(-q/K) * q_J + p*z) + KSK * np.log(J)/J) + .5*coupling*(z[0]-z[1])**2
    shear = np.sum(m / PHI0 * SHEAR)
    P = mean + shear * J**(-2/3) * (J - (J*J+2.)/(3.*J))
    mu_s = (K * (y*np.log(y)-y+1.) + (p+q)*y + K*np.expm1(-q/K) +
            .5*J*50.*m[::-1]*(z[0]-z[1])**2 + .5*SHEAR/PHI0*(Ihat-3.)) / RHO + [1., 0.]
    mu_w = 2.2 * (1. - 1./rho_w)
    affinity = -NU @ np.r_[mu_s, mu_w]
    rho = phi_w*rho_w
    D = phi_w**2/permeability
    t = tau_X/J-velocity
    force = -phi_w*p_X/J
    def generalized_work(rate):
        return affinity - .5*NU[2]*t*t + .5*NU[2]*(force-D*t)**2/(D+NU[2]*rate)**2
    rate = brentq(lambda r: r-kr*generalized_work(r), -100., (1.-1e-10)*D/-NU[2], xtol=1e-14)
    d = (force+NU[2]*rate*t)/(D+NU[2]*rate)
    W = rho*d  # J F^{-1}_{xx}=1 for F=diag(J,1,1)
    momentum = -NU[2]*rate*d
    return dict(P=P, W=W, rate=rate, J=J, momentum=momentum,
                water_mass=J*phi_w*rho_w, phi_w=phi_w,
                resistance_ratio=(D+NU[2]*rate)/D)


def manufactured_state(x):
    pi = np.pi
    return constitutive(J=1.+.03*pi*np.cos(pi*x), p=.03+.01*np.cos(pi*x),
                        masses=[1.215+.02*np.sin(pi*x), .16+.01*np.cos(pi*x)],
                        p_X=-.01*pi*np.sin(pi*x), tau_X=.02*pi*np.cos(pi*x), velocity=.04)
