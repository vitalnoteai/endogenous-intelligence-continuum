"""Counterexamples on inspectable, invented Python programs."""

import ast
from textwrap import dedent
import unittest

from build import in_scope, reachable, select
from slice_model import Engine, span


def inspect(source, meter):
    tree=ast.parse(dedent(source).strip())
    fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef))
    engine=Engine(tree,fn,"fixture")
    engine.container_kinds={span(n):type(n).__name__ for n in ast.walk(tree) if hasattr(n,"lineno")}
    record=select(engine,meter,in_scope(fn))
    ids=reachable(engine.edges,record["terminals"])
    args={engine.nodes[i][3] for i in ids if engine.nodes[i][1]=="formal-input"}
    roles={engine.nodes[i][1] for i in ids}
    control=any(r=="control" for i in ids for _,r in engine.edges[i])
    return args,roles,control,record


class ReachingDefinitions(unittest.TestCase):
    def test_unconditional_overwrite_kills_earlier_definition(self):
        args,_,_,_=inspect("""
            def run(old, replacement):
                quantity = old
                quantity = replacement
                return quantity
        ""","quantity")
        self.assertEqual(args,{"replacement"})

    def test_branch_join_retains_both_arms_and_guard(self):
        args,_,control,_=inspect("""
            def run(gate, left, right, unused):
                x = right
                if gate:
                    x = left
                return x
        ""","x")
        self.assertEqual(args,{"gate","left","right"})
        self.assertTrue(control)

    def test_both_branch_overwrites_kill_prior_value(self):
        args,_,_,_=inspect("""
            def run(old, gate, left, right):
                x = old
                if gate:
                    x = left
                else:
                    x = right
                return x
        ""","x")
        self.assertEqual(args,{"left","right","gate"})

    def test_literal_dictionary_alias_overwrite_is_field_sensitive(self):
        args,_,_,_=inspect("""
            def run(old, new, unrelated):
                box = {"picked": old, "other": unrelated}
                alias = box
                alias["picked"] = new
                return box
        ""","out.picked")
        self.assertEqual(args,{"new"})

    def test_alias_rebinding_does_not_modify_old_object(self):
        args,_,_,_=inspect("""
            def run(old, replacement):
                box = {"picked": old}
                alias = box
                alias = {}
                alias["picked"] = replacement
                return box
        ""","out.picked")
        self.assertEqual(args,{"old"})

    def test_ambiguous_alias_weakly_updates_both_objects(self):
        args,_,_,_=inspect("""
            def run(old, other_old, replacement, gate):
                first = {"picked": old}
                second = {"picked": other_old}
                if gate:
                    alias = first
                else:
                    alias = second
                alias["picked"] = replacement
                return first
        ""","out.picked")
        self.assertEqual(args,{"old","replacement","gate"})

    def test_tuple_first_dictionary_skips_unused_second_return(self):
        args,_,_,_=inspect("""
            def run(value, unused):
                return {"picked":value}, {"picked":unused}
        ""","out.picked")
        self.assertEqual(args,{"value"})

    def test_dynamic_index_retains_possible_inputs(self):
        args,_,_,_=inspect("""
            def run(old, key, value):
                box = {"picked":old}
                box[key] = value
                return box
        ""","out.picked")
        self.assertEqual(args,{"old","key","value"})

    def test_literal_update_through_alias_preserves_other_field(self):
        program="""
            def run(old, replacement, sibling):
                box = {"picked":old, "other":sibling}
                alias = box
                alias.update({"picked":replacement})
                return box
        """
        self.assertEqual(inspect(program,"out.picked")[0],{"replacement"})
        self.assertEqual(inspect(program,"out.other")[0],{"sibling"})

    def test_conditional_assertion_controls_reaching_return(self):
        args,_,control,_=inspect("""
            def run(allowed, count):
                assert allowed
                x=count
                return x
        ""","x")
        self.assertEqual(args,{"allowed","count"})
        self.assertTrue(control)

    def test_optional_dictionary_update_retains_both_values_and_guard(self):
        args,_,control,_=inspect("""
            def run(gate, old, replacement):
                box={"picked":old}
                if gate:
                    box.update({"picked":replacement})
                return box
        ""","out.picked")
        self.assertEqual(args,{"gate","old","replacement"})
        self.assertTrue(control)

    def test_opaque_mutator_may_change_aliased_container(self):
        args,roles,_,_=inspect("""
            def run(value, extra):
                box = {"picked":value}
                update_anything(box, extra)
                return box
        ""","out.picked")
        self.assertEqual(args,{"value","extra"})
        self.assertIn("opaque.cross-call",roles)

    def test_loop_carried_assignment_and_zero_iterations(self):
        args,_,control,_=inspect("""
            def run(items, initial, step):
                x = initial
                for item in items:
                    x += step
                return x
        ""","x")
        self.assertEqual(args,{"initial","step","items"})
        self.assertTrue(control)

    def test_early_exit_selects_different_return(self):
        args,_,control,_=inspect("""
            def run(gate, left, right):
                if gate:
                    return {"picked":left}
                return {"picked":right}
        ""","out.picked")
        self.assertEqual(args,{"gate","left","right"})
        self.assertTrue(control)

    def test_global_input_nested_and_reducer(self):
        for meter,kind,nested,reducer in [("global.FIXED","global",False,None),
                                           ("sum:items","input",False,"sum"),("cfg.size","input",True,None)]:
            _,_,_,r=inspect("""
                FIXED = 5
                def run(cfg, items):
                    return cfg.size
            """,meter)
            self.assertEqual((r["storage"],r["nested"],r["reducer"]),(kind,nested,reducer))


if __name__=="__main__":
    unittest.main()
