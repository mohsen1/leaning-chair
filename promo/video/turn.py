"""Renders the turning chair for the video: square from the side, leaning from the front.
usage: python promo/video/turn.py <out dir> [frame ...]      without frames: all of them"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../../src'); A = sys.argv[1:]; sys.argv = sys.argv[:1]
import bpy, promo_render as P
FIRST, LAST, N = 35, 100, 135          # the chair stands still before FIRST and after LAST
def turn(i): u = min(1, max(0, (i-FIRST)/(LAST-FIRST))); return -90*(1-u*u*u*(u*(6*u-15)+10))
if __name__ == '__main__':
    out = os.path.abspath(A[0]); os.makedirs(out, exist_ok=True); frames = [int(a) for a in A[1:]] or range(FIRST, LAST+1)
    P.br.load(); sc = P.start(1, 14, 4); P.BASE = {k: bpy.data.objects[k].matrix_world.copy() for k in P.CHAIR}; sc.render.use_persistent_data = True
    P.cyclo(P.flat('Wall', '#A9D3E6', .9, .1), back=1.6, w=20); P.sun(-58, 36, 3.6); P.world('#F4F8FA', .6)
    P.cam((0, -6.2, .62), (0, 0, .44), 262, 720, 1280, sy=.16); sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
    for i in frames: P.chair(P.RED, 0, 0, turn(i), True); bpy.context.view_layer.update(); sc.render.filepath = f'{out}/{i:04d}.png'; bpy.ops.render.render(write_still=True); print('frame', i, flush=True)
