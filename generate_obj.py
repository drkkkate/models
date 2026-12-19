"""v2: зонтик-шляпка + блеск, ниже/толще ножка (фикс «палки»)."""
from __future__ import annotations
import math, os
from dataclasses import dataclass, field

OUT = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.join(OUT, "mushroom_disco_house.obj")
MTL = os.path.join(OUT, "mushroom_disco_house.mtl")

CAP_DIAMETER, TOTAL_HEIGHT, STEM_HEIGHT = 1.0, 1.5, 0.78
STEM_R_BASE, STEM_R_MID, STEM_R_NECK = 0.32, 0.34, 0.22

@dataclass
class Mesh:
    name: str; material: str
    verts: list = field(default_factory=list)
    faces: list = field(default_factory=list)
    def add_vert(self, x, y, z):
        self.verts.append((x, y, z)); return len(self.verts)
    def add_face(self, *idxs): self.faces.append(list(idxs))

def stem_profile(t):
    if t < 0.15:
        k = t / 0.15
        return STEM_R_BASE * 1.12 * (1 - k) + STEM_R_BASE * k
    if t < 0.75:
        k = (t - 0.15) / 0.60
        return (STEM_R_BASE * (1 - k) + STEM_R_MID * k) * (1.0 + 0.08 * math.sin(k * math.pi))
    k = (t - 0.75) / 0.25
    return STEM_R_MID * (1 - k) + STEM_R_NECK * k

def make_stem():
    m = Mesh("Stem_House", "StemCream"); rings, seg = 14, 56
    door_c, door_w = -math.pi / 2, 0.36
    for i in range(rings + 1):
        t = i / rings; z = STEM_HEIGHT * t; r = stem_profile(t)
        for s in range(seg):
            a = 2 * math.pi * s / seg
            m.add_vert(r * math.cos(a), r * math.sin(a), z)
    for i in range(rings):
        for s in range(seg):
            if i < int(rings * 0.55):
                ang = 2 * math.pi * s / seg
                d = (ang - door_c + math.pi) % (2 * math.pi) - math.pi
                if abs(d) < door_w: continue
            a = i*seg+s; b=i*seg+(s+1)%seg; c=(i+1)*seg+(s+1)%seg; d_=(i+1)*seg+s
            m.add_face(a+1,b+1,c+1,d_+1)
    top=m.add_vert(0,0,STEM_HEIGHT); bot=m.add_vert(0,0,0); tr=rings*seg
    for s in range(seg):
        m.add_face(top, tr+s+1, tr+(s+1)%seg+1)
        m.add_face(bot, (s+1)%seg+1, s+1)
    return m

def box(name, mat, cx, cy, cz, sx, sy, sz):
    m = Mesh(name, mat); hx,hy,hz=sx/2,sy/2,sz/2
    for p in [(cx-hx,cy-hy,cz-hz),(cx+hx,cy-hy,cz-hz),(cx+hx,cy+hy,cz-hz),(cx-hx,cy+hy,cz-hz),
              (cx-hx,cy-hy,cz+hz),(cx+hx,cy-hy,cz+hz),(cx+hx,cy+hy,cz+hz),(cx-hx,cy+hy,cz+hz)]:
        m.add_vert(*p)
    for f in ((1,2,3,4),(5,8,7,6),(1,5,6,2),(2,6,7,3),(3,7,8,4),(4,8,5,1)): m.add_face(*f)
    return m

def umbrella_cap():
    m = Mesh("DiscoCap", "DiscoPink"); R = CAP_DIAMETER/2
    z0, z_peak = STEM_HEIGHT - 0.04, TOTAL_HEIGHT
    seg_u, seg_v = 28, 12
    def spot(u, v):
        th = u*2*math.pi; t = 1.0-v
        z = z0 + 0.08 + (z_peak-z0-0.08)*(v**0.5) - 0.12*(t**4)
        xy = R*(t**0.75)
        return xy*math.cos(th), xy*math.sin(th), z
    grid=[[0]*(seg_u+1) for _ in range(seg_v+1)]
    for iv in range(seg_v+1):
        for iu in range(seg_u+1):
            grid[iv][iu]=m.add_vert(*spot(iu/seg_u, iv/seg_v))
    for iv in range(seg_v):
        for iu in range(seg_u):
            a,b,c,d=grid[iv][iu],grid[iv][iu+1],grid[iv+1][iu+1],grid[iv+1][iu]
            va,vb,vc,vd=m.verts[a-1],m.verts[b-1],m.verts[c-1],m.verts[d-1]
            m.add_face(m.add_vert(*va),m.add_vert(*vb),m.add_vert(*vc),m.add_vert(*vd))
    uc=m.add_vert(0,0,z0+0.02); ring=[]
    for iu in range(seg_u):
        ex,ey,ez=spot(iu/seg_u,0.0); ring.append(m.add_vert(ex,ey,ez+0.01))
    for iu in range(seg_u): m.add_face(uc, ring[(iu+1)%seg_u], ring[iu])
    return m

def write_mtl(path):
    open(path,"w",encoding="utf-8").write("""newmtl StemCream
Kd 0.95 0.88 0.78
Ks 0.85 0.80 0.70
Ns 280
illum 2
newmtl DoorMagenta
Kd 0.65 0.10 0.38
Ks 0.90 0.45 0.70
Ns 320
illum 2
newmtl AwningPink
Kd 1.00 0.45 0.75
Ks 0.95 0.70 0.85
Ns 350
illum 2
newmtl DiscoPink
Kd 1.00 0.28 0.68
Ks 1.00 0.95 1.00
Ns 900
illum 3
Ke 0.35 0.08 0.22
newmtl FootprintDim
Kd 0.18 0.18 0.20
Ks 0.05 0.05 0.05
Ns 5
illum 1
""")

def write_obj(path, meshes):
    with open(path,"w",encoding="utf-8") as f:
        f.write("# v2 umbrella shiny\n"); f.write(f"mtllib {os.path.basename(MTL)}\n"); f.write("o MushroomV2\n")
        off=0
        for mesh in meshes:
            f.write(f"\ng {mesh.name}\nusemtl {mesh.material}\n")
            for x,y,z in mesh.verts: f.write(f"v {x:.6f} {y:.6f} {z:.6f}\n")
            for face in mesh.faces: f.write("f "+" ".join(str(i+off) for i in face)+"\n")
            off += len(mesh.verts)

def main(out_obj=None, out_mtl=None):
    global OBJ, MTL
    if out_obj: OBJ = out_obj
    if out_mtl: MTL = out_mtl
    meshes=[
        make_stem(),
        box("Door","DoorMagenta",0,-STEM_R_MID*0.92,0.26,0.28,0.05,0.48),
        box("DoorAwning","AwningPink",0,-STEM_R_MID*1.05,0.54,0.34,0.16,0.045),
        umbrella_cap(),
        box("Footprint_1m","FootprintDim",0,0,-0.005,CAP_DIAMETER,CAP_DIAMETER,0.01),
    ]
    write_mtl(MTL); write_obj(OBJ, meshes)
    print("v2 ->", OBJ)

if __name__ == "__main__":
    main()
