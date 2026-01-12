import sys
import asyncio
import random
from poke_env import AccountConfiguration, ServerConfiguration
from poke_env.player import Player

# --- CONFIGURAÇÃO DO TIME (National Dex Ubers) ---
# Time Corrigido: Usando formas base (Rayquaza e Groudon) em vez de Mega/Primal diretos
TEAM_RAYQUAZA = """
Rayquaza @ Life Orb  
Ability: Air Lock  
EVs: 252 Atk / 4 SpD / 252 Spe  
Jolly Nature  
- Dragon Ascent  
- V-create  
- Earthquake  
- Extreme Speed  

Arceus @ Silk Scarf  
Ability: Multitype  
EVs: 240 HP / 252 Atk / 16 Spe  
Adamant Nature  
- Extreme Speed  
- Swords Dance  
- Shadow Claw  
- Recover  

Necrozma-Dusk-Mane @ Ultranecrozium Z  
Ability: Prism Armor  
EVs: 252 Atk / 4 SpD / 252 Spe  
Jolly Nature  
- Photon Geyser  
- Sunsteel Strike  
- Swords Dance  
- Earthquake  

Yveltal @ Heavy-Duty Boots  
Ability: Dark Aura  
EVs: 248 HP / 8 Def / 252 SpD  
Careful Nature  
- Foul Play  
- Roost  
- Defog  
- U-turn  

Eternatus @ Black Sludge  
Ability: Pressure  
EVs: 252 HP / 216 SpD / 40 Spe  
Calm Nature  
- Dynamax Cannon  
- Flamethrower  
- Toxic  
- Recover  

Groudon @ Red Orb  
Ability: Drought  
EVs: 252 HP / 252 Atk / 4 SpD  
Adamant Nature  
- Precipice Blades  
- Stone Edge  
- Stealth Rock  
- Swords Dance  
"""

# --- LÓGICA DO AGENTE ---
class MaxDamagePlayer(Player):
    def choose_move(self, battle):
        # Log do turno para o Streamlit capturar
        print(f"\n--- Turno {battle.turn} ---")
        
        # Se houver golpes disponíveis (não precisa trocar)
        if battle.available_moves:
            # Encontra o golpe com maior poder base
            best_move = max(battle.available_moves, key=lambda move: move.base_power)
            
            print(f"Agente: {battle.active_pokemon.species} está ativo.")
            print(f"Decisão: Atacar com {best_move.id} (Power: {best_move.base_power})")
            
            # Tenta usar Terastallize, Mega Evolução ou Ultra Burst se disponível
            # Nota: Mega Rayquaza evolui automaticamente ao usar Dragon Ascent se não segurar Z-Crystal
            if battle.can_tera:
                print(">> Ativando Terastallize!")
                return self.create_order(best_move, terastallize=True)
            if battle.can_mega_evolve:
                print(">> Ativando Mega Evolução!")
                return self.create_order(best_move, mega=True)
            if battle.can_ultra_burst:
                print(">> Ativando Ultra Burst!")
                return self.create_order(best_move, ultra_burst=True)
            
            return self.create_order(best_move)
        
        # Se precisar trocar de Pokémon (o atual desmaiou)
        else:
            print("Agente: Pokémon desmaiou ou precisa trocar.")
            return self.choose_random_move(battle)

# --- FUNÇÃO PRINCIPAL ---
async def main():
    # 1. Recuperar argumentos passados pelo Streamlit
    # sys.argv[0] é o nome do script, [1] é o bot_name, [2] é o opponent_name
    try:
        if len(sys.argv) < 3:
            print("ERRO: Argumentos insuficientes. Execute via app.py.")
            return

        bot_username = sys.argv[1]
        opponent_username = sys.argv[2]
        
        print(f"Inicializando Agente: {bot_username}")
        print(f"Alvo: {opponent_username}")
        print("Conectando ao servidor local...")

    except Exception as e:
        print(f"Erro ao ler argumentos: {e}")
        return

    # 2. Configurações de Conexão (Localhost)
    account_config = AccountConfiguration(bot_username, None) # Sem senha
    server_config = ServerConfiguration(
        "ws://localhost:8000/showdown/websocket",
        "https://play.pokemonshowdown.com/action.php?"
    )

    # 3. Criar o Jogador
    player = MaxDamagePlayer(
        account_configuration=account_config,
        server_configuration=server_config,
        battle_format="gen9nationaldexubers", # Formato que aceita nosso time
        team=TEAM_RAYQUAZA,
        log_level=30, # Warning (para não poluir o log com info de debug da lib)
    )

    # 4. Enviar Desafio
    print(f"Enviando desafio para '{opponent_username}'...")
    
    # O script vai "pausar" aqui até a batalha terminar
    await player.send_challenges(opponent_username, n_challenges=1)
    
    print("Batalha encerrada pelo Agente.")

if __name__ == "__main__":
    # Windows Selector Event Loop Policy fix (comum para Python 3.8+ no Windows)
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
    asyncio.run(main())