"""Export held-action review GIFs. The ground, crop and tree are preview-only."""

from pathlib import Path
import argparse
import json
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont, ImageOps

from action_schema import CATALOG

ROOT = CATALOG.parents[2]
COLORS = ['#6edcff','#f1ba72','#f0d56b','#97dba3','#f0a47c','#c2b7f6','#78f2ce','#ffc28b']
NAMES = ['竖劈普攻','锄头翻土','镰刀收割','斧头砍树','打开背包','展开地图','向内横劈','向外横斩']


@lru_cache(None)
def sheet(path):
    with Image.open(ROOT/path) as im:
        return im.convert('RGBA')


def scenery(kind,i,north):
    b = Image.new('RGBA',(86,72))
    d = ImageDraw.Draw(b)
    d.ellipse((16,49,46,55),fill='#0e1928')
    if kind in ('hoe','sickle'):
        x,y = (52,42 if north else 56)
        d.polygon([(x-15,y),(x+1,y-6),(x+17,y),(x+1,y+7)],fill='#563a35',outline='#121c27')
        for dx in (-7,0,7):
            d.line([(x+dx-6,y-2),(x+dx+4,y+3)],'#af7047',2)
            d.line([(x+dx-4,y-2),(x+dx+5,y+2)],'#cc9052')
        if kind=='hoe' and i>=4:
            for dx,dy in ((-5,1),(-2,-2),(3,0),(6,-1)):
                d.polygon([(x+dx-3,y+dy),(x+dx,y+dy-3),(x+dx+2,y+dy)],fill='#965236',outline='#603632')
                d.point((x+dx,y+dy-2),'#fcc175')
        if kind=='sickle':
            for j,dx in enumerate((-6,-2,2,5,8)):
                u,v=x+dx,y+(j%2)-1
                h=(16,19,15,17,14)[j] if i<4 else 3
                d.line([(u,v),(u+1,v-h)],'#997036',2)
                d.line([(u,v-1),(u-3,v-5)],'#85a34c')
                if i<4:
                    for k in range(4):
                        z=v-h+2*k
                        d.line([(u+1,z+2),(u+1+(-2 if k%2 else 2),z)],'#eaa630',2)
                        d.point((u+1+(-2 if k%2 else 2),z),'#fff498')
                else:
                    d.line([(u,v-3),(u+1,v-3)],'#ffd464')
    if kind=='axe':
        x,y=(63,41) if north else (64,56)
        d.ellipse((x-10,y-2,x+13,y+3),fill='#142524')
        d.polygon([(x-4,y-31),(x+5,y-31),(x+5,y-6),(x+9,y),(x+2,y-1),(x,y+2),(x-2,y-1),(x-9,y),(x-5,y-7)],fill='#834d3c',outline='#1b1a24')
        d.line([(x-3,y-23),(x-3,y-6),(x-5,y-3)],'#cd844d',2)
        d.line([(x+2,y-19),(x+2,y-5),(x+4,y-3)],'#533234',2)
        for u,v,r in ((-6,-30,7),(7,-29,8),(0,-31,10)):
            u+=x;v+=y
            d.ellipse((u-r,v-r,u+r,v+r),fill='#235e50',outline='#122831')
            d.ellipse((u-r+1,v-r+1,u+r-1,v+r-4),fill='#398165')
            d.line([(u-4,v-3),(u-1,v-6),(u+2,v-6)],'#72b86c',2)
        if i>=4:
            h=27 if north else 37
            d.polygon([(x-5,h-2),(x,h),(x-5,h+3)],fill='#f8cd84',outline='#b17349')
    return b


def scene(a,i,row,root=ROOT,bare=False):
    b=scenery(None if bare else a['attachments'][0]['kind'],i,row>=2)
    if row%2:
        b=ImageOps.mirror(b)
    tile=sheet(root/a['skeleton' if bare else 'composite']).crop((64*i,64*row,64*i+64,64*row+64))
    b.alpha_composite(tile,(22 if row%2 else 0,0))
    return b


def preview(actions, out, fontfile, four):
    @lru_cache(None)
    def font(size):
        return ImageFont.truetype(str(fontfile),size)

    base=Image.new('RGB',(900,166+174*len(actions) if four else 1120),'#0e1723')
    d=ImageDraw.Draw(base)
    d.text((32,42),'持物动作',font=font(37),fill='#f4f6f8',anchor='lm',stroke_width=1)
    d.text((208,48),f'HELD  /  {len(actions):02}',font=font(19),fill='#7fdacb',anchor='lm')
    d.text((866,47),'四向对照' if four else 'STUDIO 64     ·     8 帧',font=font(22),anchor='rm',fill='#c2d6e7')
    if four:
        for col,name in enumerate(('东南','西南','东北','西北')):
            d.text((238+176*col,101),name,font=font(20),anchor='mm',fill='#9cb5d1')
    cells=[]
    for j,a in enumerate(actions):
        x=24 if four else 24+432*(j%2)
        y=125+j*174 if four else 90+328*(j//2)
        d.rounded_rectangle((x,y,x+(852 if four else 420),y+(164 if four else 314)),radius=17,fill='#1d2c3e',outline='#304457',width=2)
        d.text((x+19,y+(56 if four else 31)),NAMES[j],font=font(23 if four else 26),fill=COLORS[j],anchor='lm',stroke_width=1)
        d.text((x+19 if four else x+399,y+(91 if four else 31)),str(a['fps'])+' FPS',font=font(17 if four else 19),fill='#bdcfe1',anchor='lm' if four else 'rm')
        cells.append((x,y))
    d.text((28,base.height-28),'场景仅作演示   /   道具与特效可分层',font=font(18),fill='#98b0c8',anchor='lm')
    d.text((872,base.height-28),'NB3    ·    PIXEL MOTION',font=font(16),fill='#83d5c7',anchor='rm')

    # Exact 10 FPS and 6 FPS interleaved on a centisecond clock. End holds
    # are for this demonstration only, not extra frames on the game sheets.
    times=sorted({round(f*100/a['fps']) for f in range(8) for a in actions})+[174]
    images=[]
    for t in times[:-1]:
        im=base.copy(); draw=ImageDraw.Draw(im)
        for j,(x,y) in enumerate(cells):
            a=actions[j]
            i=max(f for f in range(8) if round(f*100/a['fps'])<=t)
            for col in range(4 if four else 1):
                tile=scene(a,i,col)
                scale=2 if four else 4
                tile=tile.resize((86*scale,72*scale),Image.Resampling.NEAREST)
                pos=(x+148+176*col,y+10) if four else (x+60,y+33)
                im.paste(tile,pos,tile)
            for k in range(8):
                px=x+20+12*k if four else x+122+23*k
                py=y+122 if four else y+294
                draw.rectangle((px,py,px+(7 if four else 16),py+4),fill=COLORS[j] if k==i else '#41546a')
        images.append(im)
    delays=[(b-a)*10 for a,b in zip(times,times[1:])]
    images[0].save(out,save_all=True,append_images=images[1:],duration=delays,disposal=1,loop=0,optimize=False)


def compare(actions, out, fontfile, *, sweeps=False):
    """Both previews share one clock. Show attack silhouettes on the poster frame."""
    fonts={s:ImageFont.truetype(str(fontfile),s) for s in (17,20,24,30)}
    base=Image.new('RGB',(832,778),'#0c1421')
    d=ImageDraw.Draw(base)
    d.text((26,37),'横斩方向对照' if sweeps else '普通攻击',font=fonts[30],anchor='lm',fill='#eef6fc',stroke_width=1)
    d.text((804,37),'8 帧    /    10 FPS',font=fonts[20],anchor='rm',fill='#c6d2e1')
    captions = [('向内横劈','#82f9dc','内收'),('向外横斩','#ffc28b','外展')] if sweeps else [
        ('竖劈','#86ccff','纵向'),('向内横劈','#82f9dc','横向')]
    for j,(label,color,tag) in enumerate(captions):
        x=20+402*j
        d.rounded_rectangle((x,78,x+388,716),radius=20,fill='#1b2a3c',outline='#33475d',width=2)
        d.text((x+22,112),label,font=fonts[30],fill=color,anchor='lm',stroke_width=1)
        d.text((x+365,112),tag,font=fonts[20],anchor='rm',fill=color)
        for y,caption in [(145,'东南'),(422,'东北')]:
            d.line((x+18,y,x+368,y),fill='#37495a')
            d.text((x+22,y+26),caption,font=fonts[17],anchor='lm',fill='#a2b9d3')
            d.ellipse((x+143,y+227,x+244,y+247),fill='#101a2a')
    frames=[]
    for f in range(8):
        im=base.copy(); pen=ImageDraw.Draw(im)
        for j,a in enumerate(actions):
            for row,y in [(0,145),(2,422)]:
                tile=sheet(a['composite']).crop((f*64,row*64,f*64+64,row*64+64))
                tile=tile.resize((256,256), Image.Resampling.NEAREST)
                im.paste(tile,(86+402*j,y+30),tile)
        for k in range(8):
            x=166+64*k
            pen.rounded_rectangle((x,741,x+52,747),radius=3,fill='#7de5e1' if k==f else '#35465c')
        frames.append(im)
    # Rotate the endless preview only. Source sprite sheets always start at F1.
    first=5 if sweeps else 4
    frames=frames[first:]+frames[:first]
    delays=[100]*8
    delays[8-first]=320
    frames[0].save(out,save_all=True,append_images=frames[1:],duration=delays,loop=0,disposal=1,optimize=False)


def outward_study(action, out, fontfile):
    """Review the lead-in without the ribbon, beside the same frame with FX."""
    prop, = action['attachments']
    clean=Image.alpha_composite(sheet(prop['back']),sheet(action['skeleton']))
    clean.alpha_composite(sheet(prop['sheet']))
    final=sheet(action['composite'])
    fonts={n:ImageFont.truetype(str(fontfile),n) for n in (19,22,26,34)}
    base=Image.new('RGB',(736,675),'#0e1927')
    ink=ImageDraw.Draw(base)
    ink.text((26,45),'向外横斩',font=fonts[34],anchor='lm',fill='#f6f5ea',stroke_width=1)
    ink.text((708,46),'SE    /    10 FPS',font=fonts[22],anchor='rm',fill='#8cdcd5')
    for x,caption in ((192,'持剑姿势'),(544,'叠加弧光')):
        ink.rounded_rectangle((x-170,84,x+170,419),radius=17,fill='#1c3043')
        ink.text((x,116),caption,font=fonts[22],anchor='mm',fill='#c7dae8')
        ink.ellipse((x-63,371,x+63,390),fill='#0f1d2b')
    def paste(im,src,i,x,y,scale):
        tile=src.crop((i*64,0,i*64+64,64)).resize((scale*64,)*2,Image.Resampling.NEAREST)
        im.paste(tile,(x-32*scale,y),tile)
    for j,(idx,text) in enumerate(((0,'准备'),(2,'屈肘内收'),(4,'向外挥'),(5,'展开'))):
        x=104+j*176
        ink.rounded_rectangle((x-82,472,x+82,654),radius=14,fill='#17293a')
        paste(base,clean,idx,x,481,2)
        ink.text((x,625),f'{idx+1:02}  {text}',font=fonts[19],anchor='mm',fill='#ffcc8e' if idx==2 else '#c7dae8')
    frames=[]
    for i in range(8):
        im=base.copy();pen=ImageDraw.Draw(im)
        for x,src in ((192,clean),(544,final)):
            paste(im,src,i,x,123,5)
        for j in range(8):
            x=34+j*85
            pen.rounded_rectangle((x,442,x+73,449),radius=3,fill='#ffd08c' if j==i else '#35485b')
        frames.append(im)
    # Poster at the most closed pose; only the gap between demonstrations is held.
    frames=frames[2:]+frames[:2]
    frames[0].save(out,save_all=True,append_images=frames[1:],duration=[100]*6+[370,100],loop=0,disposal=1,optimize=False)


def revision(actions, out, fontfile, baseline, bare=False):
    """Synchronized A/B: same scale, scene, anchor and frame index. No camera offsets."""
    order = [0,6,1,2,3]
    fonts = {s:ImageFont.truetype(str(fontfile),s) for s in (17,20,23,28)}
    base=Image.new('RGB',(676,1178),'#0c1624')
    pen=ImageDraw.Draw(base)
    pen.text((28,34),'动作对照' if not bare else '关闭道具与特效',font=fonts[28],anchor='lm',fill='#f1f6ff',stroke_width=1)
    pen.text((648,36),'东南   /   10 FPS   /   8 帧',font=fonts[20],anchor='rm',fill='#adc1d7')
    for col,(label,color) in enumerate([('旧版','#bacee0'),('新版','#75f2d1')]):
        pen.text((229+276*col,87),label,font=fonts[23],anchor='mm',fill=color,stroke_width=1)
    for j,k in enumerate(order):
        y=110+209*j
        pen.rounded_rectangle((16,y,659,y+200),radius=18,fill='#1a2a3d')
        pen.text((41,y+100),NAMES[k][:2] if j<2 else NAMES[k][-2:],font=fonts[23],fill=COLORS[k],anchor='lm',stroke_width=1)
        pen.line((351,y+22,351,y+178),fill='#304558',width=2)
    frames=[]
    for f in (4,5,6,7,0,1,2,3):
        image=base.copy()
        for j,k in enumerate(order):
            for col,root in enumerate((baseline,ROOT)):
                tile=scene(actions[k],f,0,root,bare).resize((258,216),Image.Resampling.NEAREST)
                image.paste(tile,(133+276*col,103+209*j),tile)
        frames.append(image)
    frames[0].save(out,save_all=True,append_images=frames[1:],duration=100,loop=0,disposal=1,optimize=False)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,default=ROOT/'scratch_qc'/'held')
    ap.add_argument('--font',type=Path,default=Path('/system/fonts/NotoSansCJK-Regular.ttc'))
    ap.add_argument('--baseline',type=Path,help='Root of an earlier held pack for synchronized A/B previews')
    args=ap.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    acts=[a for a in json.loads(CATALOG.read_text(encoding='utf-8'))['actions'] if a.get('category')=='held']
    by_kind={a['attachments'][0]['kind']:a for a in acts}
    kinds=('aura','hoe','sickle','axe','pack','map','sweep','sweep_out')
    if set(by_kind)!=set(kinds) or len(acts)!=len(kinds):
        ap.error('Build all eight held templates first')
    acts=[by_kind[k] for k in kinds]
    preview(acts[:6],args.output/'held.gif',args.font,False)
    preview(acts,args.output/'held_4dir.gif',args.font,True)
    compare([by_kind['aura'],by_kind['sweep']],args.output/'star_compare.gif',args.font)
    compare([by_kind['sweep'],by_kind['sweep_out']],args.output/'sweep_compare.gif',args.font,sweeps=True)
    outward_study(by_kind['sweep_out'],args.output/'sweep_out.gif',args.font)
    if args.baseline:
        revision(acts,args.output/'held_motion.gif',args.font,args.baseline)
        revision(acts,args.output/'held_body.gif',args.font,args.baseline,bare=True)
