"""Peak localization on one- and two-dimensional grids. Functions archived on 2026-09-09."""

from __future__ import annotations

import numpy as np
from scipy.signal import find_peaks
from scipy.ndimage import maximum_filter


def peak1(x,p,i=None):
    if i is None:i=int(np.argmax(p))
    u=float(x[i]);fit=False;offset=0.;rmse=None
    if 2<=i<len(x)-2 and np.all(p[i-2:i+3]>0):
        s=np.arange(-2,3);z=np.log(p[i-2:i+3]/p[i]);c=np.polyfit(s,z,2)
        off=-c[1]/(2*c[0])
        if c[0]<0 and abs(off)<=1:
            u=float(x[i]+off*(x[i+1]-x[i]));fit=True;offset=float(off)
            rmse=float(np.sqrt(np.mean((np.polyval(c,s)-z)**2)))
    return dict(ux_grid=float(x[i]),ux_peak=u,theta_x_deg=float(np.degrees(np.arcsin(u))),
                grid_intensity=float(p[i]),refined=fit,offset_cells=offset,fit_log_rmse=rmse)


def peaks1(x,p):
    ids=find_peaks(p)[0];ids=ids[np.argsort(p[ids])[::-1]]
    return [dict(peak1(x,p,int(i)),relative_db=float(10*np.log10(p[i]/np.max(p)))) for i in ids if p[i]>np.max(p)*1e-4]


def peak2(I,x,y,i,j):
    u=float(x[i]);v=float(y[j]);fit=False;rmse=None
    if 2<=i<len(x)-2 and 2<=j<len(y)-2 and np.all(I[i-2:i+3,j-2:j+3]>0):
        a,b=np.meshgrid(np.arange(-2,3),np.arange(-2,3),indexing='ij')
        X=np.c_[a.ravel()**2,b.ravel()**2,(a*b).ravel(),a.ravel(),b.ravel(),np.ones(25)]
        z=np.log(I[i-2:i+3,j-2:j+3].ravel()/I[i,j]);c=np.linalg.lstsq(X,z,rcond=None)[0]
        H=np.array([[2*c[0],c[2]],[c[2],2*c[1]]])
        if np.all(np.linalg.eigvalsh(H)<0):
            off=np.linalg.solve(H,-c[3:5])
            if np.max(np.abs(off))<=1:
                u+=float(off[0]*(x[1]-x[0]));v+=float(off[1]*(y[1]-y[0]));fit=True
                rmse=float(np.sqrt(np.mean((X@c-z)**2)))
    return dict(ux=u,uy=v,theta_total_deg=float(np.degrees(np.arcsin(min(1,np.hypot(u,v))))),
                theta_x_deg=float(np.degrees(np.arcsin(u))),theta_y_deg=float(np.degrees(np.arcsin(v))),
                raw_grid_intensity=float(I[i,j]),relative_db=float(10*np.log10(I[i,j]/np.max(I))),
                refined=fit,fit_log_rmse=rmse)


def peaks2(I,x,y):
    mask=(I==maximum_filter(I,size=5))&(I>=np.max(I)*1e-4)
    ids=np.argwhere(mask);ids=ids[np.argsort(I[mask])[::-1]]
    # Preserve every resolved local maximum above -40 dB, not only a top-k list.
    return [peak2(I,x,y,int(i),int(j)) for i,j in ids]
