"""v1: первая версия — тонкая ножка + шарообразная диско-шапка."""
from __future__ import annotations
import math, os
from dataclasses import dataclass, field

OUT = os.path.dirname(os.path.abspath(__file__))
# пишет в корень репо при вызове из корневого runner; здесь — рядом
OBJ = os.path.join(OUT, "mushroom_disco_house.obj")
MTL = os.path.join(OUT, "mushroom_disco_house.mtl")

CAP_DIAMETER, TOTAL_HEIGHT, STEM_HEIGHT = 1.0, 1.5, 0.92
STEM_R0, STEM_R1 = 0.28, 0.24

@dataclass
class Mesh:
    name: str; material: str
    verts: list = field(default_factory=list)
    faces: list = field(default_factory=list)
    def add_vert(self, x, y, z):
        self.verts.append((x, y, z)); return len(self.verts)
    def add_face(self, *idxs): self.faces.append(list(idxs))

def cylinder_tapered(name, material, z0, z1, r0, r1, segments=48, door_gap=None, bulge=0.06):
    m = Mesh(name, material); rings = 10
    for i in range(rings + 1):
        t = i / rings; z = z0 + (z1 - z0) * t
        b = 1.0 + bulge * math.sin(t * math.pi)
        r = (r0 * (1 - t) + r1 * t) * b
        for s in range(segments):
            a = 2 * math.pi * s / segments
            m.add_vert(r * math.cos(a), r * math.sin(a), z)
    for i in range(rings):
        for s in range(segments):
            if door_gap and i < int(rings * 0.48):
                ac, hw = door_gap
                ang = 2 * math.pi * s / segments
                d = (ang - ac + math.pi) % (2 * math.pi) - math.pi
                if abs(d) < hw: continue
            a = i * segments + s; b = i * segments + (s + 1) % segments
            c = (i + 1) * segments + (s + 1) % segments; d_ = (i + 1) * segments + s
            m.add_face(a + 1, b + 1, c + 1, d_ + 1)
    top = m.add_vert(0, 0, z1); bot = m.add_vert(0, 0, z0); tr = rings * segments
    for s in range(segments):
        m.add_face(top, tr + s + 1, tr + (s + 1) % segments + 1)
        m.add_face(bot, (s + 1) % segments + 1, s + 1)
    return m

def box(name, material, cx, cy, cz, sx, sy, sz):
    m = Mesh(name, material); hx, hy, hz = sx/2, sy/2, sz/2
    for p in [(cx-hx,cy-hy,cz-hz),(cx+hx,cy-hy,cz-hz),(cx+hx,cy+hy,cz-hz),(cx-hx,cy+hy,cz-hz),
              (cx-hx,cy-hy,cz+hz),(cx+hx,cy-hy,cz+hz),(cx+hx,cy+hy,cz+hz),(cx-hx,cy+hy,cz+hz)]:
        m.add_vert(*p)
    for f in ((1,2,3,4),(5,8,7,6),(1,5,6,2),(2,6,7,3),(3,7,8,4),(4,8,5,1)):
        m.add_face(*f)
    return m

def disco_cap(name, material):
    m = Mesh(name, material); radius = CAP_DIAMETER / 2
    cz = STEM_HEIGHT + (TOTAL_HEIGHT - STEM_HEIGHT) * 0.22
    seg_u, seg_v = 24, 10; z_cut = STEM_HEIGHT + 0.02
    def spot(u, v):
        theta = u * 2 * math.pi
        phi = (1.0 - v) * (math.pi * 0.55)
        x = radius * math.sin(phi) * math.cos(theta)
        y = radius * math.sin(phi) * math.sin(theta)
        z = cz + radius * math.cos(phi) * ((TOTAL_HEIGHT - STEM_HEIGHT) / CAP_DIAMETER * 1.05)
        return x, y, z
    # scale height to TOTAL_HEIGHT
    grid = [[0]*(seg_u+1) for _ in range(seg_v+1)]
    for iv in range(seg_v+1):
        for iu in range(seg_u+1):
            grid[iv][iu] = m.add_vert(*spot(iu/seg_u, iv/seg_v))
    # normalize Z to peak TOTAL_HEIGHT
    zs = [v[2] for v in m.verts]; zmin, zmax = min(zs), max(zs)
    scale = (TOTAL_HEIGHT - z_cut) / max(zmax - zmin, 1e-6)
    m.verts = [(x, y, z_cut + (z - zmin) * scale) for x, y, z in m.verts]
    for iv in range(seg_v):
        for iu in range(seg_u):
            a,b,c,d = grid[iv][iu], grid[iv][iu+1], grid[iv+1][iu+1], grid[iv+1][iu]
            va,vb,vc,vd = m.verts[a-1], m.verts[b-1], m.verts[c-1], m.verts[d-1]
            m.add_face(m.add_vert(*va), m.add_vert(*vb), m.add_vert(*vc), m.add_vert(*vd))
    center = m.add_vert(0,0,z_cut); ring=[]
    for iu in range(seg_u):
        a=2*math.pi*iu/seg_u; ring.append(m.add_vert(radius*0.78*math.cos(a), radius*0.78*math.sin(a), z_cut))
    for iu in range(seg_u): m.add_face(center, ring[(iu+1)%seg_u], ring[iu])
    return m

def write_mtl(path):
    open(path,"w",encoding="utf-8").write("""newmtl StemCream
Kd 0.92 0.84 0.72
Ks 0.15 0.15 0.15
Ns 20
illum 2
newmtl DoorMagenta
Kd 0.55 0.12 0.35
Ks 0.25 0.15 0.2
Ns 40
illum 2
newmtl WindowGlass
Kd 0.45 0.75 0.95
Ks 0.8 0.8 0.9
Ns 120
illum 2
newmtl AwningPink
Kd 0.95 0.45 0.70
Ks 0.35 0.25 0.3
Ns 50
illum 2
newmtl DiscoPink
Kd 1.00 0.35 0.72
Ks 0.70 0.55 0.65
Ns 80
illum 2
newmtl CapRimChrome
Kd 1.00 0.75 0.90
Ks 0.80 0.75 0.80
Ns 100
illum 2
newmtl FootprintDim
Kd 0.25 0.25 0.28
Ks 0.05 0.05 0.05
Ns 5
illum 1
""")

def write_obj(path, meshes):
    with open(path,"w",encoding="utf-8") as f:
        f.write("# v1 ball stem mushroom\n"); f.write(f"mtllib {os.path.basename(MTL)}\n"); f.write("o MushroomV1\n")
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
    door_angle = -math.pi/2
    meshes = [
        cylinder_tapered("Stem_House","StemCream",0,STEM_HEIGHT,STEM_R0,STEM_R1,door_gap=(door_angle,0.28)),
        box("Door","DoorMagenta",0,-STEM_R0*0.78,0.22,0.20,0.04,0.40),
        box("DoorAwning","AwningPink",0,-STEM_R0*0.95,0.46,0.26,0.14,0.04),
        disco_cap("DiscoCap","DiscoPink"),
        cylinder_tapered("Footprint_1m","FootprintDim",-0.01,0,CAP_DIAMETER/2,CAP_DIAMETER/2,segments=64,bulge=0),
    ]
    write_mtl(MTL); write_obj(OBJ, meshes)
    print("v1 ->", OBJ)

if __name__ == "__main__":
    main()
