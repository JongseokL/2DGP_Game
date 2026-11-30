"""이번 주행의 시작 보상에서 충돌 손실만 차감한다."""
import session_state

class StageIncome:
    def __init__(self, starting_amount):
        self.starting_amount = max(0,int(starting_amount))
        self.amount = self.starting_amount
        self.time = 0.0
        self.contacts = {}
        self.notifications = []

    def update(self, dt, player, vehicles):
        self.time += dt
        self.notifications = [(value,created,rate) for value,created,rate in self.notifications
                              if self.time-created<1.6]
        active = set(vehicles)
        pa = player.get_bb()
        for other,when in list(self.contacts.items()):
            if other not in active:
                del self.contacts[other]
                continue
            bb = other.get_bb()
            separated = pa[2]+10<bb[0] or bb[2]+10<pa[0] or pa[3]+10<bb[1] or bb[3]+10<pa[1]
            if separated and self.time-when>=.5:
                del self.contacts[other]

    def collision(self, other, relative_speed):
        if getattr(other,'destroyed',False) or other in self.contacts or relative_speed<=1e-6:
            return 0
        self.contacts[other] = self.time
        # 접촉 방향의 상대 속도 0~800px/s를 0.5~2%로 대응시킨다.
        severity = min(1.0,max(0.0,relative_speed)/800.0)
        rate = .005+.015*severity
        loss = min(self.amount, round(self.starting_amount*rate))
        if loss<=0:
            return 0
        self.amount -= loss
        # 시작 보상은 이미 주행 진입 시 지급되었으므로 손실만 잔액에 반영한다.
        session_state.currency = max(0,session_state.currency-loss)
        self.notifications.append((loss,self.time,rate))
        self.notifications = self.notifications[-3:]
        return loss
