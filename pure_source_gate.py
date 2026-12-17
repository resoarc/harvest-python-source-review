# -*- coding: utf-8 -*-
"""Limited Python source acceptance for pure-function products. Not a sandbox."""
import ast,hashlib
MAX=12000
ALLOWED=(ast.Module,ast.FunctionDef,ast.arguments,ast.arg,ast.Return,ast.Assign,ast.AugAssign,ast.Expr,ast.If,ast.For,ast.Continue,ast.Break,ast.Raise,ast.Name,ast.Load,ast.Store,ast.Constant,ast.List,ast.Tuple,ast.Dict,ast.Set,ast.Subscript,ast.Slice,ast.Call,ast.Attribute,ast.Compare,ast.BoolOp,ast.UnaryOp,ast.BinOp,ast.GeneratorExp,ast.ListComp,ast.SetComp,ast.DictComp,ast.comprehension,ast.Add,ast.Sub,ast.Mult,ast.Mod,ast.Not,ast.USub,ast.UAdd,ast.And,ast.Or,ast.Eq,ast.NotEq,ast.Lt,ast.LtE,ast.Gt,ast.GtE,ast.In,ast.NotIn,ast.Is,ast.IsNot)
BUILTINS={'isinstance','list','dict','str','bool','set','len','sorted','ValueError','int','tuple','min','max','sum','any','all','range','enumerate','zip','abs'}
METHODS={'keys','items','values','get','append','add','extend','update','sort','count'}
def validate(raw,signature=('baseline','candidate','protected')):
    if not isinstance(raw,bytes) or not 1<=len(raw)<=MAX:raise ValueError('source size')
    try:t=ast.parse(raw.decode('utf-8'))
    except (SyntaxError,UnicodeError,RecursionError) as e:raise ValueError('source syntax') from None
    nodes=list(ast.walk(t))
    if len(nodes)>1800 or len(t.body)!=1 or not isinstance(t.body[0],ast.FunctionDef) or t.body[0].name!='audit':raise ValueError('entrypoint')
    fn=t.body[0]
    if tuple(x.arg for x in fn.args.args)!=signature:raise ValueError('signature')
    defs=[n for n in nodes if isinstance(n,ast.FunctionDef)]
    names={n.name for n in defs}
    if len(names)!=len(defs) or len(defs)>6 or names&BUILTINS:raise ValueError('functions')
    for n in nodes:
        if not isinstance(n,ALLOWED):raise ValueError('node '+type(n).__name__)
        if isinstance(n,(ast.Name,ast.arg,ast.FunctionDef)):
            name=n.id if isinstance(n,ast.Name) else n.arg if isinstance(n,ast.arg) else n.name
            if not name.isascii() or name.startswith('_') or '__' in name:raise ValueError('identifier')
        if isinstance(n,ast.FunctionDef):
            a=n.args
            if n.decorator_list or n.returns or a.defaults or a.kw_defaults or a.kwonlyargs or a.posonlyargs or a.vararg or a.kwarg or any(x.annotation for x in a.args):raise ValueError('function options')
        if isinstance(n,ast.Constant) and (type(n.value) not in (str,int,bool,type(None)) or isinstance(n.value,str) and len(n.value)>2000 or type(n.value)==int and abs(n.value)>10000000):raise ValueError('constant')
        if isinstance(n,ast.Attribute) and (n.attr not in METHODS or not isinstance(n.value,(ast.Name,ast.Subscript))):raise ValueError('attribute')
        if isinstance(n,ast.Call):
            if n.keywords or not (isinstance(n.func,ast.Name) and n.func.id in (BUILTINS|names) or isinstance(n.func,ast.Attribute) and n.func.attr in METHODS):raise ValueError('call')
        if isinstance(n,ast.comprehension) and n.is_async:raise ValueError('async')
    # Reject recursion, including indirect calls. Nested definitions are scanned separately.
    graph={n.name:set() for n in defs}
    def collect(node,owner):
        for c in ast.iter_child_nodes(node):
            if isinstance(c,ast.FunctionDef):continue
            if isinstance(c,ast.Call) and isinstance(c.func,ast.Name) and c.func.id in names:graph[owner].add(c.func.id)
            collect(c,owner)
    for f in defs:collect(f,f.name)
    def visit(n,stack):
        if n in stack:raise ValueError('recursive function')
        for x in graph[n]:visit(x,stack|{n})
    for n in graph:visit(n,set())
    return {'source_sha256':hashlib.sha256(raw).hexdigest(),'nodes':len(nodes),'functions':sorted(names),'state':'STATIC_PASS'}
