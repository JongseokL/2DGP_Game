"""NPC의 강한 충돌 누적. 플레이어는 파괴하지 않는다."""
import wreck_images
from pico2d import get_canvas_width

STRONG_IMPACT = 240.0

def damage(car, speed):
    if getattr(car,'destroyed',False) or hasattr(car,'vehicle_model') or speed < STRONG_IMPACT:return
    car.hard_hits = getattr(car,'hard_hits',0)+1
    kind = wreck_images.kind_for(car)
    if car.hard_hits >= (8 if kind in ('police_bus','civilian_truck') else 5):
        wreck_images.mark_destroyed(car)
        car.speed=0.0
        if hasattr(car,'lateral_speed'):car.lateral_speed=0.0
        if hasattr(car,'steer_direction'):car.steer_direction=0

def prepare(vehicles):
    for car in vehicles:
        contacts=getattr(car,'damage_contacts',{})
        aa=car.get_bb()
        for other in list(contacts):
            bb=other.get_bb()
            if other not in vehicles or aa[2]+6<bb[0] or bb[2]+6<aa[0] or aa[3]+6<bb[1] or bb[3]+6<aa[1]:
                del contacts[other]
        car.damage_contacts=contacts
        if aa[0]>6 and aa[2]<get_canvas_width()-6:car.wall_contact=False

def contact(a,b,speed,player):
    if a is not player and b is not player:return
    other=b if a is player else a
    contacts=getattr(other,'damage_contacts',{})
    if player not in contacts and speed>=STRONG_IMPACT:
        other.player_damaged = True
        damage(other,speed);contacts[player]=True
    other.damage_contacts=contacts

def walls(vehicles,before,dt,player,horizontal):
    for car in vehicles:
        if car is player or car in horizontal:continue
        left,bottom,right,top=car.get_bb()
        # 화면 아래/위에서 진입하거나 퇴장하는 차량은 제외한다.
        if top<0:continue
        correction=-left if left<0 else get_canvas_width()-right if right>get_canvas_width() else 0
        if not correction:continue
        old=before.get(car,(car.x,car.y))
        speed=max(abs((car.x-old[0])/dt),abs(getattr(car,'impact_vx',0)))
        if not getattr(car,'wall_contact',False):damage(car,speed)
        car.wall_contact=True;car.x+=correction;car.impact_vx=0.0
