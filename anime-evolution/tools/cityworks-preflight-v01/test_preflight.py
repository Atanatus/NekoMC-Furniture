import json,unittest,subprocess,tempfile,sys
from pathlib import Path
from preflight import Snapshot,audit,parse_plan
A='minecraft:air';B='minecraft:bricks';P='minecraft:glass_pane';T='minecraft:tinted_glass'
def snapshot(overrides=None):
    overrides=overrides or {};b=(-1,-1,-1,3,4,3);palette=[];data=[];cache={}
    for y in range(b[1],b[4]+1):
        for z in range(b[2],b[5]+1):
            for x in range(b[0],b[3]+1):
                m=overrides.get((x,y,z),B if y==1 else A)
                if m not in cache:cache[m]=len(palette);palette.append(m)
                data.append(cache[m])
    return Snapshot('synthetic',b,palette,data)
def contract(voids=(),walk=()):
    return {'full_cubes':[B,T],'floors':[{'y':1,'rect':[0,0,2,2],'voids':list(voids),'walk_rects':list(walk)}]}
def pane(ew=('false','false')):
    return P+'[east='+ew[0]+',north=false,south=false,waterlogged=false,west='+ew[1]+']'
class TestPreflight(unittest.TestCase):
    def test_complete_floor(self):
        q=audit(snapshot(),contract());self.assertEqual(q['status'],'PASS');self.assertEqual(q['stats']['supported_floor_cells'],9)
    def test_single_hole_and_four_edges(self):
        q=audit(snapshot({(1,1,1):A}),contract());self.assertEqual(q['counts'],{'open_drop_edge':4,'missing_floor_support':1})
    def test_fill_hole_simulation(self):
        s=snapshot({(1,1,1):A});q=audit(s,contract(),{(1,1,1):(A,B)});self.assertEqual(q['status'],'PASS');self.assertEqual(s.get((1,1,1)),A)
    def test_closed_lift_exclusion(self):
        s=snapshot({(1,1,1):A,(1,2,1):T,(1,3,1):T});q=audit(s,contract([{'kind':'lift','rect':[1,1,1,1]}]));self.assertEqual(q['status'],'PASS');self.assertEqual(q['stats']['declared_void_cells'],1)
    def test_open_lift_detected(self):
        q=audit(snapshot({(1,1,1):A}),contract([{'kind':'lift','rect':[1,1,1,1]}]));self.assertEqual(q['counts'],{'open_drop_edge':4})
    def test_single_block_step_no_deep_drop(self):
        q=audit(snapshot({(1,1,1):A,(1,0,1):B}),contract([{'kind':'stair','rect':[1,1,1,1]}]));self.assertEqual(q['status'],'PASS')
    def test_walkway_obstruction(self):
        q=audit(snapshot({(1,2,1):B}),contract(walk=[[0,0,2,2]]));self.assertEqual(q['counts']['blocked_designated_walkway'],1)
    def test_expected_state_mismatch(self):
        q=audit(snapshot(),contract(),{(1,1,1):(T,A)});self.assertEqual(q['counts'],{'expected_state_mismatch':1})
    def test_partial_snapshot_rejected(self):
        with self.assertRaises(ValueError):Snapshot('synthetic',(0,0,0,1,1,1),[A],[0])
    def test_out_of_bounds_plan(self):
        with self.assertRaises(ValueError):parse_plan('H\tsynthetic\t0\t0\t0\t1\t1\t1\nB\t2\t1\t1\t'+A+'\t'+B,snapshot())
    def test_duplicate_edit_rejected(self):
        line='B\t1\t1\t1\t'+A+'\t'+B
        with self.assertRaises(ValueError):parse_plan('H\tsynthetic\t0\t0\t0\t2\t2\t2\n'+line+'\n'+line,snapshot())
    def test_pane_default_not_safe(self):
        q=audit(snapshot(),{'full_cubes':[B]}, {(0,2,0):(A,P)});self.assertIn('pane_properties_not_explicit',q['counts'])
    def test_pane_reciprocal_pair(self):
        q=audit(snapshot(),{'full_cubes':[B]}, {(0,2,0):(A,pane(('true','false'))),(1,2,0):(A,pane(('false','true')))});self.assertEqual(q['status'],'PASS')
    def test_pane_reciprocal_missing(self):
        q=audit(snapshot(),{'full_cubes':[B]}, {(0,2,0):(A,pane(('true','false'))),(1,2,0):(A,pane())});self.assertIn('pane_connection_not_reciprocal',q['counts'])
    def test_pane_full_cube_anchor(self):
        q=audit(snapshot({(1,2,0):B}),{'full_cubes':[B]}, {(0,2,0):(A,pane())});self.assertEqual(q['counts']['pane_missing_full_cube_connection'],1)
    def test_pane_direction_into_air(self):
        q=audit(snapshot(),{'full_cubes':[B]}, {(0,2,0):(A,pane(('true','false')))});self.assertEqual(q['counts']['pane_connection_into_air'],1)
    def test_furniture_unverified(self):
        q=audit(snapshot(),contract(),furniture=1);self.assertEqual(q['status'],'REVIEW');self.assertEqual(q['unvalidated_furniture'],1)
    def test_no_targets_rejected(self):
        with self.assertRaises(ValueError):audit(snapshot(),{'full_cubes':[B]})
    def test_unknown_pane_neighbor_requires_review(self):
        q=audit(snapshot({(1,2,0):'minecraft:oak_fence'}),{'full_cubes':[B]}, {(0,2,0):(A,pane())});self.assertEqual(q['status'],'REVIEW');self.assertIn('unsupported_pane_neighbor',q['warnings'])
    def test_custom_slab_not_assumed_safe(self):
        q=audit(snapshot({(1,1,1):'other:fake_slab[type=top]'}),contract());self.assertEqual(q['counts']['missing_floor_support'],1)
    def test_cli_redacts_coords(self):
        s=snapshot({(1,1,1):A})
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'snapshot.json';b=Path(d)/'contract.json'
            a.write_text(json.dumps({'schema':1,'world':s.world,'bounds':s.bounds,'palette':s.palette,'cells':s.data}))
            b.write_text(json.dumps(contract()))
            r=subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('preflight.py')),'--snapshot',str(a),'--contract',str(b)],capture_output=True,text=True)
            self.assertEqual(r.returncode,1);self.assertNotIn('issues',json.loads(r.stdout));self.assertEqual(json.loads(r.stdout)['counts']['missing_floor_support'],1)
if __name__=='__main__':unittest.main(verbosity=2)
