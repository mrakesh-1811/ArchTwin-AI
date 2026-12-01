import bpy
import json
from pathlib import Path

ROOT = Path(bpy.data.filepath).parent
source = (ROOT / 'generate_optimized_layout.py').read_text(encoding='utf-8')
original = bpy.context.window.scene
zones = '''service_depth = result['service_area'] / WIDTH
usable_depth = DEPTH - service_depth
corridor_width = result['circulation_area'] / usable_depth
left = (WIDTH - corridor_width) / 2
right = left + corridor_width
zone('Service', 0, 0, WIDTH, service_depth, materials['service'])
zone('Circulation', left, service_depth, right, DEPTH, materials['circulation'])
# Each planning cell reserves the full per-person allowance.
cell_w, cell_d = {'F01': (2.5,4), 'F02': (2,2), 'F03': (2.5,3.2), 'F04': (3.5,4), 'F05': (3,4)}[floor_id]
cell_area = cell_w * cell_d
target = int(result['future_demand'])
limit = min(target, int((result['allocated_area'] + 1e-7) / cell_area))
cells = []
for a,b in [(0,left),(right,WIDTH)]:
    # Reserve a small wall margin and partition the remaining area.
    x0 = a + .25
    top = DEPTH - .25
    zone('Flex_Back', a, top, b, DEPTH, materials['flex'])
    while top-cell_d >= service_depth and len(cells) < limit:
        n = min(int((b-.25-x0)/cell_w), limit-len(cells))
        if n <= 0: break
        bottom = top-cell_d
        end = x0+n*cell_w
        zone('Activity', x0,bottom,end,top,materials['activity'])
        zone('Flex_Edge',a,bottom,x0,top,materials['flex'])
        zone('Flex_Edge',end,bottom,b,top,materials['flex'])
        for i in range(n):
            cells.append((x0+(i+.5)*cell_w, bottom+cell_d/2))
        top = bottom
    zone('Flex_Remaining',a,service_depth,b,top,materials['flex'])
'''
furniture = '''placed = 0
furniture_count = 0
for x,y in cells:
    name = f'{floor_id}_Furniture_{placed+1:03d}'
    if floor_id == 'F02':
        cube(name+'_CafeTable',(x,y+.25,.82),(.8,.65,.09),materials['wood'])
        cube(name+'_Support',(x,y+.25,.42),(.15,.15,.7),materials['metal'])
        chair(x,y-.45,name+'_Chair')
    else:
        width = {'F01':1.8,'F03':1.5,'F04':2.0,'F05':2.2}[floor_id]
        workstation(x,y+.25,name,width=width)
    placed += 1
    furniture_count += 1
actual_activity = placed*cell_area
actual_flex = WIDTH*DEPTH-result['service_area']-result['circulation_area']-actual_activity
'''
a=source.index('service_depth = ('); b=source.index('# CUTAWAY WALLS',a)
source=source[:a]+zones+'\n'+source[b:]
a=source.index('target = int(result',source.index('# AUTOMATIC FURNITURE ALLOCATION')); b=source.index('# ARCHITECTURAL LABELS',a)
source=source[:a]+furniture+'\n'+source[b:]
source=source.replace('REPORT = ROOT / "optimization/F03_Optimization.json"','REPORT = REPORT_PATH')
source=source.replace('result["flexible_area"],','actual_flex,')
source=source.replace('bpy.ops.export_scene.gltf(', 'export_status = bpy.ops.export_scene.gltf(')
source=source.replace('# FINAL REPORT', '# FINAL REPORT')
compile(source,'all_floor_generator','exec')
try:
    for fid in ['F01','F02','F03','F04','F05']:
        path=ROOT/'optimization'/f'{fid}_Optimization.json'
        if not path.exists():
            print('SKIPPED missing report:',path.name); continue
        report=json.loads(path.read_text(encoding='utf-8'))
        if report['floor_id'] != fid: raise ValueError(f'Wrong floor in {path.name}')
        ns={'REPORT_PATH':path,'__name__':'__main__'}
        exec(compile(source,'all_floor_generator','exec'),ns)
        if 'FINISHED' not in ns['export_status']: raise RuntimeError('Export failed '+fid)
        import hashlib
        meta={'floor_id':fid,'report_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'generated_seats':ns['placed'],'future_demand':ns['target'],'actual_activity_area':ns['actual_activity'],'actual_flexible_area':ns['actual_flex'],'glb_sha256':hashlib.sha256(ns['OUTPUT'].read_bytes()).hexdigest()}
        (ROOT/f'{fid}_Optimized_metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
        print('V3.7 COMPLETE:',fid,meta)
finally:
    bpy.context.window.scene=original
