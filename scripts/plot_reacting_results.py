#!/usr/bin/env python3
"""Render the verified reacting histories and refinement studies for the paper."""
from pathlib import Path
import sys
import csv
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
plt.rcParams.update({'font.family':'serif','font.size':9,'mathtext.fontset':'cm',
    'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.7,
    'savefig.bbox':'tight','pdf.fonttype':42})


def save(fig, name):
    for suffix in ['pdf','png']:
        fig.savefig(ROOT/'figures'/f'{name}.{suffix}',dpi=200)
    plt.close(fig)


def compression():
    with (ROOT/'validation/reacting_finite_deformation_history.csv').open() as f:
        raw=list(csv.DictReader(f))
    fig,axes=plt.subplots(2,2,figsize=(6.7,4.6),sharex=True,layout='constrained')
    controls=[('drained_reaction_off','Drained, reaction off','#247798','--'),
              ('drained_reacting','Drained, reacting','#247798','-'),
              ('sealed_reaction_off','Sealed, reaction off','#bf692c','--'),
              ('sealed_reacting','Sealed, reacting','#bf692c','-')]
    for name,label,color,style in controls:
        rows=[r for r in raw if r['case']==name]
        t=np.array([float(r['time']) for r in rows])
        for ax,key in zip(axes.flat,['p_E','M_w','B','M_B']):
            ax.plot(t,[float(r[key]) for r in rows],label=label,color=color,ls=style,lw=1.5)
    for ax,label,letter in zip(axes.flat,[r'Mean pressure $\bar p_E$',r'Mean fluid mass $M_f$',
                                         r'Mean coefficient $B^{\mathrm{fr}}$',r'Mean product mass $M_B$'],'abcd'):
        ax.axvspan(0,.5,color='.93',zorder=-2)
        ax.set_ylabel(label); ax.set_title(f'({letter})',loc='left',fontsize=9)
        ax.set_xlim(0,1.5); ax.grid(alpha=.16)
    for ax in axes[-1]: ax.set_xlabel('Time')
    handles,labels=axes[0,0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='outside upper center',ncol=2,frameon=False)
    save(fig,'reacting_finite_compression')


def convergence():
    mms=json.loads((ROOT/'validation/reacting_mms_verification.json').read_text())
    sealed=json.loads((ROOT/'validation/sealed_reaction_verification.json').read_text())
    if mms['status']!='passed' or sealed['status']!='passed':
        raise RuntimeError('Convergence figures require passing reports')
    fig,axes=plt.subplots(1,2,figsize=(6.7,2.8),layout='constrained')
    n=np.array([r['elements'] for r in mms['refinements']])
    for key,label,marker in [('u',r'$u$','o'),('p_E',r'$\bar p_E$','s'),('M_A',r'$M_A$','^'),
                              ('M_B',r'$M_B$','v'),('tau',r'$\tau$','x')]:
        axes[0].loglog(n,[r[f'error_{key}'] for r in mms['refinements']],marker=marker,label=label,ms=4)
    axes[0].loglog(n,3e-4*(8/n)**2,'k:',lw=1,label=r'$O(h^2)$')
    axes[0].set_xlabel('Elements');axes[0].set_ylabel(r'$L^2$ field error')
    axes[0].set_xticks(n,n);axes[0].legend(ncol=2,frameon=False,fontsize=8)
    dt=np.array([r['dt'] for r in sealed['refinements']])
    error=np.array([r['progress_error'] for r in sealed['refinements']])
    axes[1].loglog(dt,error,'o-',color='#247798',ms=4,label='Product mass')
    axes[1].loglog(dt,1.5*error[0]*dt/dt[0],'k:',lw=1,label=r'$O(\Delta t)$')
    axes[1].set_xlabel(r'Time step $\Delta t$');axes[1].set_ylabel(r'Error in $\mathcal{C}_B$')
    axes[1].set_xticks(dt,[f'{v:g}' for v in dt])
    axes[1].legend(frameon=False)
    for ax,letter in zip(axes,'ab'):
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.grid(alpha=.16,which='both');ax.set_title(f'({letter}) '+('Spatial refinement' if letter=='a' else 'Temporal refinement'),loc='left',fontsize=9)
    save(fig,'reacting_convergence')



def reaction_biot():
    sys.path.insert(0,str(ROOT/'validation/scripts'))
    from check_reaction_biot_path import reference, phase_difference, MASS0, RHO
    report=json.loads((ROOT/'validation/reaction_biot_path_verification.json').read_text())
    if report['status']!='passed':
        raise RuntimeError('Coefficient figures require passing verification')
    production=np.linspace(0.,800.,161)
    curves={}
    for J,coupling in [(1.,0.),(.85,5e10),(1.,5e10),(1.1,5e10)]:
        values=[]
        for C in production:
            masses=MASS0+np.array([-.8,1.])*C
            volume=reference(J,0.,masses,coupling)
            phi=masses/RHO*volume/J
            phase=phase_difference(J,0.,masses,coupling,1e-4)
            values.append([*phi,1.-sum(phi),*phase,1.-np.dot(phi,1.-phase)])
        curves[J,coupling]=np.array(values)
    def markers(J=1.,coupling=5e10):
        return [r for r in report['states'] if r['J']==J and r['p_E_Pa']==0. and r['coupling_Pa']==coupling]
    fig,axes=plt.subplots(2,2,figsize=(6.7,4.9),layout='constrained')
    colors=['#247798','#bf692c','#666666']
    center=curves[1.,5e10]
    for i,(key,label,color) in enumerate(zip(['phi_A','phi_B','phi_w'],[r'$\phi_A$',r'$\phi_B$',r'$\phi_f$'],colors)):
        axes[0,0].plot(production,center[:,i],label=label,color=color)
        axes[0,0].plot([r['C_B_kg_m3'] for r in markers()],[r[key] for r in markers()],
                       'o',color=color,ms=3,mfc='white')
    for i,(key,label,color) in enumerate(zip(['Bbar_A','Bbar_B'],[r'$\bar B_A^{\mathrm{fr}}$',r'$\bar B_B^{\mathrm{fr}}$'],colors)):
        axes[0,1].plot(production,center[:,3+i],label=label,color=color)
        axes[0,1].plot(production,curves[1.,0.][:,3+i],'--',color=color,lw=1)
        axes[0,1].plot([r['C_B_kg_m3'] for r in markers()],[r[key] for r in markers()],
                       'o',color=color,ms=3,mfc='white')
    for J,color in zip([.85,1.,1.1],['#bf692c','#247798','#588553']):
        axes[1,0].plot(production,curves[J,5e10][:,5],label=f'$J={J:g}$',color=color)
        axes[1,0].plot([r['C_B_kg_m3'] for r in markers(J)],[r['B'] for r in markers(J)],
                       'o',color=color,ms=3,mfc='white')
    axes[1,0].plot(production,curves[1.,0.][:,5],'--',color='.35',lw=1,label='$J=1$, $h=0$')
    amount=-np.sum((center[:,:2]-center[0,:2])*(1.-center[0,3:5]),axis=1)
    tangent=np.sum(center[:,:2]*(center[:,3:5]-center[0,3:5]),axis=1)
    for y,label,color in [(amount,'Phase fractions',colors[0]),(tangent,'Phase tangents',colors[1]),
                           (center[:,5]-center[0,5],'Total change','.2')]:
        axes[1,1].plot(production,y,label=label,color=color)
    axes[1,1].axhline(0,color='.7',lw=.6)
    for ax,title,ylabel in zip(axes.flat,['(a) Phase amounts, $J=1$','(b) Phase response, $J=1$',
                                         '(c) Aggregate response','(d) Reaction contributions, $J=1$'],
                                   ['Volume fraction','Phase coefficient',r'$B^{\mathrm{fr}}$',
                                    r'$B^{\mathrm{fr}}(\mathcal{C}_B)-B^{\mathrm{fr}}(0)$']):
        ax.set_title(title,loc='left',fontsize=9);ax.set_ylabel(ylabel)
        ax.set_xlabel(r'Product formation $\mathcal{C}_B$ [kg m$^{-3}$]')
        ax.set_xlim(0,800);ax.set_xticks([0,200,400,600,800]);ax.grid(alpha=.16)
        ax.legend(frameon=False,fontsize=8)
    save(fig,'reaction_biot_path')

    fig,axes=plt.subplots(1,2,figsize=(6.7,2.8),layout='constrained')
    steps=np.array([r['step'] for r in report['refinements']])
    errors=np.array([r['maximum_phase_error'] for r in report['refinements']])
    axes[0].loglog(steps,errors,'o-',ms=4,color=colors[0],label='Maximum phase error')
    axes[0].loglog(steps,1.5*errors[0]*(steps/steps[0])**2,'k:',label=r'$O(\epsilon_J^2)$')
    axes[0].set_xlabel(r'Volume perturbation $\epsilon_J$');axes[0].set_ylabel('Absolute coefficient error')
    axes[0].set_xticks([1e-4,2e-4,4e-4,8e-4], [r'$10^{-4}$',r'$2\,10^{-4}$',r'$4\,10^{-4}$',r'$8\,10^{-4}$'])
    axes[0].xaxis.set_minor_formatter(NullFormatter())
    axes[0].legend(frameon=False,fontsize=8)
    for J,color in zip([.85,1.,1.1],['#bf692c','#247798','#588553']):
        rows=markers(J)
        axes[1].semilogy([r['C_B_kg_m3'] for r in rows],
                         [abs(r['B']-r['pressure_stress_B']) for r in rows],
                         'o-',ms=3,color=color,label=f'$J={J:g}$')
    axes[1].set_xlabel(r'Product formation $\mathcal{C}_B$ [kg m$^{-3}$]')
    axes[1].set_ylabel('Absolute coefficient error');axes[1].legend(frameon=False,fontsize=8)
    for ax,title in zip(axes,['(a) Frozen phase tangents','(b) Aggregate from stress perturbations']):
        ax.set_title(title,loc='left',fontsize=9);ax.grid(alpha=.16,which='both')
    save(fig,'reaction_biot_verification')


if __name__=='__main__':
    compression();convergence();reaction_biot()
