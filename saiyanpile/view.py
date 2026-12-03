"""Static Agg rendering. Display sampling never touches the computational mesh."""
from io import BytesIO
import threading
import numpy as np
import matplotlib
matplotlib.use("Agg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import Normalize
from matplotlib.ticker import FormatStrFormatter
from matplotlib import colormaps
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

RENDER_LOCK = threading.Lock()
MAX_PREVIEW_FACES = 20000


def render(mesh, angle=45, dark=False):
    with RENDER_LOCK:
        bg = "#111820" if dark else "#FFFFFF"
        fg = "#EDF3F5" if dark else "#172832"
        fig = Figure(figsize=(8, 5.2), dpi=140, facecolor=bg)
        FigureCanvasAgg(fig)
        ax = fig.add_subplot(111, projection="3d", computed_zorder=False)
        ax.set_facecolor(bg)
        count = len(mesh.faces)
        indices = np.linspace(0, count - 1, min(count, MAX_PREVIEW_FACES), dtype=int)
        triangles = mesh.points[mesh.faces[indices]].copy()
        origin = mesh.points[:, :2].min(axis=0)
        triangles[:, :, :2] -= origin
        zmin,zmax = mesh.stats['zmin'],mesh.stats['zmax']
        flat = zmax == zmin
        norm = Normalize(zmin-.5,zmax+.5) if flat else Normalize(zmin,zmax)
        colors = colormaps['viridis'](norm(triangles[:, :, 2].mean(axis=1)))
        coll = Poly3DCollection(triangles, facecolors=colors,
                                edgecolors=(.1,.2,.2,.20) if len(indices) < 8000 else 'none', linewidths=.18)
        ax.add_collection3d(coll)
        span = np.ptp(mesh.points, axis=0)
        ax.set_xlim(0, max(span[0], .01))
        ax.set_ylim(0, max(span[1], .01))
        zrange = max(span[2], max(span[:2]) * .02, .01)
        zmid = (mesh.stats['zmin'] + mesh.stats['zmax']) / 2
        ax.set_zlim(zmid-zrange/2, zmid+zrange/2)
        ax.set_box_aspect((max(span[0], .01), max(span[1], .01), zrange))
        ax.set_proj_type('ortho')
        ax.view_init(elev=35.264, azim=angle)
        ax.set_axis_off()
        scalar = matplotlib.cm.ScalarMappable(norm=norm, cmap='viridis')
        colorbar = fig.colorbar(scalar, ax=ax, shrink=.65, pad=.02, fraction=.035)
        colorbar.set_label('Rzędna [m]', color=fg, fontsize=10)
        colorbar.set_ticks([zmin] if flat else np.linspace(zmin,zmax,6))
        colorbar.ax.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
        colorbar.ax.tick_params(colors=fg, labelsize=9)
        if count > MAX_PREVIEW_FACES:
            fig.text(.05,.04, f'Podgląd: {len(indices):,} z {count:,} trójkątów. Obliczenia: pełna siatka.', color=fg, fontsize=8)
        fig.subplots_adjust(left=0, right=.88, top=1, bottom=.08)
        buffer = BytesIO()
        fig.savefig(buffer, format='png', facecolor=bg)
        fig.clear()
        return buffer.getvalue()
