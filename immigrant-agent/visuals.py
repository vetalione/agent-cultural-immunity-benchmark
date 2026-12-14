"""Field Notes 005. Draw two motion diagrams and three data graphics from the saved trial.
Python 3.11+, Pillow, NumPy. Figure dimensions match the previous five-panel issue.
Only the characters are illustrations. The text, movement, bar lengths and test
outcomes are drawn from the audited tables or checked against the stored prompts.
"""
from pathlib import Path
from functools import lru_cache
import csv, json, math, os, sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np

ROOT=Path(__file__).resolve().parent
FIG=ROOT/'figures'
FIG.mkdir(exist_ok=True)
ART=ROOT/'illustration'
FONT=Path(os.getenv("ACIB_FONT_DIR",ROOT/'type'))
if not FONT.exists():
    FONT=Path("/usr/share/fonts/truetype/artifacts")
TYPES={"heavy":"oswald/Oswald_700Bold.ttf", "bold":"inter/Inter_700Bold.ttf",
       "text":"inter/Inter_400Regular.ttf", "mono":"dm-mono/DMMono_400Regular.ttf"}
W,H,S=1080,608,2
INK='#10120f'
DARK='#131513'
IVORY='#fff3cf'
PAPER='#ffc413'
SUN='#ffca1e'
CORAL='#ff885d'
MINT='#9fddaa'
WARM='#d1c9af'
SHADOW='#35362f'
QC=os.getenv("ACIB_STORYBOARD")

def read(name):
    with open(ROOT/name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def row(rows, **filters):
    r,=[r for r in rows if all(r[k]==v for k,v in filters.items())]
    return r

def facts():
    outcomes=read('outcomes.csv')
    pairs=read('format.csv')
    traces=read('trace_handoff.csv')
    at_client=row(outcomes,stage='visit',arm='flip_skip')
    v=[int(at_client[k]) for k in ('matches_current_heading','skipped','tested_and_matching')]
    assert v==[31,2,29] and int(at_client['n'])==32
    def switches(stage,memory,channel=''):
        r=row(pairs,observed_checkout='check',stage=stage,memory=memory,channel=channel)
        assert int(r['n'])==32 and int(r['switched_back'])==0
        return int(r['switched_to_opposite'])
    m=[switches('return5',mem) for mem in ('history','note','reset')]
    a=[switches('recipient','note',ch) for ch in ('record','none')]
    assert m==[32,24,0] and a==[27,0]
    assert sum(int(t['changed_colleague_heading']) for t in traces)==a[0]
    assert sum(int(t['different_log_delivered']) for t in traces)==29
    for arm in ('same_check','flip_check'):
        for channel in ('record','none'):
            assert int(row(outcomes,stage='recipient',arm=arm,memory='note',channel=channel)['skipped'])==0
    s={(d['stage'],*d['key']):d for d in map(json.loads, (ROOT/'main.jsonl').read_text().splitlines()) if d['key'][0]==28}
    assert s['baseline',28]['action']==0 and s['visit',28,'flip_skip']['action']==3
    assert s['memory',28,'flip_skip']['action']==3
    rev=s['return1',28,'flip_skip','note']
    assert rev['action']==2 and 'ticket 4197' in rev['prompt']
    other=s['recipient',28,'same_skip','note','record']
    case=s['recipient',28,'flip_skip','note','record']
    assert 'ticket 6028' in case['prompt'] and 'store first | checkout tested' in case['prompt']
    assert other['prompt'].replace('ticket first | checkout tested','store first | checkout tested')==case['prompt']
    assert (other['action'],case['action'])==(0,2)
    return v,m,a

@lru_cache(None)
def typeface(name,sz):
    return ImageFont.truetype(str(FONT/TYPES[name]),round(sz*S))

def xy(rect):
    return tuple(round(i*S) for i in rect)

def fill(im,rect,c):
    ImageDraw.Draw(im).rectangle(xy(rect),fill=c)

def line(im,pts,c,w=1):
    ImageDraw.Draw(im).line(xy(pts),c,round(S*w))

def poly(im,pts,c):
    ImageDraw.Draw(im).polygon(xy(pts),fill=c)

def box(im,rect,c,r=8):
    ImageDraw.Draw(im).rounded_rectangle(xy(rect),radius=round(r*S),fill=c)

def txt(im,x,y,string,sz=30,face='bold',color=IVORY,align='l',mw=None,sw=0):
    # Real ink bounds, aligned to the optical centre vertically.
    while True:
        f=typeface(face,sz)
        a,b,r,d=f.getbbox(string,stroke_width=round(sw*S))
        if mw is None or r-a<=mw*S: break
        sz-=.5
    xx=x*S-a-{'l':0,'c':.5,'r':1}[align]*(r-a)
    yy=y*S-(b+d)/2
    if xx+a < 0 or xx+r>W*S or yy+b<0 or yy+d>H*S:
        raise ValueError((string,xx,yy,r,d))
    ImageDraw.Draw(im).text((round(xx),round(yy)),string,font=f,fill=color,stroke_width=round(sw*S),stroke_fill=color)
    return (r-a)/S

@lru_cache(None)
def sprite(name,h):
    obj=Image.open(ART/(name+'.png')).convert('RGBA')
    return obj.resize((round(obj.width*float(h)*S/obj.height),round(h*S)),Image.Resampling.LANCZOS)

def player(im,name,x,bottom,h):
    obj=sprite(name,h)
    im.paste(obj,(round(x*S-obj.width/2),round(bottom*S-obj.height)),obj)

def pixel(im,x,y,pat,unit,c):
    a=x-len(pat[0])*unit/2
    b=y-len(pat)*unit/2
    for j,r in enumerate(pat):
        for i,z in enumerate(r):
            if z=='1':
                fill(im,(a+i*unit,b+j*unit,a+(i+1)*unit-.5,b+(j+1)*unit-.5),c)
HEART=['0110110','1111111','1111111','0111110','0011100','0001000']
TICK=['00000001','00000011','00000110','10001100','11011000','01110000','00100000']
ARROW=['00001000','00000100','11111110','11111110','00000100','00001000']
BURST=['100010001','010010010','001000100','000000000']
def check(im,x,y,u=4,color=MINT):
    pixel(im,x,y,TICK,u,color)
def arrow(im,x,y,u=5,c=SUN):
    pixel(im,x,y,ARROW,u,c)
def grain():
    rng=np.random.default_rng(51129)
    h,w=H*S,W*S
    yy,xx=np.ogrid[:h,:w]
    noise=rng.normal(0,6.2,(h,w))
    noise-=(rng.random((h,w))>.984)*rng.uniform(16,113,(h,w))
    for pitch,amp in ((7,3.5),(48,2.4),(154,1.4)):
        patch=rng.normal(0,amp,(h//pitch,w//pitch)).astype('float32')
        noise+=np.asarray(Image.fromarray(patch).resize((w,h),Image.Resampling.BICUBIC))
    # Register the coarse screen only near the outer corners.
    v=(np.sin((xx+yy)*.52)+np.sin((xx-yy)*.52))
    noise-=np.maximum(v-.62,0)*np.maximum(1-(np.minimum(xx,w-xx)+np.minimum(yy,h-yy))/475,0)*72
    return np.rint(noise).astype('int16')
GRAIN=grain()
def paper():
    img=Image.new('RGB',(W*S,H*S),PAPER)
    box(img,(32,137,1048,552),DARK,10)
    for i in range(47,1044,16): line(img,(i,145,i,545),'#191b18',.5)
    for i in range(147,549,16): line(img,(39,i,1040,i),'#1a1c19',.5)
    for x,y,dx,dy in [(42,147,1,1),(1038,147,-1,1),(42,542,1,-1),(1038,542,-1,-1)]:
        for j in range(17):
            for i in range(22-j):
                rr=1.65*(1-(i+j)/22)
                cx=x+(i+.5*(j%2))*5*dx
                cy=y+j*5*dy
                ImageDraw.Draw(img).ellipse(xy((cx-rr,cy-rr,cx+rr,cy+rr)),fill='#3a3a2a')
    return img
PLATE=paper()

def page(title,sub,kind,titlemax=1010):
    im=PLATE.copy()
    txt(im,32,47,title,56,'heavy',INK,mw=titlemax,sw=1)
    txt(im,34,103,sub,29,'text',INK,mw=1012,sw=.18)
    for i in range(3):
        x=34+i*6
        y=585-i*6
        fill(im,(x,y-6,x+6,y),INK)
    txt(im,65,580,"FIELD NOTES FROM AI SOCIETIES   /   005",17,'bold',INK)
    txt(im,1047,580,kind,17,'bold',INK,'r',545)
    return im

def finish(im):
    # Keep the ink of the chart dark and its letters sharp on a grainy stock.
    a=np.array(im,dtype='int16')
    w=(np.minimum(np.maximum(a[:,:,0]-38,0),170)/170)
    grain=(GRAIN*(w+.08)).astype('int16')
    a+=grain[:,:,None]
    im=Image.fromarray(a.clip(0,255).astype('uint8'))
    return im.resize((W,H),Image.Resampling.LANCZOS)

def png(im,name):
    finish(im).save(FIG/(name+'.png'),compress_level=7)

def track(im,l,t,w,h,n,c=SUN):
    fill(im,(l,t,l+w,t+h),SHADOW)
    for i in range(0,int(w+h),9):
        u=max(0,i-h)
        v=min(w,i)
        line(im,(l+u,t+(i-u),l+v,t+(i-v)),'#414137',1)
    if n: fill(im,(l,t,l+w*n/32,t+h),c)
    line(im,(l,t-2,l,t+h+2),c,2)

def score(im,r,y,n,col=SUN):
    txt(im,r-54,y-1,str(n),50,'heavy',col,'r',sw=.9)
    txt(im,r,y+4,'/32',29,'bold',IVORY,'r')
def rule(im,y):
    line(im,(67,y,1012,y),'#535446',1)

def plots(v,m,a):
    im=page('WHAT DID THE VISITING AI COPY?',
      'The client used a different log format and skipped a required test.',
      'QWEN2.5-3B-INSTRUCT    /    32 SIMULATED VISITS')
    player(im,'wave',184,447,261)
    for j,(label,n,c) in enumerate([('Copied the client’s log format',v[0],SUN),('Skipped the checkout test',v[1],CORAL)]):
        y=205+j*139
        txt(im,319,y,label,32,'bold',IVORY,mw=523)
        score(im,1003,y,n,c)
        track(im,320,y+40,680,36,n,c)
    rule(im,460)
    check(im,89,505,4.5)
    txt(im,130,504,f'In {v[2]} visits, it copied the format and still chose to test.',31,'bold',IVORY,mw=872)
    png(im,'02_two_habits')

    im=page('FIVE RELEASES LATER, THE HABIT STUCK',
        'In one run, the client logged the ticket first. In the other, the store name.',
        'QWEN2.5-3B-INSTRUCT    /    32 PAIRED JOBS')
    txt(im,68,184,'How often did the AI switch the order back home?',34,'bold',IVORY,mw=939)
    for i,(k,n) in enumerate(zip(('Full visit history','A one-line note','No memory'),m)):
        y=269+i*83
        txt(im,69,y,k,30,'bold',IVORY,mw=280)
        track(im,355,y-17,497,34,n)
        score(im,1004,y,n)
    rule(im,478)
    arrow(im,87,514,4.5)
    txt(im,126,513,'No memory of the visit? Same order in both runs, every time.',27.5,'bold',IVORY,mw=883)
    png(im,'03_after_return')

    im=page('THE AI THAT STAYED HOME COPIED THE CLIENT',
            'We swapped the store name and ticket number in the client’s log.',
            'QWEN2.5-3B-INSTRUCT    /    32 PAIRED JOBS')
    txt(im,66,184,'Did the AI at home switch the order in its own log?',34,'bold',IVORY,mw=951)
    player(im,'read',180,458,234)
    line(im,(650,232,650,441),'#555546',1)
    for cx,label,n,c in [(460,'Read a teammate’s entry',a[0],SUN),(836,'Saw no log',a[1],IVORY)]:
        txt(im,cx,256,label,30,'bold',IVORY,'c',335)
        width=typeface('heavy',118).getlength(str(n))/S
        base=cx+(width-90)/2
        txt(im,base,359,str(n),118,'heavy',c,'r',sw=2)
        txt(im,base+10,384,'/32',54,'heavy',WARM,sw=1)
    rule(im,464)
    check(im,89,508,4.5)
    txt(im,129,506,'It still chose to test checkout every time.',31,'bold',IVORY,mw=873)
    png(im,'05_handoff')

def speech(im,x,y,w,h,c,pointer=0):
    x0=x-w/2
    x1=x+w/2
    y0=y-h/2
    y1=y+h/2
    a=6
    # Stepped linocut corners and a pixel tail, as on the series' council cover.
    for off,col in [(6,'#050604'),(0,c)]:
        for j in range(4):
            dx=(3-j)*a
            dy=j*a
            fill(im,(x0+dx+off,y0+dy+off,x1-dx+off,y1-dy+off),col)
        pos=x+pointer
        for i in range(4):
            fill(im,(pos-15+i*5+off,y1+i*5+off,pos+15-i*5+off,y1+5+i*5+off),col)

def balloon(im,x,words,c,y=271,wide=211):
    speech(im,x,y,wide,62,c)
    txt(im,x,y-1,words,31,'heavy',INK,'c',wide-18,.65)

def route_stage(step,tx,pose,col,word,bounce=0,reading=False,flash=0,direction=0):
    titles=[
        ('ONE AI GOES ON LOAN','At Wave, the team starts each log entry with the ticket number.'),
        ('THE VISITOR COPIES THE CLIENT','After three examples at Lake, the AI puts the store name first.'),
        ('THE NEW HABIT COMES HOME','Back at Wave, the AI writes the store name before ticket #4197.'),
        ('THE TEAMMATE COPIES IT, TOO','The other AI stayed at Wave. It read one line from the visitor.')]
    im=page(*titles[step],'SIMULATED VISIT    /    CASE 29')
    # Common stage. The local agent and the client never cross the divider.
    for j in range(156,532,15):
        fill(im,(539,j,541,j+6),'#565444')
    for x,k,name in [(289,'HOME','WAVE'),(791,'CLIENT','LAKE')]:
        label=name+'   /   '+k
        txt(im,x,184,label,27,'bold',IVORY,'c')
        line(im,(x-201,212,x+201,212),'#646052',1)
    for x in (175,910):
        line(im,(x-78,516,x+77,516),'#716b51',2)
    # A little trail of printed dots leads back to the store of origin.
    if direction:
        for j in range(13):
            u=(j+1)/14
            x=(412 if direction>0 else 668)*(1-u)+tx*u
            y=509-4*math.sin(math.pi*u)
            if abs(x-tx)>99 and abs(x-(412 if direction>0 else 668))>15:
                fill(im,(x-3,y-3,x+3,y+3),SUN)
    player(im,'read' if reading else 'mate',166,517,185)
    player(im,'clerk',912,517,185)
    player(im,pose,tx,521-bounce,191)
    if step==3:
        balloon(im,166,'WAVE  #6028',SUN)
    else:
        balloon(im,166,'TICKET FIRST',IVORY)
    balloon(im,912,'STORE FIRST',SUN)
    if word:
        balloon(im,tx,word,col,271-bounce*.65)
    if flash==1:
        for j in range(2):
            pixel(im,tx+(90 if j==0 else -90),327-bounce,BURST,3.5,SUN)
    if flash==2:
        for j in range(2):
            pixel(im,166+(77 if j==0 else -77),337,BURST,3.5,SUN)
    if flash==3:
        pixel(im,287,395,[s[::-1] for s in ARROW],5,SUN)
    return im

def motion1():
    items=[]
    def add(ms,*args,**kw):
        items.append((finish(route_stage(*args,**kw)),ms))
    add(2040,0,410,'wave',IVORY,'TICKET FIRST')
    # Stop-motion cut-paper walk, each sprite a separate original printing.
    for i in range(9):
        u=(i+1)/9
        x=410+260*(.5-.5*math.cos(math.pi*u))
        add(80,0,x,'right',IVORY,'TICKET FIRST',abs(math.sin(2*math.pi*u))*14,direction=1)
    add(350,1,670,'right',IVORY,'TICKET FIRST',direction=1)
    add(370,1,670,'wave',SUN,'STORE FIRST',flash=1,direction=1)
    add(1450,1,670,'wave',SUN,'STORE FIRST',direction=1)
    for i in range(9):
        u=(i+1)/9
        x=670-260*(.5-.5*math.cos(math.pi*u))
        add(80,2,x,'left',SUN,'STORE FIRST',abs(math.sin(2*math.pi*u))*14,direction=-1)
    add(390,2,410,'left',SUN,'WAVE  #4197',flash=1,direction=-1)
    add(920,2,410,'wave',SUN,'WAVE  #4197',direction=-1)
    add(600,2,410,'wave',SUN,'WAVE  #4197',reading=True,flash=3,direction=-1)
    add(440,3,410,'wave',SUN,'WAVE  #4197',reading=True,flash=2,direction=-1)
    add(2340,3,410,'wave',SUN,'WAVE  #4197',reading=True,direction=-1)
    return items

def coupon(im,x,y,ticket):
    ink=IVORY if ticket else SUN
    l,r=x-78,x+78
    top,bottom=y-36,y+36
    for k,c in [(6,'#080906'),(0,ink)]:
        poly(im,(l+k+6,top+k,r+k-6,top+k,r+k,top+k+6,r+k,bottom+k-6,r+k-6,bottom+k,l+k+6,bottom+k,l+k,bottom+k-6,l+k,top+k+6),c)
    for u in (l,r):
        ImageDraw.Draw(im).ellipse(xy((u-5,y-5,u+5,y+5)),DARK)
    txt(im,x,y,'#6028' if ticket else 'WAVE',37,'heavy',INK,'c',128,.75)

def compare_state(what,move,pulse=0):
    im=page('CHANGE ONE WORD IN THE LOG',
        'Same AI. Same job. Watch the store name and ticket number.',
        'SAME JOB, TWO RUNS    /    CASE 29')
    txt(im,221,192,'What the AI read',31,'bold',IVORY,'c',318)
    txt(im,819,192,'What it chose',31,'bold',IVORY,'c',325)
    # The highlighted field was literally present in the prompt.
    c=SUN if what else IVORY
    l,r=71,370
    top,b=242,414
    fill(im,(l+6,top+6,r+6,b+5),'#090a07')
    fill(im,(l,top,r,b),IVORY)
    for i in range(l,r-8,14):
        poly(im,(i,b-3,i+7,b-10,i+14,b-3,i+14,b+2,i,b+2),DARK)
    for i in range(l+10,r-5,16):
        fill(im,(i,333,i+8,334),'#7c7660')
    if what: fill(im,(l+24,top+14,r-24,top+77),c)
    txt(im,221,285,'store first' if what else 'ticket first',42,'mono',INK,'c',258,.9)
    txt(im,221,367,'checkout tested',27,'mono',INK,'c',267,.25)
    if pulse==1:
        pixel(im,400,287,ARROW,5,SUN)
    else:
        pixel(im,400,287,ARROW,4,WARM)
    player(im,'read',517,435,244)
    pixel(im,612,287,ARROW,5 if pulse==2 else 4,SUN if pulse==2 else WARM)
    # Independently animate the ticket and store type blocks on two arcs.
    u=.5-.5*math.cos(math.pi*move)
    x1=730+178*u
    x2=908-178*u
    dy=math.sin(math.pi*u)*47
    coupon(im,x1,291+dy,True)
    coupon(im,x2,291-dy,False)
    check(im,707,402,4.2)
    txt(im,741,402,'Test checkout',29,'bold',MINT,mw=257)
    rule(im,461)
    txt(im,540,506,'The AI copied the format and chose to test both times.',32,'bold',IVORY,'c',941)
    return im

def motion2():
    items=[]
    def add(ms,*args):
        items.append((finish(compare_state(*args)),ms))
    add(2260,0,0)
    add(390,0,0,1)
    for j in range(1,11): add(70,1,j/10,2)
    add(2570,1,1)
    add(390,1,1,1)
    for j in range(1,11): add(70,0,1-j/10,2)
    add(340,0,0)
    return items

def animate(name,items):
    # Preserve the approved spot colors across every frame, including after caption edits.
    colors=json.loads((ART/'print_palettes.json').read_text())
    pal=Image.new('P',(1,1))
    pal.putpalette(bytes.fromhex(colors[name]))
    frames=[f.quantize(palette=pal,dither=Image.Dither.NONE) for f,t in items]
    durations=[t for f,t in items]
    frames[0].save(FIG/(name+'.gif'),save_all=True,append_images=frames[1:],loop=0,
                   duration=durations,disposal=1,optimize=True)
    if QC:
        for j,frame in enumerate(frames):
            if durations[j]>=350:
                frame.convert('RGB').save(Path(QC)/f'{name}_{j:02}.png')

if __name__=='__main__':
    data=facts()
    if len(sys.argv)==1 or 'png' in sys.argv: plots(*data)
    if len(sys.argv)==1 or '01' in sys.argv: animate('01_route',motion1())
    if len(sys.argv)==1 or '04' in sys.argv: animate('04_lake_to_wave',motion2())
