"""等温轴对称终端截面的线性三角形有限元。长度 mm，电压 kV。"""
import numpy as np

# Li 等，Polymers 2019, 11, 2083，图 3b，50 ℃、10 kV/mm 图读近似值（S/m）
CONDUCTIVITY = {"XLPE": 3.3e-14, "EPDM": 1.6e-14, "EPDM-TAIC": 2.5e-14,
                "EPDM-TMPTMA": 3.6e-14, "EPDM-HAV2": 4.4e-14}
PUBLISHED = {"EPDM": 43, "EPDM-TAIC": 36, "EPDM-TMPTMA": 25, "EPDM-HAV2": 20}


def solve(n, ratio, cylindrical=False):
    # 内屏外径向位置 21，XLPE 外半径 37；外接地屏沿 z 平滑张开。
    z = np.linspace(0, 200, 4*n+1)
    u = np.clip((z-40)/100, 0, 1)
    cap = np.full_like(z, 105) if cylindrical else 45 + 60*(1-np.cos(np.pi*u))/2
    r = np.concatenate([np.tile(np.linspace(21,37,n+1),(len(z),1)),
                        37+(cap[:,None]-37)*np.arange(1,n+1)/n],axis=1)
    pts = np.column_stack([r.ravel(),np.repeat(z,2*n+1)])
    ids = np.arange(r.size).reshape(r.shape)
    a,b,c,d = ids[:-1,:-1],ids[:-1,1:],ids[1:,:-1],ids[1:,1:]
    tri = np.concatenate([np.stack([a,b,d],axis=-1).reshape(-1,3),
                          np.stack([a,d,c],axis=-1).reshape(-1,3)])
    xy = pts[tri]
    delta = np.roll(xy,-1,axis=1)-np.roll(xy,-2,axis=1)
    det = ((xy[:,1,0]-xy[:,0,0])*(xy[:,2,1]-xy[:,0,1])-
           (xy[:,2,0]-xy[:,0,0])*(xy[:,1,1]-xy[:,0,1]))
    grad = np.stack([delta[:,:,1],-delta[:,:,0]],axis=2)/det[:,None,None]
    centroid = xy.mean(axis=1)
    coeff = np.where(centroid[:,0]<37,1.,ratio)
    k = (grad@grad.transpose(0,2,1))*(coeff*centroid[:,0]*det/2)[:,None,None]
    scatter = tri.ravel()
    def assemble(v):
        return np.bincount(scatter,weights=v.ravel(),minlength=r.size)
    def apply(v):
        return assemble(np.einsum('ijk,ik->ij',k,v[tri]))
    diag = assemble(np.diagonal(k,axis1=1,axis2=2))
    fixed = ids[:,[0,-1]].ravel()
    voltage = np.zeros(r.size)
    voltage[ids[:,0]]=200
    residual = -apply(voltage)
    residual[fixed]=0
    direction = residual/diag
    rz = np.sum(residual*direction)
    start = np.sqrt(np.sum(residual**2))
    for _ in range(4000):
        ap = apply(direction)
        step = rz/(np.sum(direction*ap))
        voltage += step*direction
        residual -= step*ap
        residual[fixed]=0
        if np.sqrt(np.sum(residual**2)) <= 1e-10*start:
            break
        znew = residual/diag
        rznew = np.sum(residual*znew)
        direction = znew+(rznew/rz)*direction
        rz = rznew
    else:
        raise RuntimeError("有限元求解未收敛")
    field = np.linalg.norm(np.einsum('ij,ijk->ik',voltage[tri],grad),axis=1)
    region = (centroid[:,0]>37)&(centroid[:,1]>=40)&(centroid[:,1]<=100)
    return float(field[region].max()),voltage.reshape(r.shape)[0],field,centroid


def results():
    records=[]
    for name,ref in PUBLISHED.items():
        ratio=CONDUCTIVITY[name]/CONDUCTIVITY["XLPE"]
        peaks=[solve(n,ratio)[0] for n in (10,20,40)]
        records.append(dict(material=name,conductivity=CONDUCTIVITY[name],mesh=peaks,
                            published=ref,relative_change=abs(peaks[-1]/peaks[-2]-1)))
    return records

