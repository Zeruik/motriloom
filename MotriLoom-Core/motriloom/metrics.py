import numpy as np

def metrics(y,predictions,labels):
    if not labels:
        e=predictions.reshape(-1)-y
        return dict(mae=float(np.mean(abs(e))),rmse=float(np.sqrt(np.mean(e**2))))
    mat=np.zeros((len(labels),len(labels)),dtype=int)
    np.add.at(mat,(y,predictions.argmax(1)),1)
    pr=mat.diagonal()/mat.sum(0).clip(1)
    rec=mat.diagonal()/mat.sum(1).clip(1)
    f=2*pr*rec/(pr+rec).clip(1e-12)
    return dict(accuracy=float(mat.trace()/len(y)),macro_f1=float(f.mean()),confusion=mat.tolist(),
                classes={label:dict(precision=float(pr[i]),recall=float(rec[i]),f1=float(f[i]),support=int(mat[i].sum())) for i,label in enumerate(labels)})
