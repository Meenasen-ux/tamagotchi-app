# pet.py — Pet logic, growth stages, personality, graphics
from PIL import Image, ImageDraw
import io
import time
import random

MAX_STAT = 100

# Base effects and decay (personalities will modify these)
BASE_DECAY = {'hunger': 10, 'happiness': 8, 'energy': 6, 'cleanliness': 4}
ACTIONS = {
    'feed':     {'hunger': -30, 'happiness': +5},
    'play':     {'happiness': +25, 'energy': -15, 'cleanliness': -5},
    'clean':    {'cleanliness': +40, 'happiness': +3},
    'sleep':    {'energy': +50, 'hunger': +10}
}

STAGES = [
    {'title': 'Egg', 'min_age': 0, 'min_score': 0},
    {'title': 'Child', 'min_age': 1, 'min_score': 10},
    {'title': 'Adult', 'min_age': 7, 'min_score': 40},
    {'title': 'Elder', 'min_age': 30, 'min_score': 20}
]

PERSONALITIES = {
    'Lazy': {'decay_mult': 0.9, 'play_bias': -5},
    'Playful': {'decay_mult': 1.0, 'play_bias': 10},
    'Grumpy': {'decay_mult': 1.1, 'play_bias': -10},
}

class Pet:
    def __init__(self, id, name, hunger=20, happiness=80, energy=70, cleanliness=90, last_update=None, personality=None, created_at=None, achievements=None):
        self.id = id
        self.name = name
        self.hunger = hunger
        self.happiness = happiness
        self.energy = energy
        self.cleanliness = cleanliness
        self.last_update = last_update or int(time.time())
        self.personality = personality or random.choice(list(PERSONALITIES.keys()))
        self.created_at = created_at or int(time.time())
        self.achievements = achievements or []

    @classmethod
    def from_row(cls, row):
        # row: dict from db.get_pet_by_id
        return cls(row['id'], row['name'], row['hunger'], row['happiness'], row['energy'], row['cleanliness'], row['last_update'], row.get('personality'), row.get('created_at'), row.get('achievements') or [])

    def clamp(self, v):
        return max(0, min(MAX_STAT, int(v)))

    def age_days(self):
        return int((int(time.time()) - self.created_at) / 86400)

    def overall_score(self):
        # used to decide growth
        return (MAX_STAT - self.hunger) * 0.4 + self.happiness * 0.4 + self.energy * 0.2

    def stage_title(self):
        score = self.overall_score()
        age = self.age_days()
        curr = STAGES[0]['title']
        for s in STAGES:
            if age >= s['min_age'] and score >= s['min_score']:
                curr = s['title']
        return curr

    def apply_decay(self):
        now = int(time.time())
        elapsed = now - self.last_update
        if elapsed <= 0:
            return
        hours = elapsed / 3600.0
        mult = PERSONALITIES[self.personality]['decay_mult'] if self.personality in PERSONALITIES else 1.0
        self.hunger = self.clamp(self.hunger + BASE_DECAY['hunger'] * hours * mult)
        self.happiness = self.clamp(self.happiness - BASE_DECAY['happiness'] * hours * mult)
        self.energy = self.clamp(self.energy - BASE_DECAY['energy'] * hours * mult)
        self.cleanliness = self.clamp(self.cleanliness - BASE_DECAY['cleanliness'] * hours * mult)
        self.last_update = now

    def action(self, name):
        if name not in ACTIONS:
            return
        effects = ACTIONS[name]
        bias = PERSONALITIES[self.personality]['play_bias'] if self.personality in PERSONALITIES else 0
        for k, d in effects.items():
            delta = d
            if k == 'happiness':
                delta += bias
            setattr(self, k, self.clamp(getattr(self, k) + delta))
        # award achievements
        if self.hunger < 10 and 'Well Fed' not in self.achievements:
            self.achievements.append('Well Fed')
        if self.cleanliness > 95 and 'Sparkling' not in self.achievements:
            self.achievements.append('Sparkling')
        self.last_update = int(time.time())

    def play_rps(self, user_choice):
        options = ['Rock','Paper','Scissors']
        pet_choice = random.choice(options)
        u = options.index(user_choice)
        p = options.index(pet_choice)
        # result: win/lose/draw for user
        if u==p:
            res='draw'
        elif (u-p)%3==1:
            res='win'
            # reward pet
            self.happiness = self.clamp(self.happiness + 10 + (PERSONALITIES[self.personality]['play_bias'] if self.personality in PERSONALITIES else 0))
        else:
            res='lose'
            self.happiness = self.clamp(self.happiness - 5)
        self.last_update = int(time.time())
        return res, pet_choice

    # Graphics: simple pixel pet (different skins by stage)
    def palette(self):
        mood = self.overall_score()
        if mood > 70:
            return ((255,223,134),(255,180,120),(70,70,70),(255,255,255))
        elif mood > 40:
            return ((200,230,255),(150,200,255),(60,60,60),(255,255,255))
        else:
            return ((180,180,220),(140,130,170),(50,50,50),(255,255,255))

    def draw_pixel(self, scale=8, frame=0):
        grid = [
            [0,0,1,1,1,1,0,0],
            [0,1,2,2,2,2,1,0],
            [1,2,2,2,2,2,2,1],
            [1,2,3,2,2,3,2,1],
            [1,2,2,2,2,2,2,1],
            [0,1,2,2,2,2,1,0],
            [0,0,1,2,2,1,0,0],
            [0,0,0,1,1,0,0,0],
        ]
        pal = self.palette()
        blink = (frame % 20) < 3
        px = Image.new('RGBA', (len(grid[0])*scale, len(grid)*scale), (0,0,0,0))
        draw = ImageDraw.Draw(px)
        for y,row in enumerate(grid):
            for x,val in enumerate(row):
                if val == 0:
                    continue
                color = pal[1] if val==2 else (pal[0] if val==1 else pal[2])
                draw.rectangle([x*scale, y*scale, (x+1)*scale-1, (y+1)*scale-1], fill=color)
        # eyes
        eye_y = 2*scale
        left_eye_x = 2*scale
        right_eye_x = 5*scale
        eye_color = pal[3]
        if blink:
            draw.rectangle([left_eye_x, eye_y, left_eye_x+scale-1, eye_y+scale-1], fill=pal[2])
            draw.rectangle([right_eye_x, eye_y, right_eye_x+scale-1, eye_y+scale-1], fill=pal[2])
        else:
            draw.ellipse([left_eye_x, eye_y, left_eye_x+scale-1, eye_y+scale-1], fill=eye_color)
            draw.ellipse([right_eye_x, eye_y, right_eye_x+scale-1, eye_y+scale-1], fill=eye_color)
        # mouth
        mouth_y = 4*scale
        mouth = 'happy' if self.happiness>60 else ('neutral' if self.happiness>35 else 'sad')
        if mouth == 'happy':
            draw.arc([3*scale, mouth_y, 5*scale, mouth_y+2*scale], start=0, end=180, fill=pal[2], width=1)
        elif mouth == 'neutral':
            draw.line([3*scale, mouth_y+scale, 5*scale, mouth_y+scale], fill=pal[2], width=1)
        else:
            draw.arc([3*scale, mouth_y, 5*scale, mouth_y+2*scale], start=180, end=360, fill=pal[2], width=1)
        return px

    def generate_gif(self, size=256, frames=8):
        imgs = []
        scale = size // 8
        for f in range(frames):
            im = self.draw_pixel(scale=scale, frame=f).convert('RGBA').resize((size,size), Image.NEAREST)
            imgs.append(im)
        out = io.BytesIO()
        imgs[0].save(out, format='GIF', save_all=True, append_images=imgs[1:], duration=120, loop=0, disposal=2)
        out.seek(0)
        return out.getvalue()

    def to_csv(self):
        return f'name,hunger,happiness,energy,cleanliness,last_update\\n{self.name},{self.hunger},{self.happiness},{self.energy},{self.cleanliness},{self.last_update}\\n'

    def reset(self):
        self.hunger=20; self.happiness=80; self.energy=70; self.cleanliness=90; self.last_update=int(time.time()); self.achievements=[]
