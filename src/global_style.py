"""Shared chart style (light surface, validated default palette of the dataviz method)."""
import os, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
INK, INK2, GRID, AXIS = '#191919', '#666666', '#e7e7e7', '#c2c2c2'; S1, S2, S3, S4, S5 = '#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac'; GOOD, CRIT = '#0aac23', '#dc3c3d'; GREY = '#b9b9b9'; WOOD = '#dedede'
BLUES = ['#ffffff', '#cce3fd', '#b6d5f8', '#9dc8f7', '#84b9f3', '#6aabf1', '#519ced', '#338ced', '#257de0', '#2370cd', '#1b64be', '#1757ac', '#0f4a96', '#0e3d7e']
plt.rcParams.update({'figure.facecolor': 'white', 'axes.facecolor': 'white', 'savefig.facecolor': 'white', 'font.family': 'DejaVu Sans', 'font.size': 9.5, 'text.color': INK, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.edgecolor': AXIS, 'axes.linewidth': .8, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': .8, 'axes.axisbelow': True, 'axes.spines.top': False, 'axes.spines.right': False, 'xtick.major.size': 0, 'ytick.major.size': 0, 'lines.linewidth': 2, 'lines.solid_capstyle': 'round', 'legend.frameon': False, 'axes.titlesize': 11, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'figure.dpi': 100, 'savefig.dpi': 170})
def save(fig, path): fig.savefig(path, bbox_inches='tight', pad_inches=.15); plt.close(fig); print('wrote', os.path.basename(path))
