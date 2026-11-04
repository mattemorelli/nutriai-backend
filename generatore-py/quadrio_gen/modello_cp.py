"""Indice dei vincoli booleani: il proto CP-SAT non viene modificato.

Registrare gli indici durante la costruzione evita di rileggere tutte le grandi
espressioni nutrizionali per ogni controprova. Il modello e l'obiettivo sono
quelli prodotti dalla classe originale di OR-Tools.
"""
from ortools.sat.python import cp_model


class ModelloCP(cp_model.CpModel):
    def __init__(self):
        super().__init__();self.booleani={};self.vincoli_booleani=set()

    def new_bool_var(self,name):
        v=super().new_bool_var(name);self.booleani[v.index]=(name,(0,1));return v

    def add(self,ct):
        c=super().add(ct)
        if isinstance(ct,cp_model.BoundedLinearExpression) and all(v.index in self.booleani for v in ct.vars):self.vincoli_booleani.add(c.index)
        return c

    def add_bool_or(self,*literals):
        c=super().add_bool_or(*literals)
        for lit in c.proto.bool_or.literals:
            i=lit if lit>=0 else -lit-1
            if i not in self.booleani:
                v=self.proto.variables[i];self.booleani[i]=(v.name,tuple(v.domain))
        self.vincoli_booleani.add(c.index);return c

    def _registra_massimo(self,c):
        z=c.proto.lin_max;exprs=[z.target,*z.exprs]
        if all(i in self.booleani for e in exprs for i in e.vars):self.vincoli_booleani.add(c.index)
        return c

    def add_max_equality(self,target,exprs):return self._registra_massimo(super().add_max_equality(target,exprs))
    def add_min_equality(self,target,exprs):return self._registra_massimo(super().add_min_equality(target,exprs))
