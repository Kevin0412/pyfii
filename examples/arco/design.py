"""Canon in D • Arco / 弓弦. PyFii F400 simulation only.
Run with the pinned repository on PYTHONPATH. See README.md."""
from pathlib import Path
import os, sys, warnings, math
import numpy as np
import pyfii as pf
ROOT=Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "tools/choreo_agent/project_template/scripts"))
os.chdir(ROOT)
from function import move2, custom_points, verify_timed_clearance, auto_init, wait_until
N=9
windows={'S01':(4,14),'S02':(14,23),'S03':(23,30),'S04':(30,40),'S05':(40,50),'S06':(50,61),'LAND':None}

def blend(a,b,q):
    return '#'+''.join('%02x'%round((1-q)*int(a[j:j+2],16)+q*int(b[j:j+2],16)) for j in (1,3,5))

def accent(name,s,p,colors):
    # Theme colours follow the visible contour, independent of vehicle ID.
    c1,c2,c3=colors
    if name in ('Flight','Feather'):
        base=c1 if s<4 else c2
        rank=[0,1,2,3,6,5,4,5,4][s]/6
    elif name=='Plus':
        base=c3 if s==0 else c2 if s<5 else c1
        rank=[0,.5,1,.5,1,.5,1,.5,1][s]
    elif name=='Diamond':
        base=c3 if s==8 else c1 if s%2==0 else c2
        rank=s/8
    elif name in ('Cross','Turn'):
        base=c1 if s<5 else c2
        rank=(s%5)/4
        if s==(2 if name=='Cross' else 0):base=c3
    elif name in ('Heart','Resonance'):
        base=c3 if s==8 else c1 if s in (1,2,6,7) else c2
        rank=min(s,8-s)/4
    else:
        rank=abs(4-s)/4
        base=blend(c1,c2,rank)
    if name in ('Undertow','Weave','Cascade','Shift'):rank=s/8
    q=math.exp(-((p-.23-.45*rank)/.17)**2)
    tint=blend(base,c3,q*.85)
    if name=='Resonance':
        tint=blend(tint,'#ffc688',min(1,p*1.4))
        tint=blend(tint,'#804223',max(0,p-.6)*2.2)
    return tint

def S01(drones):
    # === PYFII_AGENT_SEGMENT_START id=S01 locked=false ===
    # role: 引弓
    # motifs: 琴弦拉开与回弹
    # beat: 中心先起，左右依次跟随
    # formation: 弧顶翻转成双谷
    # lighting: 月白过渡至湖蓝
    start_positions=[(34,245,184), (95,277,155), (156,308,126), (218,340,97), (280,370,85), (342,340,97), (404,308,126), (465,277,155), (526,245,184)]
    for i,drone in enumerate(drones):
        x,y,z=start_positions[i]
        drone.X=drone.x=x
        drone.Y=drone.y=y
        drone.takeoff(1,z)
        drone.TurnOnAll('#31488c')
        drone.delay(abs(i-4)*130)
        for j in range(12):
            drone.TurnOnAll(blend('#31488c','#86bbff',j/11))
            drone.delay(150)
    wait_until(drones,4)
    auto_init(drones)
    palette=["#c3ffff","#337dff","#ffffff"]
    prev=[(d.x,d.y,d.z) for d in drones]
    # Absolute window end (ms), lit hold (ms), launch offsets, contour indices,
    # fixed destination of each individual drone. Offline paths are already assigned.
    frames=[
        ('Arch',8400, 1080, [620,310,155,465,310,465,0,155,620], [0,2,3,1,6,7,4,5,8],
         custom_points([(49,114,108), (149,170,223), (218,144,247), (41,278,173), (446,301,238), (496,219,172), (280,103,250), (343,156,250), (515,121,107)],n=N)),
        ('Undertow',10800, 0, [190,0,95,285,570,665,380,475,760], [2,0,1,3,6,7,4,5,8],
         custom_points([(166,64,150), (27,203,236), (91,162,193), (166,236,91), (321,219,145), (360,153,192), (234,93,91), (271,159,101), (386,84,220)],n=N)),
        ('W',14000, 365, [100,200,240,240,100,200,0,0,440], [1,0,3,5,7,8,2,6,4],
         custom_points([(103,222,178), (106,79,244), (215,274,180), (334,180,177), (442,177,177), (466,108,250), (170,187,90), (374,110,101), (280,18,232)],n=N)),
    ]
    for name,end,hold,delays,slots,targets in frames:
        span=end-drones[0].time
        flights=[span-hold-d for d in delays]
        ok,clearance,pair=verify_timed_clearance(prev,targets,delays,flights)
        assert ok,(name,clearance,pair)
        for i,drone in enumerate(drones):
            if delays[i]: drone.delay(delays[i])
            move2(drone,targets[i],flights[i])
            length=span-delays[i]
            old=getattr(drone,'tint','#86bbff')
            for j in range(17):
                color=accent(name,slots[i],j/16,palette)
                drone.tint=blend(old,color,min(1,(j+1)/4))
                drone.TurnOnAll(drone.tint)
                drone.delay(round(length*(j+1)/17)-round(length*j/17))
        prev=targets
        assert all(d.time==end for d in drones)
    # === PYFII_AGENT_SEGMENT_END S01 ===

def S02(drones):
    # === PYFII_AGENT_SEGMENT_START id=S02 locked=false ===
    # role: 应答
    # motifs: 由左至右推进
    # beat: 尖端先走，尾羽跟进
    # formation: 箭头横移
    # lighting: 金尖和青羽
    auto_init(drones)
    palette=["#32d9ff","#ffad38","#fffbd5"]
    prev=[(d.x,d.y,d.z) for d in drones]
    # Absolute window end (ms), lit hold (ms), launch offsets, contour indices,
    # fixed destination of each individual drone. Offline paths are already assigned.
    frames=[
        ('Shift',17200, 0, [800,400,600,300,100,0,700,200,500], [0,4,2,5,7,8,1,6,3],
         custom_points([(17,174,101), (219,8,223), (90,207,186), (230,181,222), (317,183,139), (349,111,109), (81,125,142), (274,122,183), (149,161,220)],n=N)),
        ('Feather',20100, 80, [320,230,420,120,120,0,220,230,120], [1,6,0,7,5,4,2,8,3],
         custom_points([(55,289,177), (252,123,250), (77,49,172), (319,354,120), (312,233,224), (372,195,175), (211,47,172), (248,199,87), (277,294,177)],n=N)),
        ('Flight',23000, 700, [270,200,340,100,100,0,200,130,200], [1,6,0,7,5,4,8,3,2],
         custom_points([(278,213,176), (400,77,241), (195,136,174), (524,257,127), (495,189,219), (513,109,174), (379,8,115), (444,136,174), (369,178,175)],n=N)),
    ]
    for name,end,hold,delays,slots,targets in frames:
        span=end-drones[0].time
        flights=[span-hold-d for d in delays]
        ok,clearance,pair=verify_timed_clearance(prev,targets,delays,flights)
        assert ok,(name,clearance,pair)
        for i,drone in enumerate(drones):
            if delays[i]: drone.delay(delays[i])
            move2(drone,targets[i],flights[i])
            length=span-delays[i]
            old=getattr(drone,'tint','#86bbff')
            for j in range(17):
                color=accent(name,slots[i],j/16,palette)
                drone.tint=blend(old,color,min(1,(j+1)/4))
                drone.TurnOnAll(drone.tint)
                drone.delay(round(length*(j+1)/17)-round(length*j/17))
        prev=targets
        assert all(d.time==end for d in drones)
    # === PYFII_AGENT_SEGMENT_END S02 ===

def S03(drones):
    # === PYFII_AGENT_SEGMENT_START id=S03 locked=false ===
    # role: 换弓
    # motifs: 先交叉再解开
    # beat: 中心起势，两端延迟
    # formation: 双斜线共用一颗亮星
    # lighting: 交叉双色
    auto_init(drones)
    palette=["#ff6333","#38eaff","#ffffff"]
    prev=[(d.x,d.y,d.z) for d in drones]
    # Absolute window end (ms), lit hold (ms), launch offsets, contour indices,
    # fixed destination of each individual drone. Offline paths are already assigned.
    frames=[
        ('Cross',27500, 980, [480,240,480,240,480,480,240,0,240], [0,6,5,7,8,4,3,2,1],
         custom_points([(105,139,94), (193,137,216), (135,60,241), (384,225,129), (448,120,97), (421,50,239), (359,91,211), (280,182,176), (179,210,130)],n=N)),
        ('Mirrors',30000, 100, [130,130,0,260,130,0,130,420,260], [1,2,0,4,5,7,6,8,3],
         custom_points([(122,188,238), (159,68,109), (38,125,165), (318,122,165), (438,189,239), (508,98,165), (415,114,102), (280,58,233), (242,123,165)],n=N)),
    ]
    for name,end,hold,delays,slots,targets in frames:
        span=end-drones[0].time
        flights=[span-hold-d for d in delays]
        ok,clearance,pair=verify_timed_clearance(prev,targets,delays,flights)
        assert ok,(name,clearance,pair)
        for i,drone in enumerate(drones):
            if delays[i]: drone.delay(delays[i])
            move2(drone,targets[i],flights[i])
            length=span-delays[i]
            old=getattr(drone,'tint','#86bbff')
            for j in range(17):
                color=accent(name,slots[i],j/16,palette)
                drone.tint=blend(old,color,min(1,(j+1)/4))
                drone.TurnOnAll(drone.tint)
                drone.delay(round(length*(j+1)/17)-round(length*j/17))
        prev=targets
        assert all(d.time==end for d in drones)
    # === PYFII_AGENT_SEGMENT_END S03 ===

def S04(drones):
    # === PYFII_AGENT_SEGMENT_START id=S04 locked=false ===
    # role: 绕弦
    # motifs: 弦波转为十字星
    # beat: 从左向右传递后反向
    # formation: 波浪和十字星
    # lighting: 冷暖交织
    auto_init(drones)
    palette=["#ff79d4","#4af2ff","#ffffe1"]
    prev=[(d.x,d.y,d.z) for d in drones]
    # Absolute window end (ms), lit hold (ms), launch offsets, contour indices,
    # fixed destination of each individual drone. Offline paths are already assigned.
    frames=[
        ('Unwind',32000, 0, [280,0,210,350,560,490,420,140,70], [4,0,3,5,8,7,6,2,1],
         custom_points([(280,168,243), (74,134,119), (216,244,203), (341,220,223), (489,142,139), (416,80,107), (360,31,154), (197,44,129), (140,93,103)],n=N)),
        ('Weave',34400, 0, [300,800,700,100,200,0,500,400,600], [5,0,1,7,6,8,3,4,2],
         custom_points([(349,195,124), (7,191,221), (92,151,250), (454,114,242), (435,260,205), (474,44,192), (229,65,152), (280,168,87), (164,114,212)],n=N)),
        ('Plus',38000, 1200, [530,80,270,0,420,420,270,80,530], [4,1,2,0,7,3,6,5,8],
         custom_points([(506,165,176), (162,185,176), (109,46,173), (280,80,174), (280,297,121), (388,142,175), (280,8,234), (280,224,228), (280,154,87)],n=N)),
        ('Turn',40000, 0, [220,120,0,0,220,120,180,300,300], [6,2,1,8,3,7,0,4,5],
         custom_points([(501,271,207), (56,146,210), (166,139,250), (392,114,85), (82,234,122), (511,153,111), (280,103,165), (216,198,94), (335,160,228)],n=N)),
    ]
    for name,end,hold,delays,slots,targets in frames:
        span=end-drones[0].time
        flights=[span-hold-d for d in delays]
        ok,clearance,pair=verify_timed_clearance(prev,targets,delays,flights)
        assert ok,(name,clearance,pair)
        for i,drone in enumerate(drones):
            if delays[i]: drone.delay(delays[i])
            move2(drone,targets[i],flights[i])
            length=span-delays[i]
            old=getattr(drone,'tint','#86bbff')
            for j in range(17):
                color=accent(name,slots[i],j/16,palette)
                drone.tint=blend(old,color,min(1,(j+1)/4))
                drone.TurnOnAll(drone.tint)
                drone.delay(round(length*(j+1)/17)-round(length*j/17))
        prev=targets
        assert all(d.time==end for d in drones)
    # === PYFII_AGENT_SEGMENT_END S04 ===

def S05(drones):
    # === PYFII_AGENT_SEGMENT_START id=S05 locked=false ===
    # role: 齐奏
    # motifs: 扇面收放
    # beat: 尖峰错时翻转
    # formation: 折扇到菱形
    # lighting: 琥珀和朱红翻面
    auto_init(drones)
    palette=["#ff5030","#ffcb31","#ffffff"]
    prev=[(d.x,d.y,d.z) for d in drones]
    # Absolute window end (ms), lit hold (ms), launch offsets, contour indices,
    # fixed destination of each individual drone. Offline paths are already assigned.
    frames=[
        ('Fan',42200, 0, [440,440,330,330,0,110,220,220,110], [8,0,1,7,4,5,6,2,3],
         custom_points([(558,161,101), (2,161,101), (124,41,176), (456,86,178), (280,240,90), (354,194,181), (382,34,234), (155,113,250), (210,164,180)],n=N)),
        ('Fold',44400, 0, [90,0,180,270,180,0,270,90,360], [7,0,2,5,6,8,3,1,4],
         custom_points([(426,90,160), (161,126,223), (239,136,91), (351,79,160), (409,165,86), (504,183,231), (280,68,160), (187,204,158), (321,145,250)],n=N)),
        ('Diamond',47800, 780, [260,300,300,260,0,120,150,150,120], [6,0,8,2,4,5,7,1,3],
         custom_points([(280,131,91), (47,148,175), (280,206,177), (280,10,234), (510,142,175), (432,292,121), (184,66,138), (166,137,218), (415,221,228)],n=N)),
        ('Cascade',50000, 0, [630,90,450,270,540,720,0,180,360], [7,1,5,3,6,8,0,2,4],
         custom_points([(411,70,136), (126,208,124), (359,300,230), (246,99,208), (389,152,171), (491,160,98), (100,134,104), (171,266,172), (291,158,248)],n=N)),
    ]
    for name,end,hold,delays,slots,targets in frames:
        span=end-drones[0].time
        flights=[span-hold-d for d in delays]
        ok,clearance,pair=verify_timed_clearance(prev,targets,delays,flights)
        assert ok,(name,clearance,pair)
        for i,drone in enumerate(drones):
            if delays[i]: drone.delay(delays[i])
            move2(drone,targets[i],flights[i])
            length=span-delays[i]
            old=getattr(drone,'tint','#86bbff')
            for j in range(17):
                color=accent(name,slots[i],j/16,palette)
                drone.tint=blend(old,color,min(1,(j+1)/4))
                drone.TurnOnAll(drone.tint)
                drone.delay(round(length*(j+1)/17)-round(length*j/17))
        prev=targets
        assert all(d.time==end for d in drones)
    # === PYFII_AGENT_SEGMENT_END S05 ===

def S06(drones):
    # === PYFII_AGENT_SEGMENT_START id=S06 locked=false ===
    # role: 尾奏
    # motifs: 向心合拢再舒展
    # beat: 随终止式放慢
    # formation: 心形与中心珠
    # lighting: 玫瑰转暖金
    auto_init(drones)
    palette=["#ff2367","#ff8897","#fff2cb"]
    prev=[(d.x,d.y,d.z) for d in drones]
    # Absolute window end (ms), lit hold (ms), launch offsets, contour indices,
    # fixed destination of each individual drone. Offline paths are already assigned.
    frames=[
        ('Cradle',52600, 0, [400,400,300,200,0,100,100,300,200], [8,0,7,6,4,5,3,1,2],
         custom_points([(514,105,242), (43,110,243), (487,180,186), (378,37,139), (280,137,88), (347,166,97), (226,75,110), (65,201,187), (144,173,129)],n=N)),
        ('Heart',57900, 1040, [200,440,660,860,440,0,900,660,200], [7,2,5,4,6,0,8,3,1],
         custom_points([(342,61,245), (183,8,205), (399,286,149), (280,118,95), (418,148,222), (280,351,225), (280,195,160), (189,144,153), (216,73,247)],n=N)),
        ('Resonance',61000, 730, [0,80,220,320,80,460,320,220,270], [0,1,6,3,7,4,5,2,8],
         custom_points([(280,17,194), (207,81,250), (434,146,221), (154,254,150), (348,51,241), (280,217,80), (403,241,150), (120,164,223), (280,116,161)],n=N)),
    ]
    for name,end,hold,delays,slots,targets in frames:
        span=end-drones[0].time
        flights=[span-hold-d for d in delays]
        ok,clearance,pair=verify_timed_clearance(prev,targets,delays,flights)
        assert ok,(name,clearance,pair)
        for i,drone in enumerate(drones):
            if delays[i]: drone.delay(delays[i])
            move2(drone,targets[i],flights[i])
            length=span-delays[i]
            old=getattr(drone,'tint','#86bbff')
            for j in range(17):
                color=accent(name,slots[i],j/16,palette)
                drone.tint=blend(old,color,min(1,(j+1)/4))
                drone.TurnOnAll(drone.tint)
                drone.delay(round(length*(j+1)/17)-round(length*j/17))
        prev=targets
        assert all(d.time==end for d in drones)
    # === PYFII_AGENT_SEGMENT_END S06 ===

def LAND(drones):
    # === PYFII_AGENT_SEGMENT_START id=LAND locked=false ===
    auto_init(drones)
    for drone in drones:
        drone.TurnOnAll('#794832')
        drone.delay(220)
        drone.land()
    # === PYFII_AGENT_SEGMENT_END LAND ===

def main():
    drones=[pf.Drone(0,0,pf.drone_config_6m,f"192.168.51.{51+i}") for i in range(N)]
    for sid in windows:
        globals()[sid](drones)
        print('SEGCURSOR',sid,max(d.time for d in drones),flush=True)
    for drone in drones: drone.end()
    with warnings.catch_warnings(record=True) as notes:
        warnings.simplefilter('always')
        project=pf.Fii('Arco-generated', drones)
        project.save()
        data,t0,music,field,device=pf.read_fii('Arco-generated',fps=60,ignore_acc=False,workers=1)
        assert field==6 and device=='F400' and len(data)==9
        pf.show(data,t0,music,field=field,device=device,max_fps=60,show=False)
    for w in notes: print(str(w.message))
    xyz=np.array([[p[1:4] for p in d[:min(map(len,data))]] for d in data])
    x,y,z=np.ptp(xyz,axis=(0,1))
    md=min(np.linalg.norm(xyz[i,:,:2]-xyz[j,:,:2],axis=1).min() for i in range(N) for j in range(i))
    print(f'{N}d F400 {t0/60:.3f}s XY({x:.1f},{y:.1f}) minD={md:.2f}cm')
    dw=sum("distance between" in str(w.message) for w in notes)
    aw=sum("completed" in str(w.message) for w in notes)
    print(f'dist:{dw} act:{aw}')
    print('Tracks:',[(len(d),round(d[-1][0]),d[-1][3]) for d in data])

if __name__=='__main__': main()

