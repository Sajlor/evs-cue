import time, requests
from StreamDeck.DeviceManager import DeviceManager
from StreamDeck.ImageHelpers import PILHelper
from PIL import ImageDraw, ImageFont
BASE='http://127.0.0.1:8080'
def callback(deck,key,pressed):
    if not pressed: return
    n=deck.key_count()
    body={'action':'next' if key==n-2 else 'clear' if key==n-1 else 'add','index':key}
    try: requests.post(BASE+'/api/action',json=body,headers={'X-EVS-Local':'streamdeck'},timeout=2).raise_for_status()
    except requests.RequestException as e: print(e,flush=True)
def paint(deck,items,count):
    n=deck.key_count()
    for k in range(n):
        if k==n-2: label,color=f'NEXT\n{count}','#333333'
        elif k==n-1: label,color='CLEAR','#555555'
        elif k<len(items): label,color=items[k]['name'],'%s'%items[k]['color']
        else: label,color='','#000000'
        im=PILHelper.create_image(deck,background=color)
        draw=ImageDraw.Draw(im); font=ImageFont.truetype('DejaVuSans-Bold.ttf',max(10,im.width//6))
        rgb=im.getpixel((0,0)); fg='black' if sum(rgb[:3])/3>150 else 'white'
        draw.multiline_text((im.width/2,im.height/2),label[:20],font=font,fill=fg,anchor='mm',align='center')
        with deck: deck.set_key_image(k,PILHelper.to_native_format(deck,im))
while True:
    decks=[]
    try:
        decks=[d for d in DeviceManager().enumerate() if d.is_visual()]
        for d in decks:
            d.open(); d.reset(); d.set_brightness(70); d.set_key_callback(callback)
        previous=None
        while decks:
            r=requests.get(BASE+'/api/state',timeout=2); r.raise_for_status(); s=r.json()
            current=(s['buttons'],len(s['queue']))
            if current!=previous:
                for d in decks: paint(d,*current)
                previous=current
            time.sleep(.5)
    except Exception as e: print(e,flush=True)
    finally:
        for d in decks:
            try: d.close()
            except Exception: pass
    time.sleep(2)
