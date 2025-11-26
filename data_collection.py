import requests
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
import json

session = requests.Session()

def data_colect(id):
    pokemon = {}
    url = f'https://pokeapi.co/api/v2/pokemon/{id}/'
    response = session.get(url)
    data = response.json()
    pokemon['id'] = data['id']
    pokemon['name'] = data['name']
    pokemon['type'] = [i['type']['name'] for i in data['types']]
    for i in range(len(data['stats'])):
        pokemon[data['stats'][i]['stat']['name']] = data['stats'][i]['base_stat']
    
    pokemon['moves'] = []

    for move in data['moves']:
        move_name = move['move']['name']
        url_moves = move['move']['url']

        response_moves = session.get(url_moves)
        
        data_moves = response_moves.json()
        move_power = data_moves.get('power')
        if move_power is None:
            move_power = 0

        pokemon['moves'].append({'name':move_name,'type':data_moves['type']['name'],'damage_class':data_moves['damage_class']['name'],'power':move_power})
    print(f'pokemon coletado: {pokemon['id']}|{pokemon['name']}.')
    return pokemon

lista_pokemon = []
i = range(1, 1026)

with ThreadPoolExecutor(max_workers=20) as executor:
    resultados = executor.map(data_colect, i)

for pokemon in resultados:
    lista_pokemon.append(pokemon)

with open('pokemon_database.json', 'w') as f:
    json.dump(lista_pokemon, f, indent=2)

# Collect type chart info Attacker

type_chart_attacker = {}
#type_chart_defender = {}

for id in range(1,19):
    url = f'https://pokeapi.co/api/v2/type/{id}/'
    response = session.get(url)
    data = response.json()

    relations = data['damage_relations']

    name = data['name']
    type_chart_attacker[name] = {}
    #type_chart_defender[name] = {}

    # Vantagens
    for defender in relations['no_damage_to']:
        defender_name = defender['name']
        type_chart_attacker[name][defender_name] = 0

    for defender in relations['half_damage_to']:
        defender_name = defender['name']
        type_chart_attacker[name][defender_name] = 0.5

    for defender in relations['double_damage_to']:
        defender_name = defender['name']
        type_chart_attacker[name][defender_name] = 2

    # # Fraquezas
    # for attacker in relations['no_damage_from']:
    #     attacker_name = attacker['name']
    #     type_chart_defender[name][attacker_name] = 0

    # for attacker in relations['half_damage_from']:
    #     attacker_name = attacker['name']
    #     type_chart_defender[name][attacker_name] = 0.5

    # for attacker in relations['double_damage_from']:
    #     attacker_name = attacker['name']
    #     type_chart_defender[name][attacker_name] = 2


with open('type_chart_attacker.json', 'w') as f:
    json.dump(type_chart_attacker, f, indent=2)

# with open('type_chart_defender.json', 'w') as f:
#     json.dump(type_chart_defender, f, indent=2)

session = requests.Session()

url = "https://pkmn.github.io/smogon/data/sets/gen9.json"
response = session.get(url)
sets = response.json()

with open('sets_gen9.json', 'w') as f:
    json.dump(sets, f, indent=2)