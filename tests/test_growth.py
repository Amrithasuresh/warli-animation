import math
import random
import unittest

from warli_animation.growth import (TreeSpec,Growth,generate_tree,sample_growth,
                                    branch_window,daylight_color)


class GrowthTests(unittest.TestCase):
    def test_timing(self):
        self.assertEqual(Growth().frames,168)
        self.assertEqual(Growth(5,30).frames,150)
        self.assertEqual(Growth(.5,24).frames,12)

    def test_recursion_and_stable_ids(self):
        for depth in range(1,5):
            tree=generate_tree(TreeSpec(depth=depth))
            self.assertEqual(len(tree.branches),1+3*(2**depth-1))
            ids={b.id for b in tree.branches}
            self.assertEqual(len(ids),len(tree.branches))
            self.assertEqual(len({l.id for l in tree.leaves}),len(tree.leaves))
            parents={}
            for b in tree.branches:
                if b.parent:
                    parent=parents[b.parent]
                    self.assertEqual(b.start,parent.end)
                    self.assertEqual(b.level,parent.level+1)
                    self.assertLess(b.length,parent.length)
                    self.assertLess(b.width,parent.width)
                    self.assertGreater(b.end[1],b.start[1])
                    self.assertGreaterEqual(branch_window(b.level,depth)[0],
                        branch_window(parent.level,depth)[1]-1e-12)
                else:
                    self.assertEqual(b.id,"T")
                    self.assertEqual(b.start,(0.,0.))
                parents[b.id]=b
            self.assertTrue(all(l.branch in ids for l in tree.leaves))

    def test_deterministic_local_randomness(self):
        before=random.getstate()
        a=generate_tree(TreeSpec(seed=17))
        self.assertEqual(a,generate_tree(TreeSpec(seed=17)))
        self.assertNotEqual(a,generate_tree(TreeSpec(seed=18)))
        self.assertEqual(before,random.getstate())

    def test_scale(self):
        a=generate_tree(TreeSpec(size=1))
        b=generate_tree(TreeSpec(size=2))
        for x,y in zip(a.branches,b.branches):
            self.assertEqual(x.id,y.id)
            self.assertAlmostEqual(y.length,2*x.length)
            self.assertAlmostEqual(y.width,2*x.width)
            self.assertLess(math.dist(y.end,tuple(2*v for v in x.end)),1e-10)

    def test_every_growth_stage(self):
        for depth in range(1,5):
            tree=generate_tree(TreeSpec(depth=depth))
            previous=None
            for i in range(401):
                p=i/400
                state=sample_growth(tree,p)
                for b in tree.branches:
                    s=state.branches[b.id]
                    self.assertTrue(0<=s.extension<=1)
                    self.assertTrue(0<s.thickness<=1)
                    self.assertAlmostEqual(math.dist(s.tip,s.start),b.length*s.extension)
                    if b.parent:
                        parent=state.branches[b.parent]
                        self.assertEqual(s.start,parent.tip)
                        if s.extension>0:
                            self.assertAlmostEqual(parent.extension,1)
                    if previous:
                        self.assertGreaterEqual(s.extension+1e-12,previous.branches[b.id].extension)
                for leaf in tree.leaves:
                    l=state.leaves[leaf.id]
                    b=state.branches[leaf.branch]
                    self.assertEqual(l.anchor,tuple(a+(z-a)*leaf.fraction for a,z in zip(b.start,b.tip)))
                    self.assertTrue(0<=l.scale<=1)
                previous=state

    def test_opening_and_maturity(self):
        tree=generate_tree()
        initial=sample_growth(tree,0)
        self.assertGreater(initial.branches["T"].extension,0)
        self.assertEqual(sum(s.extension>0 for s in initial.branches.values()),1)
        self.assertEqual(sum(l.scale>0 for l in initial.leaves.values()),2)
        final=sample_growth(tree,1)
        self.assertEqual(final,sample_growth(tree,.95))
        self.assertTrue(all(s.extension==1 for s in final.branches.values()))
        self.assertEqual(sum(s.scale>0 for s in final.leaves.values()),60)

    def test_palette(self):
        self.assertNotEqual(daylight_color(0),daylight_color(.27))
        self.assertEqual(daylight_color(.9),daylight_color(1))
        for i in range(101):
            self.assertTrue(all(0<=c<=1 for c in daylight_color(i/100)))
        for p in (.27,.58,.9):
            self.assertLess(math.dist(daylight_color(p-1e-5),daylight_color(p+1e-5)),1e-7)

    def test_invalid(self):
        for kwargs in ({"size":0},{"depth":0},{"depth":5},{"seed":1.5}):
            with self.assertRaises(ValueError):
                TreeSpec(**kwargs)
        for kwargs in ({"seconds":0},{"fps":0},{"seconds":.01}):
            with self.assertRaises(ValueError):
                Growth(**kwargs)
        for p in (-.01,1.01,float("nan")):
            with self.assertRaises(ValueError):
                sample_growth(generate_tree(),p)
