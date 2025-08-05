import streamlit as st
from chatbot import (
    identificar_intencao_e_entidades,
    conectar_bd,
    criar_tabela_vendas,
    inserir_dados_vendas,
    base_dados_ficticia,
    buscar_vendas_por_produto_db,
    buscar_vendas_por_regiao_db,
    buscar_vendas_totais_db,
    buscar_vendas_produto_regiao_db
)

# 
st.set_page_config(page_title="Chatbot", page_icon="💬")

# Exibir imagem
st.image(r"C:\Users\wende\Projetos dev\chatbot_vendas\assistente-de-robo.png", width=50)
st.title("Como posso te ajudar?")

# Conecta ao bd
conn = conectar_bd()

if conn:
    criar_tabela_vendas(conn)
    inserir_dados_vendas(conn, base_dados_ficticia)

    pergunta = st.text_input("Digite sua pergunta sobre vendas:")

    if pergunta:
        intencao, entidades = identificar_intencao_e_entidades(pergunta)

        if intencao == "vendas_por_produto" and "produto" in entidades:
            resposta = buscar_vendas_por_produto_db(conn, entidades["produto"])
        elif intencao == "vendas_por_regiao" and "regiao" in entidades:
            resposta = buscar_vendas_por_regiao_db(conn, entidades["regiao"])
        elif intencao == "vendas_produto_regiao" and "produto" in entidades and "regiao" in entidades:
            resposta = buscar_vendas_produto_regiao_db(conn, entidades["produto"], entidades["regiao"])
        elif intencao == "vendas_totais":
            resposta = buscar_vendas_totais_db(conn)
        else:
            resposta = "Não entendi sua pergunta. Tente algo como: 'vendas do celular x', ou 'vendas no sul'."

        st.markdown(f"**Resposta do chatbot:**\n\n{resposta}")
else:
    st.error("❌ Não foi possível conectar ao banco de dados.")
