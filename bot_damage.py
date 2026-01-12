import sys
import asyncio
import random
from poke_env import AccountConfiguration, ServerConfiguration
from poke_env.player import Player
from poke_env.data import GenData # <--- Import necessário para a correção

# --- CONFIGURAÇÃO DO TIME (National Dex Ubers) ---
# Time Corrigido: Formas base para evitar rejeição do servidor
TEAM_RAYQUAZA = """
reshiram @ Choice Specs
Ability: 
Tera Type: Fire
EVs: 252 HP / 252 SpA / 4 SpD
Modest Nature
- Blue Flare
- Draco Meteor
- Earth Power
- Shadow Ball

ursaluna @ Flame Orb
Ability: 
Tera Type: Normal
EVs: 248 HP / 252 Atk / 8 SpD
Brave Nature
- Facade
- Headlong Rush
- Fire Punch
- Substitute

sinistcha @ Heavy-Duty Boots
Ability: Heatproof
Tera Type: Poison
EVs: 252 HP / 252 Def / 4 SpD
Bold Nature
- Calm Mind
- Matcha Gotcha
- Shadow Ball
- Strength Sap

mewtwo @ Choice Specs
Ability: 
Tera Type: Fire
EVs: 252 SpA / 4 SpD / 252 Spe
Timid Nature
- Psystrike
- Ice Beam
- Flamethrower
- Grass Knot

iron-leaves @ Life Orb
Ability: 
Tera Type: Grass
EVs: 252 Atk / 4 SpD / 252 Spe
Jolly Nature
- Swords Dance
- Leaf Blade
- Psyblade
- Wild Charge

dialga @ Choice Scarf
Ability: 
Tera Type: Dragon
EVs: 252 SpA / 4 SpD / 252 Spe
Modest Nature
- Draco Meteor
- Fire Blast
- Dragon Pulse
- Thunder
"""

# --- LÓGICA DO AGENTE (Max Damage Inteligente) ---
class MaxDamagePlayer(Player):
    def choose_move(self, battle):
        print(f"\n--- Turno {battle.turn} ---")
        
        # Se houver golpes disponíveis
        if battle.available_moves:
            best_move = None
            max_damage = -1
            
            # Informações do Oponente para cálculo de fraqueza
            opponent = battle.opponent_active_pokemon
            
            # Carrega a tabela de tipos da Geração 9 (Necessário na versão nova do poke-env)
            type_chart = GenData.from_gen(9).type_chart

            for move in battle.available_moves:
                # 1. Base Power inicial
                damage = move.base_power
                
                # Se for golpe de status (dano 0), ignora na busca por dano
                if damage == 0:
                    continue

                # 2. STAB (Same Type Attack Bonus - x1.5)
                if move.type in battle.active_pokemon.types:
                    damage *= 1.5

                # 3. Efetividade de Tipo (Vantagem/Desvantagem)
                if opponent:
                    # CORREÇÃO: Passamos o type_chart obrigatório aqui
                    effectiveness = move.type.damage_multiplier(
                        opponent.type_1, 
                        opponent.type_2,
                        type_chart=type_chart
                    )
                    damage *= effectiveness
                
                # Atualiza o melhor movimento se esse der mais dano
                if damage > max_damage:
                    max_damage = damage
                    best_move = move

            # Se não encontrou nenhum golpe de dano (só tem status), pega o de maior base power bruto ou aleatório
            if not best_move:
                best_move = max(battle.available_moves, key=lambda m: m.base_power)
                print(f"Decisão: Nenhum golpe de dano alto. Usando fallback: {best_move.id}")
            else:
                print(f"Decisão: {best_move.id} (Dano Estimado Score: {max_damage})")

            # Mecânicas Especiais (Terastallize, Mega)
            # Ultra Burst foi removido pois a propriedade não existe mais na API direta
            if battle.can_tera:
                print(">> Ativando Terastallize!")
                return self.create_order(best_move, terastallize=True)
            if battle.can_mega_evolve:
                print(">> Ativando Mega Evolução!")
                return self.create_order(best_move, mega=True)
            if battle.can_z_move and battle.active_pokemon.item:
                # Lógica simples para Z-Move se disponível
                print(">> Ativando Z-Move!")
                return self.create_order(best_move, z_move=True)

            return self.create_order(best_move)
        
        # Se precisar trocar (Pokémon desmaiou)
        else:
            print("Agente: Pokémon desmaiou ou troca forçada.")
            # Escolhe o Pokémon com maior HP atual para entrar
            available_switches = battle.available_switches
            if available_switches:
                best_switch = max(available_switches, key=lambda p: p.current_hp_fraction)
                print(f"Trocando para: {best_switch.species}")
                return self.create_order(best_switch)
            
            return self.choose_random_move(battle)

# --- FUNÇÃO PRINCIPAL ---
async def main():
    # 1. Recuperar argumentos do Streamlit
    try:
        if len(sys.argv) < 3:
            # Fallback para teste manual no terminal
            bot_username = "BotMaxDamage"
            opponent_username = "TesteUnitario"
        else:
            bot_username = sys.argv[1]
            opponent_username = sys.argv[2]
        
        print(f"Inicializando Agente: {bot_username}")
        print(f"Desafiando: {opponent_username}")

    except Exception as e:
        print(f"Erro ao ler argumentos: {e}")
        return

    # 2. Configurações
    account_config = AccountConfiguration(bot_username, None)
    server_config = ServerConfiguration(
        "ws://localhost:8000/showdown/websocket",
        "https://play.pokemonshowdown.com/action.php?"
    )

    # 3. Criar Jogador
    player = MaxDamagePlayer(
        account_configuration=account_config,
        server_configuration=server_config,
        battle_format="gen9nationaldexubers",
        team=TEAM_RAYQUAZA,
        log_level=30,
    )

    # 4. Enviar Desafio
    await player.send_challenges(opponent_username, n_challenges=1)
    print("Batalha finalizada.")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())