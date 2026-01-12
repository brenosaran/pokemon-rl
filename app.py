import streamlit as st
import subprocess
import sys
import uuid
import time
import os

# Configuração da página
st.set_page_config(layout="wide", page_title="PokeAI Controller", page_icon="🤖")

st.title("🤖 PokeAI: Controlador de Agentes")
st.markdown("### Orquestração de Bots de Batalha (Poke-Env)")

# --- LAYOUT EM COLUNAS ---
col_config, col_logs = st.columns([1, 2])

with col_config:
    st.header("⚙️ Configuração")
    
    st.info("Status do Servidor: 🟢 Online (Localhost)")
    
    opponent_name = st.text_input("Oponente (Seu Login):", value="TesteUnitario")
    
    st.markdown("---")
    st.write("### Ações")
    
    # Botão para abrir o jogo em NOVA ABA (Resolve o problema do Iframe)
    st.link_button("📺 Abrir Visualizador (Showdown)", "http://localhost:8000", type="secondary")
    
    if st.button("🚀 Iniciar Bot (Max Damage)", type="primary"):
        if not opponent_name:
            st.error("Defina o nome do oponente!")
        else:
            bot_name = f"Bot_{str(uuid.uuid4())[:4]}"
            st.toast(f"Iniciando {bot_name} contra {opponent_name}...")
            
            # Executa o bot e captura o output para mostrar na tela
            # O 'creationflags' esconde a janela preta do terminal no Windows
            try:
                # Nota: Usamos subprocess.run aqui para simplificar a captura de log para o exemplo
                # Em produção, usaríamos filas ou arquivos de log para streaming real
                process = subprocess.Popen(
                    [sys.executable, "bot.py", bot_name, opponent_name],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, # Joga erros no mesmo canal
                    text=True,
                    encoding='utf-8' # Garante acentos
                )
                
                # Guarda o PID na sessão para saber que está rodando (opcional)
                st.session_state['bot_pid'] = process.pid
                st.session_state['bot_process'] = process
                
                st.success("Bot enviado para a arena!")
                
            except Exception as e:
                st.error(f"Erro ao lançar processo: {e}")

with col_logs:
    st.header("📜 Logs de Decisão (Data Stream)")
    
    log_placeholder = st.empty()
    logs = []
    
    # Se tiver um processo rodando na sessão, vamos ler o que ele fala
    if 'bot_process' in st.session_state:
        process = st.session_state['bot_process']
        
        # Loop simples para ler logs enquanto o bot roda
        # (Isso trava a interface até o bot acabar, ideal para demos rápidas)
        while True:
            line = process.stdout.readline()
            if not line and process.poll() is not None:
                break
            if line:
                logs.append(line.strip())
                # Mostra apenas as últimas 15 linhas para não poluir
                log_text = "\n".join(logs[-15:])
                log_placeholder.code(log_text, language="text")
                
        st.success("Batalha finalizada (Processo Encerrado).")
        del st.session_state['bot_process']
    else:
        st.info("Aguardando execução do bot para exibir telemetria...")