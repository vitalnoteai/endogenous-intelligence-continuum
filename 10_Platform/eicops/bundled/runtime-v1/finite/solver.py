"""Exact inference with reusable partial tables, tie counts and a checked witness."""
from dataclasses import dataclass
from math import prod

import numpy as np

from .language import Clause, evaluate, parse, require, verify_choice
from .planning import BASE, choose


@dataclass
class Table:
    scope: tuple
    identity: tuple
    count: np.ndarray
    total: np.ndarray
    ties: np.ndarray
    pick: np.ndarray


class CapacityError(ValueError):
    """No exact answer is released when the plan exceeds the allocation."""


def align(values, source, destination):
    return values.reshape(tuple(values.shape[source.index(i)] if i in source else 1 for i in destination))


def column(clause,domains):
    scope = clause.scope
    grid = {v:align(np.asarray(domains[v],dtype=np.int64),(v,),scope) for v in scope}
    return evaluate(clause.expr,grid)


def project(v,terms,problem,key,receipt):
    """Each input table summarizes a disjoint set of already eliminated variables."""
    scope = tuple(sorted({v}.union(*(t.scope for t in terms))))
    shape = tuple(len(problem.domains[i]) for i in scope)
    axis = scope.index(v)
    count = np.ones(shape,dtype=np.int64)
    total = np.zeros(shape,dtype=np.int64)
    ties = np.ones(shape,dtype=np.int64)
    receipt["computed"] += prod(shape)
    for t in terms:
        if isinstance(t,Clause):
            values = align(column(t,problem.domains),t.scope,scope)
            if t.role=="require":
                count *= values!=0
            elif t.role=="forbid":
                count *= values==0
            else:
                total += values*problem.direction
            receipt["evaluated_clauses"] += 1
        else:
            count *= align(t.count,t.scope,scope)
            total += align(t.total,t.scope,scope)
            ties *= align(t.ties,t.scope,scope)
    # Products of disjoint counts are bounded by the entire joint domain (10^17).
    # Invalid scores must not win, even if every feasible objective is negative.
    total[count==0] = -(1<<60)
    all_count = count.sum(axis=axis)
    maximum = total.max(axis=axis)
    pick = np.argmax(total,axis=axis).astype(np.int8)
    optimal = np.where((count!=0) & (total==np.expand_dims(maximum,axis)),ties,0).sum(axis=axis)
    return Table(tuple(i for i in scope if i!=v),key,all_count,np.where(all_count,maximum,0),optimal,pick)


class Reasoner:
    """A single-project store. Retain only projections from the immediately preceding solve."""
    def __init__(self,rules):
        self.rules = rules
        self.schema = None
        self.previous = {}

    def solve(self,initial,change=None):
        problem = parse(initial,change)
        schema = (problem.names,problem.domains,problem.direction)
        old = self.previous if schema==self.schema else {}
        sizes = list(map(len,problem.domains))
        plan = choose(sizes,[c.scope for c in problem.clauses],self.rules)
        if not plan["possible"]:
            raise CapacityError("No available elimination plan fits the workspace limits.")
        receipt = dict(plan=plan,computed=0,reused=0,evaluated_clauses=0,reused_tables=0)
        terms = list(problem.clauses)
        tables = {}
        for v in plan["order"]:
            dependencies = [t for t in terms if v in t.scope]
            terms = [t for t in terms if v not in t.scope]
            # Structural identities include every contributing clause and intermediate order.
            # Unchanged local variable names alone cannot authorize reuse.
            key = (v,tuple(t if isinstance(t,Clause) else t.identity for t in dependencies))
            table = old.get(v)
            if table is not None and table.identity==key:
                receipt["reused_tables"] += 1
                receipt["reused"] += int(np.size(table.count))*sizes[v]
            else:
                table = project(v,dependencies,problem,key,receipt)
            terms.append(table)
            tables[v] = table

        count = ties = 1
        total = 0
        for term in terms:
            require(not term.scope,"Uneliminated dependency.")
            if isinstance(term,Clause):
                value = int(column(term,problem.domains))
                receipt["evaluated_clauses"] += 1
                if term.role in ("require","forbid"):
                    count *= bool(value)==(term.role=="require")
                else:
                    total += value*problem.direction
            else:
                count *= int(term.count)
                ties *= int(term.ties)
                total += int(term.total)
        require(receipt["computed"]+receipt["reused"]==plan["cells"],"Table accounting mismatch.")
        require(0<=count<=prod(sizes),"Incorrect feasible count.")
        if not count:
            answer = dict(feasible=0,best=None,optimal=0,choice=None)
        else:
            indices = {}
            for v in reversed(plan["order"]):
                t = tables[v]
                indices[v] = int(t.pick[tuple(indices[j] for j in t.scope)])
            choice = {name:problem.domains[i][indices[i]] for i,name in enumerate(problem.names)}
            best = total*problem.direction
            require(verify_choice(problem,choice)==best and 1<=ties<=count,"Witness or tie accounting failed.")
            answer = dict(feasible=count,best=best,optimal=ties,choice=choice)
        self.previous,self.schema = tables,schema
        return answer,receipt


def solve_pair(project,change,policy,method):
    """Control arms recompute the second answer from scratch, with identical public inputs."""
    rules = {"listed":[None],"minfill":[BASE],"learned":policy["active"],"reuse":policy["active"]}[method]
    engine = Reasoner(rules)
    first = engine.solve(project)
    if method!="reuse":
        engine = Reasoner(rules)
    return first,engine.solve(project,change)
