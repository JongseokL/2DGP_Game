from pathlib import Path
import os
from pico2d import load_image, load_font, draw_rectangle, get_canvas_width, get_canvas_height
import session_state
from engine import Engine
from weapon_system import CATALOG

PAGES = ('maintenance', 'colors', 'engine', 'vehicle', 'weapons')
TABS = {'colors': '차량 색상', 'engine': '엔진 업그레이드',
        'vehicle': '차량 업그레이드', 'weapons': '무기'}
COLORS = {'black': '검정', 'red': '빨강', 'pink': '핑크', 'white': '흰색',
          'gold': '금색', 'silver': '실버', 'blue': '파랑'}
SWATCHES = ((35,35,38), (190,40,40), (240,110,165), (240,240,240),
            (207,164,59), (165,175,185), (45,95,210))


class WorkshopUI:
    def __init__(self):
        root = Path(__file__).resolve().parent
        self.background = load_image(str(root / 'assets/images/ui/garage_empty_v1.png'))
        self.sports2_preview = load_image(str(root / 'assets/images/ui/sports_car_02_color_previews_v1.png'))
        self.sports_preview = load_image(str(root / 'assets/images/ui/sports_car_01_color_previews_v1.png'))
        self.sedan_preview = load_image(str(root / 'assets/images/ui/sedan_color_previews_v1.png'))
        self.preview = load_image(str(root / 'assets/images/ui/van_color_previews_transparent_v2.png'))
        path = str(Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts/malgunbd.ttf')
        self.small = load_font(path, 18)
        self.font = load_font(path, 24)
        self.heading = load_font(path, 36)

    def buttons(self, page):
        result = {name: (.03, .24 + i*.12, .25, .33 + i*.12)
                  for i, name in enumerate(TABS)}
        if page in ('maintenance', 'colors'):
            for i, name in enumerate(COLORS):
                left = .285 + i*.063
                result['color_' + name] = (left, .73, left+.055, .82)
        elif page == 'vehicle':
            result.update({'model_van': (.28,.71,.50,.78),
                           'model_luxury_sedan': (.52,.71,.74,.78),
                           'model_sports_car_01': (.28,.80,.50,.87),
                           'model_sports_car_02': (.52,.80,.74,.87)})
        elif page == 'weapons':
            for i,key in enumerate(CATALOG):
                result['weapon_'+key]=(.29,.27+i*.13,.75,.38+i*.13)
        elif page == 'engine':
            result['increase'] = (.29,.74,.74,.82)
        result['back'] = (.03,.86,.25,.94)
        return result

    def draw(self, page, selected, people):
        if page=='weapons':
            self.draw_weapons(selected)
            return
        w,h = get_canvas_width(),get_canvas_height()
        self.background.draw(w / 2, h / 2, w, h)
        self.heading.draw(w*.03,h*.92,'차량 정비', (245,245,245))
        self.small.draw(w*.29,h*.92,'GARAGE / '+TABS.get(page,'차량 미리보기'),(150,165,180))
        self.font.draw(w*.79,h*.15,'엔지니어',(255,190,35))
        self.small.draw(w*.77,h*.10,'출발 전에 준비하세요.',(190,200,210))
        color = session_state.vehicle_color
        if page in ('maintenance','colors') and selected and selected.startswith('color_'):
            color = selected[6:]
        model = session_state.vehicle_model
        if page == 'vehicle' and selected in ('model_van', 'model_luxury_sedan', 'model_sports_car_01', 'model_sports_car_02'):
            model = selected[6:]
        atlas = {'van': self.preview, 'luxury_sedan': self.sedan_preview,
                 'sports_car_01': self.sports_preview, 'sports_car_02': self.sports2_preview}[model]
        index = tuple(COLORS).index(color)
        # Use proportional cell boundaries so odd image dimensions do not shift colors.
        column, row = index % 4, index // 4
        left, right = round(column * atlas.w / 4), round((column + 1) * atlas.w / 4)
        bottom, top = round((1-row) * atlas.h / 2), round((2-row) * atlas.h / 2)
        cw, ch = right-left, top-bottom
        atlas.clip_draw(left, bottom, cw, ch, w*.505, h*.56, w*.43, w*.43*ch/cw)
        self.font.draw(w*.30,h*.79,{'van': '기본 밴', 'luxury_sedan': '고급 세단', 'sports_car_01': '스포츠카 1', 'sports_car_02': '스포츠카 2'}[model],(245,245,245))
        self.small.draw(w*.30,h*.32,'색상: '+COLORS[color],(245,245,245))
        if page in ('maintenance','colors'):
            self.small.draw(w*.29,h*.12,'클릭 / Enter로 적용 · 다음 주행부터 반영',(190,200,210))
        elif page == 'engine':
            engine = Engine(session_state.engine_level)
            self.small.draw(w*.30,h*.28,f'엔진 Lv. {engine.level} / 10   |   보유 ${session_state.currency:,}',(245,245,245))
            cost = engine.upgrade_cost
            status = '최고 레벨입니다.' if cost is None else ('재화가 부족합니다.' if session_state.currency < cost else '구매 즉시 재화 차감 · 다음 주행부터 적용')
            self.small.draw(w*.30,h*.12,status,(255,190,35))
            self.small.draw(w*.30,h*.08,f'최고 속도 {engine.max_speed:.1f}',(190,200,210))
        elif page == 'vehicle':
            cost = session_state.VEHICLE_PRICES[model]
            owned = model in session_state.owned_vehicles
            status = '보유 차량 · 무료 선택' if owned else f'구매 ${cost:,}'
            if not owned and session_state.currency < cost:
                status += ' · 재화 부족'
            self.small.draw(w*.29,h*.08,status,(255,190,35))
            self.small.draw(w*.29,h*.04,f'보유 ${session_state.currency:,} · 클릭 / Enter로 구매 또는 선택',(190,200,210))
        elif page == 'weapons':
            self.small.draw(w*.29,h*.20,'오일 [O]   지뢰 [I]   총알 [P]',(245,245,245))
        labels = dict(TABS, back='돌아가기', decrease='−', increase='+',
                      model_van='기본 밴', model_luxury_sedan='고급 세단', model_sports_car_01='스포츠카 1', model_sports_car_02='스포츠카 2')
        if page == 'engine':
            cost = Engine(session_state.engine_level).upgrade_cost
            labels['increase'] = '최고 레벨 달성' if cost is None else f'Lv. {session_state.engine_level+1} 업그레이드  ${cost:,}'
        for name,(l,t,r,b) in self.buttons(page).items():
            active = selected == name
            background = (255,190,35) if active else (38,47,59)
            draw_rectangle(l*w,(1-b)*h,r*w,(1-t)*h,*background,filled=True)
            if name.startswith('color_'):
                key=name[6:];i=tuple(COLORS).index(key)
                draw_rectangle((l+.008)*w,(1-t-.039)*h,(r-.008)*w,(1-t-.008)*h,*SWATCHES[i],filled=True)
                label=COLORS[key]+('·' if key==session_state.vehicle_color else '')
                self.small.draw((l+.004)*w,(1-b+.02)*h,label,(20,23,28) if active else (245,245,245))
            elif name.startswith('model_'):
                model_key = name[6:]
                owned = model_key in session_state.owned_vehicles
                text_color = (20,23,28) if active else (245,245,245)
                self.small.draw((l+.012)*w,(1-t-.023)*h,labels[name],text_color)
                price_label = '선택 중' if model_key == session_state.vehicle_model else '보유' if owned else f'${session_state.VEHICLE_PRICES[model_key]:,}'
                self.small.draw((l+.012)*w,(1-b+.015)*h,price_label,text_color)
            else:
                self.font.draw((l+.012)*w,(1-(t+b)/2)*h,labels[name],(20,23,28) if active else (245,245,245))
            if name == page or name == 'model_' + session_state.vehicle_model:
                draw_rectangle(l*w,(1-b)*h,r*w,(1-t)*h,255,190,35)


    def draw_weapons(self, selected):
        w,h=get_canvas_width(),get_canvas_height()
        self.background.draw(w/2,h/2,w,h)
        draw_rectangle(w*.27,h*.15,w*.78,h*.85,18,25,35,filled=True)
        self.heading.draw(w*.29,h*.80,'무기 상점',(245,245,245))
        self.small.draw(w*.29,h*.75,f'보유 ${session_state.currency:,} · 구매 후 영구 보유',(255,200,70))
        for key,(l,t,r,b) in self.buttons('weapons').items():
            active=key==selected
            draw_rectangle(l*w,(1-b)*h,r*w,(1-t)*h,*((255,190,35) if active else (38,47,59)),filled=True)
            color=(20,23,28) if active else (245,245,245)
            if key.startswith('weapon_'):
                kind=key[7:];name,price,interval,description=CATALOG[kind]
                status='장착 중' if session_state.equipped_weapon==kind else '보유 · 장착' if kind in session_state.owned_weapons else f'구매 ${price:,}'
                if kind not in session_state.owned_weapons and session_state.currency<price:status+=' · 잔액 부족'
                self.font.draw((l+.015)*w,(1-t-.035)*h,name+'  /  '+status,color)
                self.small.draw((l+.015)*w,(1-b+.02)*h,description,color)
            else:self.font.draw((l+.012)*w,(1-(t+b)/2)*h,TABS.get(key,'돌아가기'),color)
        self.small.draw(w*.29,h*.18,'Space 후방 발사 · 한 스테이지에 한 종류 고정',(225,230,240))
