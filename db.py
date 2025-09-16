# db.py — SQLite helpers
import sqlite3
import time
import json

DB_PATH='tamagotchi.db'

def conn():
    return sqlite3.connect(DB_PATH)

def init_db():
    c = conn(); cur=c.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS pets (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, hunger INTEGER, happiness INTEGER, energy INTEGER, cleanliness INTEGER, last_update INTEGER, personality TEXT, created_at INTEGER, achievements TEXT)''')
    cur.execute('''CREATE TABLE IF NOT EXISTS events (ts INTEGER, pet_id INTEGER, ev TEXT)''')
    c.commit(); c.close()

def create_pet(name):
    c = conn(); cur=c.cursor(); now=int(time.time())
    cur.execute('INSERT INTO pets (name, hunger, happiness, energy, cleanliness, last_update, personality, created_at, achievements) VALUES (?,?,?,?,?,?,?,?,?)', (name,20,80,70,90,now,None,now,'[]'))
    c.commit(); c.close()

def list_pets():
    c = conn(); cur=c.cursor()
    cur.execute('SELECT id, name FROM pets')
    rows = [{'id':r[0],'name':r[1]} for r in cur.fetchall()]
    c.close(); return rows

def get_pet_by_id(pid):
    c = conn(); cur=c.cursor()
    cur.execute('SELECT id,name,hunger,happiness,energy,cleanliness,last_update,personality,created_at,achievements FROM pets WHERE id=?',(pid,))
    r = cur.fetchone()
    if not r:
        c.close(); return None
    obj = {'id':r[0],'name':r[1],'hunger':r[2],'happiness':r[3],'energy':r[4],'cleanliness':r[5],'last_update':r[6],'personality':r[7],'created_at':r[8],'achievements': json.loads(r[9] or '[]')}
    c.close(); return obj

def save_pet(pet):
    c = conn(); cur=c.cursor(); ach = json.dumps(pet.achievements)
    cur.execute('UPDATE pets SET hunger=?, happiness=?, energy=?, cleanliness=?, last_update=?, personality=?, achievements=? WHERE id=?', (pet.hunger, pet.happiness, pet.energy, pet.cleanliness, pet.last_update, pet.personality, ach, pet.id))
    c.commit(); c.close()

def log_event(pet_id, ev):
    c = conn(); cur=c.cursor(); cur.execute('INSERT INTO events (ts, pet_id, ev) VALUES (?,?,?)', (int(time.time()), pet_id, ev))
    c.commit(); c.close()
