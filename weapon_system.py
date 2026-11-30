"""스테이지 시작 시 한 종류를 고정하는 후방 무기 시스템."""
import math
from pathlib import Path
from pico2d import load_image, draw_rectangle, SDL_KEYDOWN, SDL_KEYUP, SDLK_SPACE
import session_state
import wreck_images

CATALOG = {
    'oil': ('오일', 10_000, .6, '540도 회전 · 흔적당 2대 정지'),
    'gun': ('총', 20_000, .12, '차량별 10발 명중 시 파괴'),
    'mine': ('지뢰', 100_000, .8, '밟은 차량 1대 즉시 파괴'),
    'cannon': ('대포', 1_000_000, 1.5, '후방 탄착점 반경 150 즉시 파괴'),
}

def purchase_or_equip(kind):
    if kind not in CATALOG:return False
    if kind not in session_state.owned_weapons:
        price=CATALOG[kind][1]
        if session_state.currency<price:return False
        session_state.currency-=price
        session_state.owned_weapons+=(kind,)
    session_state.equipped_weapon=kind
    return True

def destroy(car):
    if hasattr(car,'vehicle_model') or getattr(car,'destroyed',False):return
    car.player_damaged=True
    wreck_images.mark_destroyed(car)
    car.speed=0.0
    car.lateral_speed=0.0
    car.steer_direction=0

def sweep(x0,y0,x1,y1,car,before,rx,ry):
    # 움직이는 표적과 탄환의 상대 이동으로 프레임 사이 관통을 방지한다.
    old=before.get(car,(car.x,car.y))
    x0+=car.x-old[0];y0+=car.y-old[1]
    bb=car.get_bb();bounds=(bb[0]-rx,bb[1]-ry,bb[2]+rx,bb[3]+ry)
    enter,leave=0.0,1.0
    for start,end,low,high in ((x0,x1,bounds[0],bounds[2]),(y0,y1,bounds[1],bounds[3])):
        delta=end-start
        if abs(delta)<1e-9:
            if not low<=start<=high:return None
        else:
            a,b=(low-start)/delta,(high-start)/delta
            enter=max(enter,min(a,b));leave=min(leave,max(a,b))
            if enter>leave:return None
    return enter

class StageWeapon:
    def __init__(self):
        chosen=session_state.equipped_weapon
        self.kind=chosen if chosen in session_state.owned_weapons else None
        self.held=False;self.cooldown=0.0;self.items=[];self.flashes=[]
        root=Path(__file__).resolve().parent/'assets/images/weapons'
        self.images={name:load_image(str(root/file)) for name,file in
            (('oil','oil_slick_v1.png'),('mine','mine_v1.png'),('gun','bullet_v1.png'))}

    def handle_event(self,event,car):
        if event.type==SDL_KEYDOWN and event.key==SDLK_SPACE:self.held=True
        elif event.type==SDL_KEYUP and event.key==SDLK_SPACE:self.held=False

    def update(self,dt,distance,player,vehicles,before):
        if dt<=0:return
        self.cooldown=max(0.0,self.cooldown-dt)
        self.flashes=[(x,y-distance,age+dt) for x,y,age in self.flashes if age+dt<.3]
        targets=[c for c in vehicles if c is not player and not getattr(c,'destroyed',False)]
        kept=[]
        for item in self.items:
            x,y=item['x'],item['y'];item['age']+=dt
            speed=700 if self.kind=='gun' else 500 if self.kind=='cannon' else 0
            travel=speed*dt if speed else distance
            if self.kind=='cannon':travel=min(travel,max(0,250-item['distance']))
            ny=y-travel;item['distance']+=travel
            size=2 if self.kind=='gun' else 12 if self.kind in ('mine','cannon') else 23
            hits=[]
            for car in targets:
                if getattr(car,'destroyed',False) or car in item['hit']:continue
                if self.kind=='oil' and getattr(car,'disabled',False):continue
                t=sweep(x,y,x,ny,car,before,size,50 if self.kind=='oil' else size)
                if t is not None:hits.append((t,car))
            hits.sort(key=lambda entry:entry[0])
            consumed=False
            if self.kind=='cannon' and (hits or item['distance']>=250):
                cy=y+(ny-y)*hits[0][0] if hits else ny
                for car in targets:
                    bb=car.get_bb();cx=max(bb[0],min(bb[2],x));closest_y=max(bb[1],min(bb[3],cy))
                    if (cx-x)**2+(closest_y-cy)**2<=150**2:destroy(car)
                self.flashes.append((x,cy,0.0));consumed=True
            elif self.kind in ('gun','mine') and hits:
                car=hits[0][1]
                if self.kind=='mine':destroy(car)
                else:
                    car.bullet_hits=getattr(car,'bullet_hits',0)+1
                    car.player_damaged=True
                    if car.bullet_hits>=10:destroy(car)
                consumed=True
            elif self.kind=='oil':
                for _,car in hits:
                    item['hit'].add(car)
                    car.disabled=True;car.speed=0.0;car.lateral_speed=0.0;car.steer_direction=0
                    car.oil_spin_elapsed=0.0
                    car.impact_vx=0.0;car.impact_vy=0.0
                    if len(item['hit'])>=2:consumed=True;break
            item['y']=ny
            if not consumed and ny+50>=0 and (self.kind=='oil' or item['age']<8):kept.append(item)
        self.items=kept
        # 새 발사체는 다음 프레임부터 판정하여 생성 전 구간에 명중하지 않는다.
        if self.kind and self.held and self.cooldown<=0:
            self.items.append({'x':player.x,'y':player.y-player.height/2-18,
                               'age':0.0,'distance':0.0,'hit':set()})
            self.cooldown=CATALOG[self.kind][2]

    def draw(self):
        for item in self.items:
            x,y=item['x'],item['y']
            if self.kind=='oil':self.images['oil'].clip_draw(369,92,499,1061,x,y,46,100)
            elif self.kind=='mine':self.images['mine'].clip_draw(128,117,985,1008,x,y,23,23.5)
            else:self.images['gun'].clip_draw(567,380,120,555,x,y,12 if self.kind=='cannon' else 3.5,30 if self.kind=='cannon' else 16.25)
        for x,y,age in self.flashes:
            radius=150*(age/.3)
            draw_rectangle(x-radius,y-radius,x+radius,y+radius,255,170,70)

def update_disabled(vehicles,dt):
    for car in vehicles:
        if getattr(car,'disabled',False):
            car.speed=0.0
            car.oil_spin_elapsed=min(1.5,getattr(car,'oil_spin_elapsed',0)+dt)
