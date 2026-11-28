import numpy as np
import pandas as pd
from scipy import stats

def sample_size(N,B):
    z=stats.norm.ppf(.975)
    return min(N,int(np.ceil(N*z*z*.25/(B*B*(N-1)+z*z*.25))))

def describe(s,pop=False):
    modes=s.mode(); mean=s.mean(); sd=s.std(ddof=0 if pop else 1)
    return {'Media':mean,'Mediana':s.median(),'Moda':', '.join(f'{v:.4g}' for v in modes.head(5))+(' …' if len(modes)>5 else ''),'Varianza':sd**2,'Desviación estándar':sd,'Rango':s.max()-s.min(),'CV (%)':100*sd/mean if mean else np.nan,'Q1':s.quantile(.25),'Q2':s.quantile(.5),'Q3':s.quantile(.75),'Asimetría':s.skew(),'Curtosis (exceso)':s.kurt()}

def fit(sample,x,y):
    a,b=sample[x].to_numpy(),sample[y].to_numpy()
    if np.ptp(a)==0 or np.ptp(b)==0: raise ValueError('Las dos variables deben variar.')
    r=stats.linregress(a,b); pred=r.intercept+r.slope*a; resid=b-pred
    return r,pred,resid,float(np.sqrt(np.sum(resid**2)/(len(a)-2)))