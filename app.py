import streamlit as st
from pet import Pet
from db import init_db, get_pet_by_id, save_pet, list_pets, create_pet, log_event
import pandas as pd

st.set_page_config(page_title='Pip - Tamagotchi', layout='wide')

init_db()
if len(list_pets()) == 0:
    create_pet('Pip')

if 'selected_pet_id' not in st.session_state:
    st.session_state.selected_pet_id = list_pets()[0]['id']

if 'pets_dict' not in st.session_state:
    pets = list_pets()
    st.session_state.pets_dict = {p['id']: p['name'] for p in pets}

st.sidebar.title('Pets')
st.session_state.selected_pet_id = st.sidebar.selectbox(
    'Select pet',
    options=list(st.session_state.pets_dict.keys()),
    format_func=lambda x: st.session_state.pets_dict[x],
    index=list(st.session_state.pets_dict.keys()).index(st.session_state.selected_pet_id)
)

new_pet_name = st.sidebar.text_input('New pet name', '') 
if st.sidebar.button('Create Pet') and new_pet_name.strip():
    create_pet(new_pet_name.strip())
    pets = list_pets()
    st.session_state.pets_dict = {p['id']: p['name'] for p in pets}
    st.session_state.selected_pet_id = pets[-1]['id']

st.sidebar.write('---')
st.sidebar.write('Made with love - Python only (Streamlit + Pillow + sqlite3)')

pet_row = get_pet_by_id(st.session_state.selected_pet_id)
pet = Pet.from_row(pet_row)
pet.apply_decay()
save_pet(pet)

col1, col2 = st.columns([1, 2])

with col1:
    st.title(f"{pet.name} - {pet.stage_title()}")
    st.markdown('Interact with your pet. Growth and personality make it unique!')
    gif_bytes = pet.generate_gif(size=220, frames=10)
    st.image(gif_bytes)

    st.subheader('Actions')
    c1, c2, c3, c4 = st.columns(4)

    if c1.button('Feed'):
        pet.action('feed')
        log_event(pet.id, 'feed')
        save_pet(pet)
    if c2.button('Play'):
        pet.action('play')
        log_event(pet.id, 'play')
        save_pet(pet)
    if c3.button('Clean'):
        pet.action('clean')
        log_event(pet.id, 'clean')
        save_pet(pet)
    if c4.button('Sleep'):
        pet.action('sleep')
        log_event(pet.id, 'sleep')
        save_pet(pet)

    st.write('---')
    st.subheader('Quick Stats')
    st.metric('Hunger', f"{pet.hunger}/100")
    st.metric('Happiness', f"{pet.happiness}/100")
    st.metric('Energy', f"{pet.energy}/100")
    st.metric('Cleanliness', f"{pet.cleanliness}/100")

    if pet.achievements:
        st.write('Achievements:')
        for a in pet.achievements:
            st.success(a)

with col2:
    st.header('Dashboard & Mini-Games')
    st.subheader('Detailed Stats')
    stats = {
        'Hunger': pet.hunger,
        'Happiness': pet.happiness,
        'Energy': pet.energy,
        'Cleanliness': pet.cleanliness
    }
    st.bar_chart(list(stats.values()))

    st.subheader('Growth & Personality')
    st.write(f"Stage: **{pet.stage_title()}** - Age: {pet.age_days()} days")
    st.write(f"Personality: **{pet.personality}**")

    st.subheader('Rock-Paper-Scissors')
    st.write('Play RPS with your pet. Winning increases its happiness.')
    choice = st.selectbox('Your move', ['Rock', 'Paper', 'Scissors'])
    if st.button('Play RPS'):
        result, pet_move = pet.play_rps(choice)
        st.write(f"Pet chose **{pet_move}** - You **{result}**!")
        save_pet(pet)

    st.write('---')
    st.subheader('Utilities')
    if st.button('Export pet state'):
        csv = pet.to_csv()
        st.download_button(
            'Download CSV',
            csv,
            file_name=f'{pet.name}_state.csv',
            mime='text/csv'
        )

    if st.button('Reset Pet'):
        pet.reset()
        save_pet(pet)
        st.success('Pet reset!')

