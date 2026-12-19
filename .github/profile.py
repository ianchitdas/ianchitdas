"""Render an animated profile card. Requires GH_TOKEN to refresh the card."""
import os, json, urllib.request
from datetime import date, datetime, timezone, timedelta
from PIL import Image, ImageDraw, ImageFont

def stats(user, today):
    counts = {d['date']:d['contributionCount'] for w in user['contributionsCollection']['contributionCalendar']['weeks'] for d in w['contributionDays']}
    days = [counts.get((today-timedelta(days=i)).isoformat(),0) for i in range(365)]
    streak = 0
    for n in days[0 if days[0] else 1:]:
        if not n: break
        streak += 1
    week = sum(days[:7])
    if not counts or max(counts) < (today-timedelta(days=1)).isoformat():
        raise ValueError("Missing or stale contribution calendar")
    age=(today-date.fromisoformat(user['createdAt'][:10])).days
    return (f'{week:,}', str(streak)+' day'+('' if streak==1 else 's'),
            f'{age:,} days',f"{user['repositories']['totalCount']:,}",today.strftime('%d %b %Y'))

def fetch(token):
    query = '''query($name:String!){user(login:$name){
      createdAt
      repositories(first:1, privacy:PUBLIC, ownerAffiliations:[OWNER]){totalCount}
      contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
    }}'''
    body=json.dumps(dict(query=query,variables=dict(name='ianchitdas'))).encode()
    req=urllib.request.Request('https://api.github.com/graphql',body,{'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'anchit-profile'})
    with urllib.request.urlopen(req,timeout=30) as f: result=json.load(f)
    if result.get('errors'): raise RuntimeError(result['errors'])
    return stats(result['data']['user'],datetime.now(timezone.utc).date())

ink='#101a39'
blue='#86baff'
avatar=Image.open('assets/avatar.png').convert('RGBA')
avatar.thumbnail((286,286),Image.Resampling.LANCZOS)

def label(d,pos,s,size,color,bold=False):
    font=ImageFont.truetype('DejaVuSansMono'+('-Bold' if bold else '')+'.ttf',size)
    d.text(pos,s,fill=color,font=font,anchor='lm')

def frame(t,data):
    im=Image.new('RGB',(1000,386),'#0d1117')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,998,384),23,'#0c172e','#233656',2)
    label(d,(32,34),'ANCHIT DAS  /  BUILDING IN PUBLIC',17,blue,True)

    sky=Image.new('RGB',(144,74),'#244895')
    p=ImageDraw.Draw(sky)
    for j,c in enumerate(['#23418b','#264897','#2a4fa3','#3159ae','#3762b6']):
        p.rectangle((0,j*15,143,j*15+14),c)
    for x in range(2,144,5):
        for y in range(2,74,5):p.point((x,y),'#3756a2')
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
        p.rounded_rectangle((66-k,12-k,139+k,40+k),3,col)
        poly([(69-k,34),(62-k,44+k),(79+k,38)],col)
    im.paste(sky.resize((576,296),Image.Resampling.NEAREST),(32,61))
    im.paste(avatar,(32,357-avatar.height),avatar)
    label(d,(315,143),"hi, i'm",28,ink)
    label(d,(448,143),"anchit",28,'#2362b0',True)
    label(d,(315,184),"i build AI agents"[:min(17,(t+1)*2)],24,ink)
    for i,(key,val) in enumerate(zip(['LAST 7 DAYS','STREAK','ACCOUNT AGE','PUBLIC REPOS'],data)):
        y=98+48*i
        label(d,(640,y),key,16,blue,True)
        label(d,(780,y),val+(' contributions' if i==0 else ''),18 if i==0 else 21,'#e0ecff',True)
    label(d,(640,306),'@ianchitdas',17,'#a6b7d5')
    label(d,(640,333),'as of '+data[4],17,'#a6b7d5')
    return im.quantize(colors=192)

def render(data):
    frames=[frame(i,data) for i in list(range(10,24))+list(range(10))]
    frames[0].save('assets/profile.gif',save_all=True,append_images=frames[1:],duration=145,loop=0,optimize=True)

if __name__=='__main__':
    render(fetch(os.environ['GH_TOKEN']))
