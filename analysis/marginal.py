"""Marginal power, widths and angular integrals. Functions archived on 2026-09-29."""

from __future__ import annotations

import numpy as np
from scipy.signal import find_peaks


def marginal(ux,uy,I,n=4097,edge='constant'):
    t=np.linspace(-np.pi/2,np.pi/2,n);st=np.sin(t);p=np.zeros(len(ux))
    for i,u in enumerate(ux):
        a=np.sqrt(max(0,1-u*u));good=abs(uy)<a
        if good.sum()<2:continue
        y=uy[good];v=I[i,good]
        if edge=='zero':y=np.r_[-a,y,a];v=np.r_[0,v,0]
        p[i]=np.trapezoid(np.interp(a*st,y,v),t)
    return p


def peak(x,p,idx=None):
    k=int(np.argmax(p)) if idx is None else int(idx);u=float(x[k]);height=float(p[k]);accepted=False;reason='insufficient samples';off=0
    if 2<=k<len(x)-2 and np.all(p[k-2:k+3]>0):
        h=x[1]-x[0];a,b,c=np.polyfit(np.arange(-2,3),np.log(p[k-2:k+3]),2);off=-b/(2*a) if a else np.inf
        if a<0 and abs(off)<=1:u=float(x[k]+off*h);height=float(np.exp(c+b*off+a*off*off));accepted=True;reason='negative curvature and offset <= one cell'
        else:reason='curvature or displacement rejection'
    return dict(index=k,ux=u,theta_deg=float(np.degrees(np.arcsin(u))),height=height,grid_ux=float(x[k]),fit_accepted=accepted,fit_reason=reason,offset_cells=off)


def crossing(x,p,k,direction,half):
    i=k
    while 0<=i+direction<len(p) and p[i+direction]>=half:i+=direction
    j=i+direction
    if j<0 or j>=len(p):return None
    return float(x[i]+(half-p[i])*(x[j]-x[i])/(p[j]-p[i]))


def metrics(ux,uy,I):
    p=marginal(ux,uy,I);pk=peak(ux,p);k=pk['index'];uL=crossing(ux,p,k,-1,.5*pk['height']);uR=crossing(ux,p,k,1,.5*pk['height'])
    local,_=find_peaks(p);mins,_=find_peaks(-p);left=mins[mins<k];right=mins[mins>k];sll=None;sllreason='No two flanking local minima';l=r=None
    if left.size and right.size:
        l=int(left[-1]);r=int(right[0]);outside=local[(local<l)|(local>r)]
        if outside.size:sll=10*np.log10(max(peak(ux,p,j)['height'] for j in outside)/pk['height']);sllreason='Largest independent local maximum outside first flanking minima'
        else:sllreason='No independent outside maximum'
    allpeaks=[peak(ux,p,j) for j in local];near=[q for q in allpeaks if q['index']!=k and 10*np.log10(q['height']/pk['height'])>=-.5]
    connected=[q for q in near if uL is not None and uR is not None and uL<=q['ux']<=uR]
    imax=np.unravel_index(np.nanargmax(I),I.shape);gx=float(ux[imax[0]]);gy=float(uy[imax[1]]);gz=np.sqrt(1-gx*gx-gy*gy)
    m=dict(theta_x_power_deg=pk['theta_deg'],peak=pk,uL=uL,uR=uR,FWHM_x_deg=None if uL is None or uR is None else float(np.degrees(np.arcsin(uR)-np.arcsin(uL))),width_type='connected_multimodal_halfheight_width' if connected else 'single_peak_connected_halfheight_width',SLL_x_dB=sll,SLL_reason=sllreason,flanking_minima_indices=[l,r],near_equal_peaks=near,all_longitudinal_peaks=allpeaks,global_peak_grid=dict(ux=gx,uy=gy,uz=gz,theta_total_deg=float(np.degrees(np.arccos(gz))),phi_deg=float(np.degrees(np.arctan2(gy,gx))),theta_x_deg=float(np.degrees(np.arcsin(gx))),theta_y_deg=float(np.degrees(np.arcsin(gy))),indices=imax,intensity=float(I[imax])))
    iy=int(np.argmin(abs(uy)));center=peak(ux,I[:,iy])
    transverse,_=find_peaks(I[imax[0],:]);transverse=sorted(transverse,key=lambda j:I[imax[0],j],reverse=True)
    m.update(theta_x_xz_deg=center['theta_deg'],center_cut_peak=center,center_cut_actual_uy=float(uy[iy]),transverse_peaks_at_global_ux=[dict(uy=float(uy[j]),theta_y_deg=float(np.degrees(np.arcsin(uy[j]))),relative_dB=float(10*np.log10(I[imax[0],j]/I[imax]))) for j in transverse if I[imax[0],j]>0])
    return m,p


def integral_window(x,p,l,r):
    good=(x>l)&(x<r);xx=np.r_[l,x[good],r];pp=np.r_[np.interp(l,x,p),p[good],np.interp(r,x,p)];return float(np.trapezoid(pp,xx))
