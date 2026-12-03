"""A3 drawing sheet frame + title block (matplotlib)."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, FancyArrowPatch
import datetime

A3 = (16.54, 11.69)
PROJECT = 'CCS2 → LEV DC (Type 6 / Ola S1) ACTIVE CHARGING ADAPTER  —  3.3 kW'
AUTHOR = 'Sahil Shakoor'
DATE = '05-11-2026'

def sheet(title, sheet_no, total, doc_no, style='white', rev='A', scale='NTS'):
    """Return fig, ax_drawing (ax in mm-like units 0..400 x 0..277)."""
    if style == 'blue':
        bg, fg, grid = '#0b3a6f', '#e8f1ff', '#1d5290'
    else:
        bg, fg, grid = 'white', '#111111', '#dddddd'
    fig = plt.figure(figsize=A3, facecolor=bg)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 420); ax.set_ylim(0, 297); ax.axis('off')
    ax.set_facecolor(bg)
    # borders
    ax.add_patch(Rectangle((5, 5), 410, 287, fill=False, lw=1.6, ec=fg))
    ax.add_patch(Rectangle((10, 10), 400, 277, fill=False, lw=0.8, ec=fg))
    # zone marks
    for i in range(8):
        x = 10 + 50 * i + 25
        ax.text(x, 7.5, str(i + 1), ha='center', va='center', fontsize=7, color=fg)
        ax.text(x, 289.5, str(i + 1), ha='center', va='center', fontsize=7, color=fg)
    for j, L in enumerate('FEDCBA'):
        y = 10 + 277 / 6 * j + 277 / 12
        ax.text(7.5, y, L, ha='center', va='center', fontsize=7, color=fg)
        ax.text(412.5, y, L, ha='center', va='center', fontsize=7, color=fg)
    # title block (bottom right) 180 x 32
    x0, y0, w, h = 230, 10, 180, 34
    ax.add_patch(Rectangle((x0, y0), w, h, fill=True, fc=bg, lw=1.0, ec=fg, zorder=5))
    for yy in (y0 + 10, y0 + 22):
        ax.plot([x0, x0 + w], [yy, yy], color=fg, lw=0.6, zorder=6)
    for xx in (x0 + 110, x0 + 140):
        ax.plot([xx, xx], [y0, y0 + 10], color=fg, lw=0.6, zorder=6)
    ax.plot([x0 + 110, x0 + 110], [y0 + 10, y0 + 22], color=fg, lw=0.6, zorder=6)
    ax.text(x0 + 2, y0 + 29.5, PROJECT, fontsize=7.2, color=fg, va='center', weight='bold', zorder=7)
    ax.text(x0 + 2, y0 + 25, 'Concept design — not certified. Verify against IEC 62196-3, IS 17017-2-6/-25, IEC 61851-23/-25 before build.', fontsize=4.6, color=fg, va='center', zorder=7)
    ax.text(x0 + 2, y0 + 16, title, fontsize=10.5, color=fg, va='center', weight='bold', zorder=7)
    ax.text(x0 + 112, y0 + 18.5, 'DOC No.', fontsize=4.8, color=fg, zorder=7)
    ax.text(x0 + 112, y0 + 13.2, doc_no, fontsize=7.5, color=fg, weight='bold', zorder=7)
    ax.text(x0 + 2, y0 + 6.2, 'DRAWN: ' + AUTHOR + ' / Claude', fontsize=5.5, color=fg, zorder=7)
    ax.text(x0 + 2, y0 + 2.2, 'DATE: ' + DATE, fontsize=5.5, color=fg, zorder=7)
    ax.text(x0 + 60, y0 + 6.2, 'UNITS: mm', fontsize=5.5, color=fg, zorder=7)
    ax.text(x0 + 60, y0 + 2.2, 'SCALE: ' + scale, fontsize=5.5, color=fg, zorder=7)
    ax.text(x0 + 112, y0 + 6.2, 'REV', fontsize=4.8, color=fg, zorder=7)
    ax.text(x0 + 112, y0 + 1.8, rev, fontsize=8, color=fg, weight='bold', zorder=7)
    ax.text(x0 + 142, y0 + 6.2, 'SHEET', fontsize=4.8, color=fg, zorder=7)
    ax.text(x0 + 142, y0 + 1.8, f'{sheet_no} / {total}', fontsize=8, color=fg, weight='bold', zorder=7)
    return fig, ax, fg, bg

def box(ax, x, y, w, h, text='', fc='#f4f6fa', ec='#222', fs=6.5, bold=False, r=1.5, tc=None, align='center', lw=0.9, z=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={r}', fc=fc, ec=ec, lw=lw, zorder=z))
    if text:
        if align == 'center':
            ax.text(x + w / 2, y + h / 2, text, ha='center', va='center', fontsize=fs, weight='bold' if bold else 'normal', color=tc or ec, zorder=z + 1, linespacing=1.25)
        else:
            ax.text(x + 1.5, y + h - 1.5, text, ha='left', va='top', fontsize=fs, weight='bold' if bold else 'normal', color=tc or ec, zorder=z + 1, linespacing=1.25)

def arrow(ax, p0, p1, color='#222', lw=1.2, style='-|>', ms=8, z=3, ls='-'):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=ms, color=color, lw=lw, zorder=z, linestyle=ls, shrinkA=0, shrinkB=0))

def poly(ax, pts, color='#222', lw=1.2, z=3, ls='-', arrow_end=False, ms=8):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    if arrow_end and len(pts) >= 2:
        ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, zorder=z, ls=ls, solid_capstyle='butt')
        arrow(ax, pts[-2], pts[-1], color=color, lw=lw, z=z, ms=ms, ls=ls)
    else:
        ax.plot(xs, ys, color=color, lw=lw, zorder=z, ls=ls)

def save(fig, path_base):
    fig.savefig(path_base + '.pdf', facecolor=fig.get_facecolor())
    fig.savefig(path_base + '.png', dpi=110, facecolor=fig.get_facecolor())
    plt.close(fig)

def panel(fig, ax, rect, title, build, fg='#111', pad=1.0, fontsize=7.0, unit=2.5, ec='#adb5bd'):
    """rect = (x, y, w, h) in sheet mm. build(d, elm) adds elements. Returns (ax2, drawing)."""
    import schemdraw, schemdraw.elements as elm
    x, y, w, h = rect
    ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=ec, lw=0.7, ls='-'))
    ax.text(x + 2, y + h - 3.2, title, fontsize=7.4, weight='bold', color=fg, va='center')
    ax2 = fig.add_axes([(x + 2) / 420, (y + 2) / 297, (w - 4) / 420, (h - 9) / 297])
    d = schemdraw.Drawing(canvas=ax2)
    d.config(fontsize=fontsize, lw=1.0, unit=unit)
    extra = build(d, elm, ax2)
    d.draw(show=False)
    bb = d.get_bbox()
    ax2.set_xlim(bb.xmin - pad, bb.xmax + pad); ax2.set_ylim(bb.ymin - pad, bb.ymax + pad)
    ax2.set_aspect('equal'); ax2.axis('off')
    if callable(extra):
        extra()
    return ax2, d

def ic_box(d, elm, x, y, w, h, left=(), right=(), top=(), bottom=(), title='', fs=6.0, tfs=7.0, stub=1.0, pitch=None, color='black', pin_color='#5f3dc4'):
    """Draw an IC rectangle with named pins using schemdraw Lines/Labels.  (x,y)=lower-left.
    left/right lists are listed top->bottom; returns dict name->pin end point."""
    pts = {}
    L = lambda a, b: d.add(elm.Line().at(a).to(b).color(color))
    L((x, y), (x + w, y)); L((x + w, y), (x + w, y + h)); L((x + w, y + h), (x, y + h)); L((x, y + h), (x, y))
    def side_pins(names, side):
        n = len(names)
        if n == 0:
            return
        if side in ('left', 'right'):
            p = pitch or h / (n + 1)
            for i, nm in enumerate(names):
                yy = y + h - p * (i + 1) if pitch is None else y + h - (h - p * (n - 1)) / 2 - p * i
                if side == 'left':
                    L((x - stub, yy), (x, yy)); pts[nm] = (x - stub, yy)
                    d.add(elm.Label().at((x + 0.15, yy)).label(nm, fontsize=fs, halign='left', valign='center'))
                else:
                    L((x + w, yy), (x + w + stub, yy)); pts[nm] = (x + w + stub, yy)
                    d.add(elm.Label().at((x + w - 0.15, yy)).label(nm, fontsize=fs, halign='right', valign='center'))
        else:
            p = w / (n + 1)
            for i, nm in enumerate(names):
                xx = x + p * (i + 1)
                if side == 'top':
                    L((xx, y + h), (xx, y + h + stub)); pts[nm] = (xx, y + h + stub)
                    d.add(elm.Label().at((xx, y + h - 0.35)).label(nm, fontsize=fs, halign='center', valign='top'))
                else:
                    L((xx, y), (xx, y - stub)); pts[nm] = (xx, y - stub)
                    d.add(elm.Label().at((xx, y + 0.35)).label(nm, fontsize=fs, halign='center', valign='bottom'))
    side_pins(left, 'left'); side_pins(right, 'right'); side_pins(top, 'top'); side_pins(bottom, 'bottom')
    if title:
        d.add(elm.Label().at((x + w / 2, y + h / 2)).label(title, fontsize=tfs, halign='center', valign='center'))
    return pts
