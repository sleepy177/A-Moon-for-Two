"""Wind Sea old light. Architectural profiles in metres around the lens axis."""
from math import pi, sin, cos, tau
import random

# Linear colours. Material names correspond to surfaces, not separate actors.
PALETTE = {
    'Lime': (.73,.61,.43), 'Ashlar': (.42,.365,.287), 'Coping': (.60,.50,.34),
    'Oxide': (.312,.068,.041), 'Slate': (.067,.109,.135),
    'Copper': (.054,.245,.218), 'Bronze': (.36,.183,.054),
    'Iron': (.042,.070,.084), 'Oak': (.21,.079,.036),
    'Lens': (.76,.57,.246), 'Pane': (.12,.38,.42)
}


class Shell:
    def __init__(self, detail):
        self.detail = detail
        self.v, self.f, self.finish, self.uv = [], [], [], []
        self.rng = random.Random(451)

    def patch(self, rows, mat, value=1, closed=False):
        """Sweep along a wall or turn a moulding, with continuous metric UVs."""
        start = len(self.v)
        count = len(rows[0])
        from math import dist
        for j,row in enumerate(rows):
            assert len(row)==count
            self.v.extend(row)
            if not j:
                height = 0
                continue
            length = 0
            dh = dist(rows[j-1][0],row[0])
            for i in range(count if closed else count-1):
                nxt = (i+1)%count
                a = start+(j-1)*count+i
                b = start+(j-1)*count+nxt
                self.f.append((a,b,b+count,a+count))
                self.finish.append((mat,value))
                step = dist(row[i],row[nxt])
                self.uv.append([(length,height),(length+step,height),
                                (length+step,height+dh),(length,height+dh)])
                length += step
            height += dh

    def turn(self, profile, mat, n=None, center=(0,0), start=0, arc=tau, value=1):
        n = n or (64 if self.detail else 32)
        closed = arc == tau
        angles = [start+arc*i/n for i in range(n if closed else n+1)]
        rows = [[(center[0]+r*cos(a), center[1]+r*sin(a),z) for a in angles] for r,z in profile]
        self.patch(rows,mat,value,closed)

    def shaft(self):
        # Alternating masonry joints over a continuous load-bearing taper.
        self.turn([(.02,-1.4),(4.20,-1.4),(4.20,.10),(4.12,.19),(3.89,.25),
                   (3.57,1.18),(3.45,1.32),(3.35,1.46)],'Ashlar')
        self.turn([(3.46,1.18),(3.63,1.22),(3.63,1.36),(3.54,1.44),(3.30,1.47)],'Coping')
        for j in range(5 if self.detail else 0):
            for i in range(26):
                a = tau*(i+.5*(j%2))/26
                z = .28+j*.18
                r = 3.89-(z-.25)*.32/.93
                self.turn([(r-.02,z),(r+.025,z+.016),(r-.021,z+.157),(r-.08,z+.176)],
                          'Ashlar',3,start=a+.002,arc=tau/26-.004,value=self.rng.uniform(.82,1.14))
        self.turn([(3.35,1.44),(3.29,1.6),(3.12,3.4),(2.72,9.4),(2.35,15.3),
                   (2.28,17.15),(2.34,17.40)],'Lime')
        self.turn([(2.886,7.10),(2.858,7.60),(2.817,8.14),(2.77,8.91),(2.737,9.39)],'Oxide')
        for r,z in [(3.12,3.4),(2.88,7.1),(2.72,9.4),(2.35,15.3)]:
            self.turn([(r-.035,z-.08),(r+.048,z-.04),(r+.049,z+.04),(r-.03,z+.075)],'Coping')
        self.turn([(2.23,17.07),(2.45,17.15),(2.49,17.30),(2.66,17.44),
                   (2.73,17.60),(3.06,17.91),(3.18,17.99),(3.18,18.16),
                   (3.11,18.22),(1.62,18.22)],'Coping')
        self.turn([(3.15,17.98),(3.23,18.01),(3.23,18.09),(3.15,18.11)],'Slate')

    def portal(self, angle, floor, width, rise, door=False):
        # Map the archivolt onto the actual conical wall. Intrados and
        # reveal depths follow the local batter instead of floating off it.
        def pos(x,z,depth):
            base = [(0,4.20),(.19,4.12),(.25,3.89),(1.18,3.57),(1.46,3.35),
                    (1.60,3.29),(3.4,3.12),(9.4,2.72),(15.3,2.35),(17.15,2.28)]
            for (z0,r0),(z1,r1) in zip(base,base[1:]):
                if z0<=z<=z1:
                    r = r0+(r1-r0)*(z-z0)/(z1-z0)
                    if door:
                        r = 4.15
                    a = angle+x/r
                    return ((r+depth)*cos(a),(r+depth)*sin(a),z)
            raise ValueError(z)
        w = width/2
        spring = floor+rise
        def arch(t,r,d):
            return pos(r*cos(t),spring+r*sin(t),d)
        segments = 15 if self.detail else 9
        edge = .21 if door else .125
        for i in range(segments):
            a,b = pi*i/segments,pi*(i+1)/segments
            proud = .19 if i==segments//2 else .139
            profile = [(w+edge,-.025),(w+edge,proud-.02),(w+edge-.022,proud),
                       (w+.025,proud),(w,proud-.018),(w,.023)]
            if door:
                profile.insert(0,(w+edge,-1.08))
            self.patch([[arch(t,r,d) for t in (a,b)] for r,d in profile],
                       'Coping' if door else 'Slate', self.rng.uniform(.86,1.11))
        for side in (-1,1):
            for j in range(6 if door else 3):
                m = 6 if door else 3
                za,zb = floor+rise*j/m,floor+rise*(j+1)/m
                self.patch([[pos(side*x,z,d) for x,d in
                             [(w,.01),(w,.12),(w+.018,.14),(w+edge,.14),(w+edge,-1.08 if door else -.02)]]
                             [::side] for z in (za,zb)],'Coping' if door else 'Slate',.92+.07*(j%2))
        # Curved planks or leaded lights. The windows are sealed.
        for j in range(12):
            a,b = -w+width*j/12,-w+width*(j+1)/12
            top = lambda x:spring+max(0,w*w-x*x)**.5
            self.patch([[pos(x,z,.036) for x,z in ((a,floor),(b,floor))],
                        [pos(x,top(x),.036) for x in (a,b)]],
                       'Oak' if door else 'Iron',self.rng.uniform(.78,1.12))
        def trim(x0,x1,z0,z1,mat):
            # Return each strap into the panel. The vertical mullion sits
            # above the crossbars, with its back passing through the timber.
            d = .082 if x1-x0<.10 else .063
            edge=[(x0,.018),(x0,d-.006),(x0+.006,d),(x1-.006,d),(x1,d-.006),(x1,.018)]
            self.patch([[pos(x,z,depth) for x,depth in edge] for z in (z0,z1)],mat)
            for z,sign in ((z0,1),(z1,-1)):
                self.patch([[pos(x,z,k) for x in (x0,x1)][::sign] for k in (.018,d-.006)],mat)
        for z in (floor+.17,spring-.11):
            trim(-w,w,z,z+.068,'Iron' if door else 'Bronze')
        trim(-.026,.026,floor,spring+w,'Bronze')
        if door:
            for s in (-1,1):
                trim(s*.24-.037,s*.24+.037,floor+.79,floor+1.04,'Bronze')

    def gallery(self):
        # Sloped gallery soffit, spun cast-iron balusters and continuous rails.
        for j in range(32 if self.detail else 16):
            a = tau*j/(32 if self.detail else 16)
            p = [(0.073,18.19),(.073,18.30),(.045,18.34),(.033,18.43),
                 (.026,19.12),(.047,19.18),(.047,19.25)]
            self.turn(p if self.detail else [(0.046,18.19),(.046,19.25)],
                      'Iron',8 if self.detail else 5,(3*cos(a),3*sin(a)))
        for z,r in [(18.60,.026),(19.23,.053)]:
            self.turn([(3+r*cos(a*tau/8),z+r*sin(a*tau/8)) for a in range(9)],'Bronze')
        self.turn([(1.97,18.20),(1.97,18.37),(1.84,18.48),(1.84,18.93),
                   (1.92,19.02),(1.92,19.16),(1.74,19.22),(.1,19.22)],'Slate')
        for j in range(12):
            a = tau*j/12
            self.turn([(.093,19.10),(.09,19.31),(.056,19.39),(.056,21.36),(.102,21.52)],
                      'Bronze',8,(1.76*cos(a),1.76*sin(a)))
        self.turn([(1.76,19.16),(1.76,21.52)],'Pane',12)
        for z in (19.23,20.30,21.40):
            self.turn([(1.72,z-.03),(1.81,z-.025),(1.81,z+.025),(1.72,z+.03)],'Bronze',12)

    def lantern(self):
        # A fixed annular Fresnel drum on the optical pedestal.
        self.turn([(.89,19.18),(.89,19.38),(.71,19.49),(.71,19.55)],'Bronze')
        rings = 24 if self.detail else 8
        profile = []
        for i in range(rings):
            z = 19.53+1.57*i/rings
            h = 1.57/rings
            r = .751-.036*abs(2*i/rings-1)
            profile.extend([(.681,z),(r,z+h*.13),(r-.016,z+h*.94)])
        self.turn(profile,'Lens',48 if self.detail else 20)
        for z in (19.54,20.30,21.09):
            self.turn([(.66,z-.031),(.777,z-.027),(.777,z+.027),(.66,z+.033)],'Bronze')
        # Rolled copper eaves and standing seams following the curved cap.
        cap = [(2.14,21.61),(1.84,21.76),(1.55,22.03),(1.16,22.53),
               (.74,22.88),(.31,23.07),(.127,23.15)]
        self.turn([(1.67,21.36),(2.1,21.42),(2.19,21.51)]+cap,'Copper')
        for j in range(16 if self.detail else 8):
            a = tau*j/(16 if self.detail else 8)
            self.patch([[(r*cos(a+u/r),r*sin(a+u/r),z+h) for u,h in
                         [(-.024,-.012),(0,.04),(.024,-.012)]] for r,z in cap],'Bronze')
        self.turn([(.14,23.09),(.18,23.19),(.18,23.28),(.108,23.32),
                   (.165,23.45),(.092,23.56),(.043,23.59),(.012,24.37),(.001,24.375)],'Bronze',16)

    def model(self):
        self.shaft()
        for radius,level in ((5.06,-.065),(4.72,.082),(4.41,.23)):
            for sign in (-1,1):
                a=sign*.265
                self.patch([[(r*cos(a),r*sin(a),z) for r in (4.04,radius)][::-sign]
                            for z in (-.58,level-.025)],'Ashlar')
            self.turn([(radius,-.58),(radius,level-.025),(radius-.032,level),(4.04,level)],
                      'Ashlar',12,start=-.265,arc=.53)
        self.portal(0,.23,1.50,2.04,True)
        for j,z in enumerate([4.56,10.54,13.53]):
            for a in range(4):
                self.portal(a*pi/2+(j%2)*pi/4,z,.66,1.10)
        self.gallery()
        self.lantern()
        return self
