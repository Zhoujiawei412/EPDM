from sim import *
experiment('','主实验',range(11),True)
for i,t in enumerate(rows):
 if i%4==3:
    base=np.load(P/'配对.npz')['values'][t['budget']*5+2]
    assert np.array_equal(base,raw[i])
 if t['budget'] in [3,5,7]:print(t['budget'],t['method'],round(t['recall'],3),round(t['cert'],3),sum(raw[i][:,10]))
save('消融.json',rows)
np.savez_compressed(P/'消融配对.npz',values=raw)
