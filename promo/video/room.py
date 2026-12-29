"""Renders the chair in a grey room for the start and the end of the video.
usage: python promo/video/room.py black|red <out dir> <first> <last>      the video needs black 0 to 44 and red 45 to 164"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../../src'); A = sys.argv[1:]; sys.argv = sys.argv[:1]
import bpy, promo_render as P
out = os.path.abspath(A[1]); os.makedirs(out, exist_ok=True); P.br.load(); sc = P.start(1, 12, 4); P.BASE = {k: bpy.data.objects[k].matrix_world.copy() for k in P.CHAIR}; sc.render.use_persistent_data = True
P.cyclo(P.flat('Wall', '#8E8B86', .9, .15), back=1.35, r=.12); d = P.sun(-52, 33, 4.6); P.window(d, (.22, .55, .62), 2.0, 1.75, 2, 3, .045); P.world('#FFFFFF', .75); P.chair({'black': '#1B1C1E', 'red': P.RED}[A[0]], 0, 0, 0, True)
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
for i in range(int(A[2]), int(A[3])+1):
    u = i/90; a = math.radians(-34+26*u); r = 4.75-.5*u; P.cam((r*math.sin(a), -r*math.cos(a), 1.02), (.03, 0, .43), 116, 720, 1280, sy=.17); bpy.context.view_layer.update(); sc.render.filepath = f'{out}/{i:04d}.png'; bpy.ops.render.render(write_still=True)
