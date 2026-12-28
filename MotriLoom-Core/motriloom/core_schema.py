"""Closed subset for the bundled schemas. Reject unimplemented keywords."""
import json
import math
import re

SUPPORTED=set('$schema title type properties required additionalProperties maxProperties items minItems maxItems uniqueItems minLength maxLength minimum maximum pattern anyOf const enum'.split())


def validate_local(schema, value, path='$'):
    def demand(ok):
        if not ok:
            raise ValueError('请检查项目字段 / Check project field '+path)

    unknown=schema.keys()-SUPPORTED
    if unknown:
        raise RuntimeError('Unsupported built-in schema: '+','.join(sorted(unknown)))
    if 'anyOf' in schema:
        for choice in schema['anyOf']:
            try:
                validate_local(choice,value,path)
                break
            except ValueError:
                pass
        else:
            demand(False)
    if 'const' in schema:
        demand(type(value) is type(schema['const']) and value==schema['const'])
    if 'enum' in schema:
        demand(any(type(value) is type(v) and value==v for v in schema['enum']))
    kind=schema.get('type')
    if kind:
        types={'null':(type(None),),'boolean':(bool,),'object':(dict,),'string':(str,),
               'array':(list,),'integer':(int,),'number':(int,float)}
        demand(type(value) in types[kind])
    if isinstance(value,dict):
        demand(len(value)<=schema.get('maxProperties',len(value)))
        demand(set(schema.get('required',()))<=value.keys())
        for key,item in value.items():
            rule=schema.get('properties',{}).get(key,schema.get('additionalProperties',True))
            demand(rule is not False)
            if isinstance(rule,dict):validate_local(rule,item,path+'.'+key)
    if isinstance(value,list):
        demand(schema.get('minItems',0)<=len(value)<=schema.get('maxItems',len(value)))
        if schema.get('uniqueItems'):
            demand(len({json.dumps(v,sort_keys=True) for v in value})==len(value))
        if 'items' in schema:
            for i,item in enumerate(value):validate_local(schema['items'],item,f'{path}[{i}]')
    if isinstance(value,str):
        demand(schema.get('minLength',0)<=len(value)<=schema.get('maxLength',len(value)))
        if 'pattern' in schema:demand(re.search(schema['pattern'],value) is not None)
    if type(value) in (int,float):
        demand((type(value) is int or math.isfinite(value)) and schema.get('minimum',value)<=value<=schema.get('maximum',value))
