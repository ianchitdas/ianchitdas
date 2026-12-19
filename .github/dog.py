"""Render an animated profile card. Run without GH_TOKEN for the welcome screen."""
import os, json, urllib.request, math
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageDraw, ImageFont

def stats(user, today):
    counts = {d['date']:d['contributionCount'] for w in user['contributionsCollection']['contributionCalendar']['weeks'] for d in w['contributionDays']}
    days = [counts.get((today-timedelta(days=i)).isoformat(),0) for i in range(365)]
    streak = 0
    for n in days[0 if days[0] else 1:]:
        if not n: break
        streak += 1
    week = sum(days[:7])
    return ('zoomies!' if week>=20 else 'happy' if week else 'sleepy',
            str(week), str(streak)+' day'+('' if streak==1 else 's'),
            str(user['repositories']['totalCount']),str(user['followers']['totalCount']),sum(bool(i) for i in days[:7]))

def fetch(token):
    query = '''query($name:String!){user(login:$name){
      followers{totalCount} repositories(privacy:PUBLIC,ownerAffiliations:[OWNER]){totalCount}
      contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
    }}'''
    body=json.dumps(dict(query=query,variables=dict(name=os.environ.get('GITHUB_REPOSITORY_OWNER','ianchitdas')))).encode()
    req=urllib.request.Request('https://api.github.com/graphql',body,{'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'pixel-pup'})
    with urllib.request.urlopen(req,timeout=30) as f: result=json.load(f)
    if result.get('errors'): raise RuntimeError(result['errors'])
    return stats(result['data']['user'],datetime.now(timezone.utc).date())

ink='#101a39'
white='#fff8e7'
gold='#ffac48'
brown='#ce602d'
blue='#86baff'
def label(d,pos,s,size,color,bold=False):
    font=ImageFont.truetype('DejaVuSansMono'+('-Bold' if bold else '')+'.ttf',size)
    d.text(pos,s,fill=color,font=font,anchor='lm')

def frame(t,data):
    im=Image.new('RGB',(1000,386),'#0d1117')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,998,384),23,'#0c172e','#233656',2)
    label(d,(32,34),'PIXEL PUP',17,blue,True)
    label(d,(796,34),'@ianchitdas',17,'#9faecd')
    sky=Image.new('RGB',(144,74),'#244895')
    p=ImageDraw.Draw(sky)
    for j,c in enumerate(['#23418b','#264897','#2a4fa3','#3159ae','#3762b6']):
        p.rectangle((0,j*15,143,j*15+14),c)
    for x,y in [(6,10),(35,5),(57,14),(8,37),(131,46),(119,56),(86,51),(69,41),(101,6),(48,9),(14,51),(4,20),(91,61)]:
        p.point((x,y),'#9cc9ff')
        if (t//4+x)%4==0:
            p.line((x-1,y,x+1,y),'#c0e3ff'); p.line((x,y-1,x,y+1),'#c0e3ff')
    for x,y in [(6,15),(104,52),(66,56),(120,5)]:
        for a,b,c in [(0,0,20),(4,-2,14),(8,-4,12)]:
            p.rectangle((x+a,y+b,x+c,y),'#446bc1')
    def poly(points,c):p.polygon(points,c)
    def box(a,b,c,e,color):p.rectangle((a,b,c,e),color)
    # Speech balloon
    for k,col in [(2,ink),(0,'#f5f8ff')]:
        p.rounded_rectangle((63-k,12-k,138+k,40+k),3,col)
        poly([(66-k,34),(59-k,44+k),(76+k,38)],col)
    # Tail and body
    a=[0,3,5,3,0,-3,-5,-3][t%8]
    for w,col in [(10,ink),(7,gold)]:
        p.line([(50,65),(60,61),(65+a,53)],col,w)
    box(62+a,50,68+a,54,white)
    p.ellipse((17,43,55,82),gold,ink,2)
    box(28,52,44,69,white)
    dy=[0,0,0,0,1,1,1,1][t%8]
    head=Image.new('RGBA',(60,60))
    q=ImageDraw.Draw(head)
    def shape(pts,col):q.polygon(pts,col)
    def rect(x,y,u,v,col):q.rectangle((x,y,u,v),col)
    # Corgi ears
    for side in (0,1):
        def ear(coords,c):shape([(59-x if side else x,y) for x,y in coords],c)
        ear([(6,28),(5,4),(8,1),(12,1),(25,15),(25,28)],ink)
        ear([(8,26),(7,5),(10,3),(12,4),(23,16),(22,26)],gold)
        ear([(10,22),(10,8),(20,19)],'#ff8975')
    shape([(11,43),(30,58),(49,43)],ink)
    shape([(14,44),(30,55),(46,44)],'#ff5061')
    rect(28,50,31,52,white)
    for r,c in [(0,ink),(2,gold)]:
        q.rounded_rectangle((4+r,12+r,55-r,48-r),15,c)
    shape([(28,14),(31,14),(34,25),(36,31),(46,33),(52,31),(51,39),(46,44),(40,46),(19,46),(12,43),(8,38),(7,31),(14,33),(24,31)],white)
    for x in [17,39]:
        rect(x-1,21,x+4,22,white)
        if t in (5,18):rect(x,29,x+4,30,ink)
        else:
            rect(x,26,x+4,31,ink);rect(x+1,26,x+2,27,'white')
        rect(x-3,34,x+2,35,'#ff9979')
    rect(26,32,33,34,ink);rect(28,35,31,36,ink)
    rect(29,37,30,39,ink)
    rect(26,39,33,42+dy,ink);rect(28,41,31,44+dy,'#fb6173')
    rect(24,38,26,39,ink);rect(33,38,35,39,ink)
    sky.paste(head,(6,8+dy),head)
    box(0,66,143,73,ink);box(0,67,143,68,'#7995cb');box(0,69,143,73,'#203567')
    for x in [15,44]:
        p.rounded_rectangle((x,60,x+13,69),4,ink)
        p.rounded_rectangle((x+2,62,x+11,68),3,white)
        for i in [5,9]:box(x+i,66,x+i,68,'#e5b787')
    im.paste(sky.resize((576,296),Image.Resampling.NEAREST),(32,61))
    label(d,(309,143),"hi, i'm anchit",29,ink,True)
    label(d,(309,184),"i build AI agents",24,'#2358a7',True)
    if data:
        for i,(key,val) in enumerate(zip(['MOOD','LAST 7D','STREAK','REPOS','FOLLOWERS'],data)):
            y=94+42*i
            if i==1: val += ' contribs'
            label(d,(646,y),key,16,blue,True)
            label(d,(788,y),val,22,white,True)
        label(d,(646,304),'ACTIVE DAYS',16,blue,True)
        for j in range(7):
            x=790+j*25
            d.rectangle((x,295,x+18,313),blue if j<data[-1] else '#223657')
        label(d,(646,345),'7 days of GitHub activity',15,'#a6b7d5')
    else:
        label(d,(646,113),'PLAYER 01',17,blue,True)
        label(d,(646,158),'Anchit Das',33,white,True)
        label(d,(646,211),'building in public',22,blue,True)
        label(d,(646,277),'Every contribution',20,white)
        label(d,(646,308),'feeds the pup!',20,white)
    return im.quantize(colors=192)

if __name__=='__main__':
    data=fetch(os.environ['GH_TOKEN']) if os.getenv('GH_TOKEN') else None
    frames=[frame(i,data) for i in range(24)]
    frames[0].save('assets/pup.gif',save_all=True,append_images=frames[1:],duration=130,loop=0,optimize=True)
