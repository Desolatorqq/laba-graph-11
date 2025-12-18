import math
import tkinter as tk

W, H = 800, 600
CENTER = (W//2, H//2)

phi = (1 + math.sqrt(5)) / 2.0
_raw_vertices = [
    (0,  1,  phi),
    (0, -1,  phi),
    (0,  1, -phi),
    (0, -1, -phi),

    (1,  phi, 0),
    (-1,  phi, 0),
    (1, -phi, 0),
    (-1, -phi, 0),

    (phi, 0,  1),
    (-phi, 0,  1),
    (phi, 0, -1),
    (-phi, 0, -1)
]

def normalize(verts, scale=200):

    n = len(verts)
    cx = sum(x for x,_,_ in verts)/n
    cy = sum(y for _,y,_ in verts)/n
    cz = sum(z for _,_,z in verts)/n
    shifted = [(x-cx, y-cy, z-cz) for (x,y,z) in verts]
    maxc = max(abs(c) for v in shifted for c in v)
    if maxc == 0:
        maxc = 1.0
    f = scale / maxc
    return [(x*f, y*f, z*f) for (x,y,z) in shifted]

VERTS = normalize(_raw_vertices, scale=180)

def build_edges(verts):
    n = len(verts)
    dists = []
    for i in range(n):
        xi, yi, zi = verts[i]
        for j in range(i+1, n):
            xj, yj, zj = verts[j]
            d = math.sqrt((xi-xj)**2 + (yi-yj)**2 + (zi-zj)**2)
            dists.append(d)
    dists = sorted(d for d in dists if d > 1e-9)
    edge_len = dists[0]
    tol = edge_len * 1.05
    edges = []
    for i in range(n):
        xi, yi, zi = verts[i]
        for j in range(i+1, n):
            xj, yj, zj = verts[j]
            d = math.sqrt((xi-xj)**2 + (yi-yj)**2 + (zi-zj)**2)
            if d <= tol:
                edges.append((i,j))
    return edges

EDGES = build_edges(VERTS)

def rot_x(p, a):
    x,y,z = p
    c = math.cos(a); s = math.sin(a)
    return (x, y*c - z*s, y*s + z*c)

def rot_y(p, a):
    x,y,z = p
    c = math.cos(a); s = math.sin(a)
    return (x*c + z*s, y, -x*s + z*c)

def rot_z(p, a):
    x,y,z = p
    c = math.cos(a); s = math.sin(a)
    return (x*c - y*s, x*s + y*c, z)

def rotate_all(verts, ax=0.0, ay=0.0, az=0.0):
    res = []
    for p in verts:
        p1 = rot_x(p, ax)
        p2 = rot_y(p1, ay)
        p3 = rot_z(p2, az)
        res.append(p3)
    return res

def orthographic(p):
    x,y,z = p
    return (x, y)

def central(p, d=400.0):
    x,y,z = p
    if abs(z) < 1e-6:
        z = 1e-6 if z >= 0 else -1e-6
    xp = d * x / z
    yp = d * y / z
    return (xp, yp)

class App:
    def __init__(self, master):
        self.master = master
        master.title("LR Variant 9 - Icosahedron")
        self.canvas = tk.Canvas(master, width=W, height=H, bg='white')
        self.canvas.pack()

        frame = tk.Frame(master)
        frame.pack(pady=4)
        self.proj = 'central'  
        btn_proj = tk.Button(frame, text="Perspective / Orthographic", command=self.toggle_proj)
        btn_proj.pack(side='left', padx=4)
        btn_rot = tk.Button(frame, text="Rotate (One Step)", command=self.one_rotation)
        btn_rot.pack(side='left', padx=4)
        btn_reset = tk.Button(frame, text="Reset", command=self.reset_view)
        btn_reset.pack(side='left', padx=4)

        self.verts = list(VERTS)  
        self.d = 400.0           
        self.scale_screen = 1.0    
        self.offset = CENTER

        self.draw()

    def toggle_proj(self):
        self.proj = 'ortho' if self.proj == 'central' else 'central'
        self.draw()

    def one_rotation(self):
        ay = math.radians(20)
        ax = math.radians(10)
        az = 0.0
        self.verts = rotate_all(self.verts, ax=ax, ay=ay, az=az)
        self.draw()

    def reset_view(self):
        self.verts = list(VERTS)
        self.d = 400.0
        self.scale_screen = 1.0
        self.proj = 'central'
        self.draw()

    def project_and_map(self, p):
        if self.proj == 'central':
            xp, yp = central(p, d=self.d)
        else:
            xp, yp = orthographic(p)
        sx = xp * self.scale_screen + self.offset[0]
        sy = -yp * self.scale_screen + self.offset[1]  
        return (sx, sy)

    def draw(self):
        self.canvas.delete("all")
        projected = [self.project_and_map(p) for p in self.verts]

        for i,j in EDGES:
            x1,y1 = projected[i]
            x2,y2 = projected[j]
            self.canvas.create_line(x1, y1, x2, y2, width=2)

        mode = "Perspective (Central)" if self.proj == 'central' else "Orthographic"
        txt = f"Projection: {mode}    Central Formula: x' = d*x/z, y' = d*y/z  (d={int(self.d)})"
        self.canvas.create_text(10, H-10, anchor='sw', text=txt, font=("Arial", 10))

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()