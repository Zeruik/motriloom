import torch
from torch import nn
from .registry import validate

def build(spec):
    validate('model',spec)
    d=spec['window']*spec['features']*2
    h=spec['hidden']
    k=spec['outputs']
    if spec['model']=='linear':
        return nn.Sequential(nn.Flatten(),nn.Linear(d,k))
    if spec['model']=='mlp':
        return nn.Sequential(nn.Flatten(),nn.Linear(d,h),nn.ReLU(),nn.Linear(h,k))
    raise ValueError('请选择线性或 MLP / Choose linear or MLP')
