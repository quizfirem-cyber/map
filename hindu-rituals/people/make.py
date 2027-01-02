import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; from mathutils import Vector; import setup; setup.enable()
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
CFG = dict(shiva=dict(muscle=.68, weight=.46, height=.62, age=.5), deva=dict(muscle=.62, height=.5, age=.52), asura=dict(muscle=.8, weight=.6, height=.6, age=.56), father=dict(muscle=.42, weight=.62, height=.45, age=.66), ashwa=dict(muscle=.74, weight=.36, height=.58, age=.60), krishna=dict(muscle=.50, weight=.46, height=.52, age=.46), prince=dict(muscle=.58, weight=.46, height=.5, age=.44))
def person(g):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    h = H._create_default_human_info_dict(); p = h['phenotype']; male = g != 'woman'
    p.update(gender=1. if male else 0., age=.52 if male else .46, muscle=.56 if male else .45, weight=.5 if male else .46, proportions=.8, height=.5 if male else .45); p['race'] = dict(asian=.3, caucasian=.52, african=.18)
    p.update(CFG.get(g, {}))
    h.update(name=g, rig='default', eyes='high-poly/high-poly.mhclo', eyebrows='eyebrow012/eyebrow012.mhclo' if male else 'eyebrow001/eyebrow001.mhclo', eyelashes='eyelashes02/eyelashes02.mhclo', teeth='teeth_base/teeth_base.mhclo', tongue='tongue01/tongue01.mhclo', hair='short04/short04.mhclo' if male else 'braid01/braid01.mhclo')
    h['skin_mhmat'] = ('middleage_caucasian_male/middleage_caucasian_male.mhmat' if g in ('father', 'ashwa') else 'young_caucasian_male/young_caucasian_male.mhmat') if male else 'young_caucasian_female/young_caucasian_female.mhmat'; h['skin_material_type'] = 'ENHANCED_SSS'
    if g == 'father': h['clothes'] = ['male_casualsuit01/male_casualsuit01.mhclo']
    s = H.get_default_deserialization_settings(); s['mask_helpers'] = True; s['detailed_helpers'] = True; b = H.deserialize_from_dict(h, s); return b
if __name__ == '__main__':
    g = sys.argv[1]; b = person(g); print('BASE', b, [ (o.name, o.type, len(o.data.vertices) if o.type=='MESH' else len(o.data.bones), [m.name for m in o.data.materials] if o.type=='MESH' else '') for o in bpy.data.objects]); print(tuple(b.dimensions), [m.type for m in b.modifiers])
    bpy.ops.wm.save_as_mainfile(filepath=f'{os.path.dirname(os.path.abspath(__file__))}/{g}0.blend')
    for m in bpy.data.materials: print(m.name, [(n.type, n.name) for n in m.node_tree.nodes][:14] if m.node_tree else '')
