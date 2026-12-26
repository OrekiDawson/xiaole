"""Selected counts and projected joints for the nine groups in 七彩阳光."""

from dataclasses import dataclass, replace

from paint import Arm, Leg, Pose


@dataclass
class Key:
    code: str
    count: str
    name: str
    check: str
    pose: Pose


@dataclass
class Section:
    name: str
    figures: str
    count: str
    relationship: str
    representative: str
    keys: list


def arm(ex,ey,wx,wy,palm='edge',fingers=None, front=False):
    return Arm((ex,ey),(wx,wy),palm,fingers,front)


def leg(kx,ky,ax,ay,foot='plant'):
    return Leg((kx,ky),(ax,ay),foot)


def pose(r,l,legs=None,**kw):
    return Pose((r,l),legs or feet,**kw)


def reflect(p):
    return -p[0],p[1]


def mirrored(p):
    arms=tuple(replace(a,elbow=reflect(a.elbow),wrist=reflect(a.wrist), fingers=reflect(a.fingers) if a.fingers else None) for a in p.arms[::-1])
    legs=tuple(replace(l,knee=reflect(l.knee),ankle=reflect(l.ankle)) for l in p.legs[::-1])
    gaze={'left':'right','right':'left','profile-left':'profile-right','profile-right':'profile-left'}.get(p.gaze,p.gaze)
    return replace(p,arms=arms,legs=legs,shoulder=reflect(p.shoulder),hips=reflect(p.hips),yaw=-p.yaw,gaze=gaze,head_tilt=-p.head_tilt)


feet=(leg(-18,447,-17,531),leg(18,447,17,523,'front'))
raised=(leg(-17,432,-16,512,'toe'),leg(17,432,16,512,'toe'))
apart=(leg(-45,447,-67,530),leg(42,447,66,530))
squat=(leg(-22,463,-17,531),leg(22,463,17,523,'front'))
Aup=pose(arm(-99,175,-144,109,'palm'),arm(99,175,144,109,'palm'),gaze='up',head_tilt=3)
Aout=pose(arm(-102,231,-156,231),arm(100,230,157,230),apart)
Adown=pose(arm(-67,299,-92,353),arm(67,299,93,353))
Atrest=pose(arm(-51,303,-49,362),arm(51,303,49,362))
Ahip=pose(arm(-73,293,-37,342,'palm',(1,.1),True),arm(73,293,37,342,'palm',(-1,.1),True))
Afront=pose(arm(-86,235,-127,240,'edge',(-1,.04),True),arm(-3,235,-45,240,'edge',(-1,.04),True),
            (leg(-15,445,-13,525,'front'),leg(9,452,-50,524,'point')),yaw=-32,pose_view='四分之三')
Aabove=pose(arm(-46,159,-43,103,'palm'),arm(46,159,43,103,'palm'),raised,shoulder=(0,213),hips=(0,349),gaze='up')
Across=pose(arm(-34,320,17,369,'edge',(.6,1),True),arm(34,320,-15,374,'edge',(-.6,1),True),
            squat,shoulder=(0,257),hips=(0,390),gaze='down',head_tilt=-6)
Aleft=pose(arm(-47,307,-43,366),arm(97,230,158,230,'edge'),
           (leg(-17,448,-16,531),leg(60,446,91,521,'front')),
           gaze='profile-left',head_tilt=-2)
Aasym=pose(arm(-47,184,-45,129,'edge'),arm(99,258,157,258,'edge'),
           squat,shoulder=(0,257),hips=(0,390),gaze='profile-left')
Aheel=replace(Ahip,shoulder=(0,212),hips=(0,350),legs=raised,
              arms=(arm(-73,275,-37,326,'palm',(1,.1),True),arm(73,275,37,326,'palm',(-1,.1),True)))

Echest=pose(arm(-83,235,-15,237,'fist',(1,0),True),arm(83,235,16,237,'fist',(-1,0),True))
Eready=pose(arm(-55,304,-33,263,'fist',(0,-1),True),arm(55,304,33,263,'fist',(0,-1),True),
            squat,shoulder=(0,252),hips=(0,387))
Elunge=pose(arm(-98,231,-154,224,'palm',(-1,-.08)),arm(88,221,142,217,'palm',(1,.03)),
            (leg(-36,448,-79,529),leg(81,453,66,523,'front')),
            shoulder=(23,229),hips=(12,367),yaw=33,gaze='left',pose_view='四分之三')
Eturn=pose(arm(0,249,47,237,'fist',(1,-.1),True),arm(72,250,64,237,'fist',(-1,-.1),True),
           (leg(-49,450,-71,530),leg(47,450,65,524,'front')),yaw=75,gaze='front',pose_view='四分之三')
Eturn_open=pose(arm(-96,223,-141,214,'palm',(-1,-.12)),arm(96,209,143,198,'palm',(1,-.1)),
                Elunge.legs,shoulder=(13,217),hips=(12,359),yaw=53,gaze='profile-left',pose_view='四分之三')

Kstep=pose(arm(8,225,76,214,'edge',(1,0),True),arm(65,250,123,228,'edge',(1,-.12),True),
           (leg(-47,450,-80,514,'point'),leg(24,453,49,523,'front')),
           shoulder=(11,228),hips=(9,366),yaw=45,gaze='left',pose_view='四分之三')
Kfront=pose(arm(-54,292,-91,330),arm(21,298,-10,343),
            (leg(72,375,168,363,'kick'),leg(17,445,16,523,'front')),
            shoulder=(5,228),hips=(5,366),yaw=56,gaze='profile-left',pose_view='四分之三')
Kside=replace(Ahip,legs=(leg(-18,445,-20,531),leg(101,365,171,359,'kick')),gaze='front')
Kknee=pose(arm(-104,233,-158,235,'edge'),arm(22,249,56,240,'edge',(1,-.15),True),
           (leg(-42,387,-44,458,'point'),leg(23,449,22,523,'front')),gaze='profile-right')

Slean=pose(arm(-72,303,-32,343,'palm',(1,0),True),arm(90,267,47,316,'palm',(-1,.55),True),
           (leg(-36,460,-33,531),leg(55,453,89,524,'heel')),
           shoulder=(23,250),hips=(5,386),head_tilt=4)
Slift=pose(arm(-50,306,-52,363),arm(49,162,50,100),apart)
Sreach=pose(arm(35,180,99,112,'edge'),arm(111,272,55,344,'palm',(-1,.5),True),
            (leg(-39,447,-44,531),leg(48,451,94,515,'toe')),
            shoulder=(47,249),hips=(-8,378),head_tilt=0)

Tcross=pose(arm(-55,155,21,119,'spread',(1,-.58),True),arm(54,153,-12,113,'spread',(-1,-.53)),
            apart,gaze='up')
Tleft=pose(arm(-59,181,-5,174,'palm',(1,-.3),True),arm(62,291,30,342,'palm',(-1,.15),True),
           apart,yaw=78,gaze='profile-left',pose_view='四分之三')
Tright=pose(arm(-57,293,-26,345,'palm',(1,.13),True),arm(-14,243,-87,232,'edge',(-1,-.12),True),
            apart,yaw=-77,gaze='profile-right',pose_view='四分之三')
Topen=pose(arm(-38,259,12,247,'edge',(1,-.05),True),arm(88,224,146,225,'palm',(1,.03)),
           apart,yaw=73,gaze='profile-left',pose_view='四分之三')
Tclose=pose(arm(-62,297,-26,344,'palm',(1,.14),True),arm(17,271,-39,230,'palm',(-1,-.22),True),
            apart,yaw=-69,gaze='profile-right',pose_view='四分之三')

Bhalf=pose(arm(62,338,112,309,'palm',(1,-.4)),arm(83,371,135,338,'palm',(1,-.4)),
           (leg(-50,449,-79,531),leg(46,452,70,523,'front')),
           shoulder=(-102,365),hips=(18,368),yaw=-65,gaze='profile-right',head_tilt=-83,pose_view='近侧视')
Bfold=pose(arm(-119,474,-71,525,'edge',(.38,1),True),arm(-52,469,-103,530,'edge',(-.24,1),True),
           (leg(-43,449,-63,531),leg(46,451,69,523,'front')),
           shoulder=(-56,441),hips=(6,367),yaw=-34,gaze='profile-right',head_tilt=-130,pose_view='四分之三')
Bground=pose(arm(-82,486,-82,548,'edge',(0,1),True),arm(4,487,5,549,'edge',(0,1),True),
             Bfold.legs,shoulder=(-35,437),hips=(12,366),yaw=-29,gaze='profile-right',head_tilt=-131,pose_view='四分之三')
Bdeep=pose(arm(-61,443,-28,485,'palm',(.30,.9),True),arm(66,444,30,485,'palm',(-.3,.9),True),
           (leg(-28,480,-18,531),leg(28,480,18,523,'front')),
           shoulder=(0,405),hips=(0,467),head_tilt=-3)

Jclap=pose(arm(-15,225,49,175,'palm',(.35,-1),True),arm(88,222,58,175,'palm',(-.3,-1),True),
           (leg(-17,428,-18,507,'front'),leg(17,431,18,506,'front')),
           shoulder=(0,207),hips=(0,344),head_tilt=8,grounded=False)
Jkick=pose(arm(-91,241,-133,206,'fist',(-1,-.36)),arm(91,239,133,207,'fist',(1,-.36)),
           (leg(-29,431,-56,387,'back'),leg(17,432,20,503,'front')),
           shoulder=(0,212),hips=(0,346),grounded=False,yaw=28,gaze='left',pose_view='四分之三')
Jopen=pose(arm(-57,221,-75,213,'edge',(-1,-.2),True),arm(52,220,43,212,'edge',(-1,-.2),True),
           (leg(-42,429,-52,505,'plant'),leg(44,425,57,497,'plant')),
           shoulder=(0,204),hips=(0,340),yaw=-28,pose_view='四分之三',grounded=False)
Jbuffer=replace(Jopen,grounded=True,shoulder=(0,262),hips=(0,393),
                legs=(leg(-51,465,-51,531),leg(56,461,57,531)),
                arms=(arm(-55,254,-77,250,'edge',(-1,-.15),True),arm(49,252,42,247,'edge',(-1,-.2),True)))
Jup=replace(Aabove,grounded=False,legs=(leg(-17,424,-17,497,'front'),leg(17,424,17,508,'front')))
Jturn=pose(arm(-64,224,-112,222),arm(90,231,135,230),
           (leg(-36,432,-44,492),leg(30,428,51,487,'front')),
           shoulder=(0,214),hips=(0,345),yaw=78,gaze='profile-left',pose_view='四分之三',grounded=False)

Rpat=pose(arm(-17,303,34,243,'palm',(.6,-.85),True),arm(25,301,-35,245,'palm',(-.75,-.85),True),
          (leg(-26,447,-24,529),leg(28,442,38,530,'front')),yaw=30,gaze='left',pose_view='四分之三')
Rdown=pose(arm(-55,303,-27,377,'palm',(.1,1),True),arm(55,303,28,377,'palm',(-.1,1),True),
           (leg(-25,447,-32,528),leg(21,441,18,523,'front')),yaw=-26,pose_view='四分之三')
Rstep=replace(Ahip,legs=(leg(-32,447,-42,529),leg(43,446,65,523,'front')),
              shoulder=(8,232),hips=(7,370),yaw=29,gaze='left',pose_view='四分之三')
Rkick=replace(Ahip,legs=(leg(25,407,77,456,'point'),leg(22,450,20,523,'front')),
              shoulder=(5,229),hips=(6,367),yaw=33,gaze='left',pose_view='四分之三')
Rwalk=replace(Aout,legs=(leg(-27,423,-28,488,'front'),leg(18,447,18,523,'front')),grounded=True)

sections=[
    Section('预备节','1–4','4 组八拍','由侧上举收至侧下举，再左右开步。叉腰提踵后并脚站好。','01',[
        Key('01','A 1–4','侧上举','两脚并立，两掌相对，视线微抬。',Aup),
        Key('02','B 1–4','收至侧下举','双臂向内交叉绕下，左臂先过胸前。',Adown),
        Key('03','C 1–2','向左开步','左脚侧迈，左臂平举，头随手向左。',Aleft),
        Key('04','C 5–6','向右开步','向右做同样的开步与侧平举。',mirrored(Aleft)),
        Key('05','D 5–7','叉腰提踵','前脚掌承重，脚跟离地，下一拍回直立。',Aheel),
    ]),
    Section('伸展运动','5–7','8 组八拍','前点地后还原，然后左右各做一次屈膝伸展。提踵上举、交叉下蹲、开立侧上举连成一组。','02',[
        Key('01','A 1–2','左足前点','右腿承重，双臂前平举，两掌相对。',Afront),
        Key('02','A 5–6','右上举左侧举','并脚屈膝，左掌向下，头向左。',Aasym),
        Key('03','B 5–6','左上举右侧举','与前一组换侧，双膝同样屈曲。',mirrored(Aasym)),
        Key('04','C 1–2','提踵上举','两臂由体侧上举，两脚前掌着地。',Aabove),
        Key('05','C 3–4','胸腹前交叉','并脚屈膝低头，左前臂在前。',Across),
        Key('06','C 5–6','左开步斜上举','双腿分开站稳，手臂侧上举，头微抬。',replace(Aup,legs=apart)),
    ]),
    Section('扩胸运动','8–10','8 组八拍','从轻屈双拳到胸前平屈后振，再迈步开胸。第三组先转胸，头随后转。','03',[
        Key('01','A 1','并脚轻屈','拳相对，前臂在胸前立起。',Eready),
        Key('02','A 3–4','胸前平屈','肘抬至肩线，握拳向后振。',Echest),
        Key('03','A 5–6','左弓步扩胸','左膝屈、后腿伸，两掌向上。',Elunge),
        Key('04','B 5–6','右弓步扩胸','前后脚与重量转移换侧。',mirrored(Elunge)),
        Key('05','C 1–2','左转互握','身体转左成前后开立，头留在原正前。',Eturn),
        Key('06','C 5–6','转向左前开胸','头已转左，左弓步开臂后振。',Eturn_open),
    ]),
    Section('踢腿运动','11–14','8 组八拍','前迈、直腿前踢、回前迈。另保留左右侧踢与提膝，地脚始终有明确支撑。','04',[
        Key('01','A 1','前迈准备','左脚承重，右脚尖点地；两掌向下。',Kstep),
        Key('02','A 2','右腿前踢','右直腿向前，绷脚尖，双臂后摆。',Kfront),
        Key('03','A 3','收回前迈','回到 A 1 足位，双臂重新前举。',Kstep),
        Key('04','C 3','左腿侧踢','右脚立稳，左直腿绷脚尖侧踢至水平。',Kside),
        Key('05','D 3','右腿侧踢','左脚立稳，换右腿侧踢。',mirrored(Kside)),
        Key('06','C 5','右腿提膝','左臂前举，右臂侧举，头向右。',Kknee),
        Key('07','C 7','左腿提膝','换边提膝，肩线保持舒展。',mirrored(Kknee)),
    ]),
    Section('体侧运动','15–17','8 组八拍','第一组是脚跟点地、双手叉腰。第三组先单臂上举，再换手向侧上方伸，脚尖点地。','04',[
        Key('01','A 5–6','左侧屈点脚跟','右腿屈膝承重，左脚跟轻触地。',Slean),
        Key('02','B 5–6','右侧屈点脚跟','左腿承重，右脚跟轻触地。',mirrored(Slean)),
        Key('03','C 3–4','左臂上举','两脚开立，右臂自然垂下。',Slift),
        Key('04','C 5–6','左侧屈点脚尖','左手叉腰、左脚尖着地，右臂越头侧上伸。',Sreach),
        Key('05','D 5–6','右侧屈点脚尖','右手叉腰、右脚尖点地，左臂侧上伸。',mirrored(Sreach)),
    ]),
    Section('体转运动','18–20','8 组八拍','先开足交臂，再在原足位转肩换手。后一组从前举过渡到展臂，再转向另一侧。','02',[
        Key('01','A 1–2','头上交臂','五指张开，右手在前，两脚立稳。',Tcross),
        Key('02','A 3–4','左转扶头','左手叉腰，右手扶头后，上身左转。',Tleft),
        Key('03','A 5–6','转右前举','右手叉腰，左臂向躯干前方举。',Tright),
        Key('04','B 3–4','右转扶头','与 A 3–4 换侧，脚位保持开立。',mirrored(Tleft)),
        Key('05','C 3–4','左转展臂','右臂胸前平屈，左臂展平、掌朝上。',Topen),
        Key('06','C 5–6','转右触肩','左手横过胸前触右肩，右手叉腰。',Tclose),
    ]),
    Section('腹背运动','21–23','8 组八拍','先髋折前屈、双臂后举，再交臂向脚尖。后一组从开立侧上举、前屈触地过渡到并脚全蹲。','01',[
        Key('01','A 3–4','前屈后举','上身前屈，双臂后举，两掌向上。',Bhalf),
        Key('02','A 5–6','交臂指脚尖','继续前屈，左臂在前，腿保持开立。',Bfold),
        Key('03','C 1–2','开立侧上举','左脚侧迈，双臂交叉后往外绕。',replace(Aup,legs=apart)),
        Key('04','C 3–4','俯身指尖触地','两臂向下，两手至地面，脚位保持开立。',Bground),
        Key('05','C 5–6','并脚全蹲','收脚并膝，两手扶膝，头微抬。',Bdeep),
    ]),
    Section('跳跃运动','24–27','8 组八拍','先并脚左右击掌、交替后踢。开跳后保留落地缓冲与下一次并脚上举的区别。','03',[
        Key('01','A 1–2','左肩上击掌','并脚跳，双手在左肩上方会合。',Jclap),
        Key('02','A 3–4','右肩上击掌','沿用并脚跳，两手换到右肩上方。',mirrored(Jclap)),
        Key('03','A 5–7','右脚领后踢','一脚向后屈，双拳随屈肘向前绕环。',Jkick),
        Key('04','C 1','开脚前举跳','双脚打开腾空，双臂仍在身前。',Jopen),
        Key('05','C 1→2','开位落地','第一跳落地至下一小跳前，脚下承重、屈膝缓冲。',Jbuffer),
        Key('06','C 3','并脚上举跳','并脚腾空，双臂由前举接至上举。',Jup),
        Key('07','D 7','左转开跳','侧举开跳中左转 90°；H 7 做反向。',Jturn),
    ]),
    Section('整理运动','28–31','8 组八拍及结束动作','前迈拍肩、退步拍腿。叉腰斜跨后两侧各做弹踢，结束动作从侧平举收回直立。','01',[
        Key('01','A 1','前迈拍肩','右臂在上，双手拍对侧肩，肘自然下沉。',Rpat),
        Key('02','A 3','退步拍腿','左脚退回，双手沿体侧轻拍大腿。',Rdown),
        Key('03','C 1','左斜跨步','双手叉腰，左脚斜前跨，为弹踢留足位。',Rstep),
        Key('04','C 2','右腿斜前弹踢','左脚支撑，右脚过中线向左前踢约 45°。',Rkick),
        Key('05','D 2','左腿斜前弹踢','右脚支撑，左脚从相反方向过中线。',mirrored(Rkick)),
        Key('06','C 5–6','踏步侧举','右脚先起踏步，两臂经侧举。',Rwalk),
        Key('07','结束 4','侧平举','两臂经体侧举至肩高，下一拍下落。',replace(Aout,legs=feet)),
        Key('08','结束 5','并脚立定','双手放回体侧，鞋底平稳贴地。',Atrest),
    ]),
]
