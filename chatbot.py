import psycopg2
from psycopg2 import Error
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import RSLPStemmer
import os # Importar o módulo os para variáveis de ambiente

# --- 1. Configurações do Banco de Dados
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "postgres")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "121981@Fla") # Sua senha do Docker
DB_PORT = os.getenv("DB_PORT", "5432")

# Base de dados
base_dados_ficticia = [
    {"Produto": "Celular X", "Regiao": "Sudeste", "Vendas": 15000, "Data": "2024-01-15"},
    {"Produto": "Notebook Pro", "Regiao": "Sul", "Vendas": 22000, "Data": "2024-01-20"},
    {"Produto": "Tablet Lite", "Regiao": "Nordeste", "Vendas": 8000, "Data": "2024-01-22"},
    {"Produto": "Celular X", "Regiao": "Sudeste", "Vendas": 18000, "Data": "2024-02-10"},
    {"Produto": "Notebook Pro", "Regiao": "Sudeste", "Vendas": 25000, "Data": "2024-02-15"},
    {"Produto": "Fone Bluetooth", "Regiao": "Centro-Oeste", "Vendas": 5000, "Data": "2024-02-18"},
    {"Produto": "Celular X", "Regiao": "Sul", "Vendas": 10000, "Data": "2024-03-01"},
    {"Produto": "Tablet Lite", "Regiao": "Sudeste", "Vendas": 9500, "Data": "2024-03-05"},
    {"Produto": "Fone Bluetooth", "Regiao": "Sudeste", "Vendas": 6000, "Data": "2024-03-10"},
    {"Produto": "Celular Xiaomi", "Regiao": "Sudeste", "Vendas": 7500, "Data": "2024-03-24"},
]

# --- 3. Ferramentas NLTK (inicialização) ---
stemmer = RSLPStemmer()
stop_words_pt = set(stopwords.words('portuguese'))

# reconhecimento dos produtos
PRODUTOS_CONHECIDOS = ["celular x", "notebook pro", "tablet lite", "fone bluetooth", "celular xiaomi"]
REGIOES_CONHECIDAS = ["sudeste", "sul", "nordeste", "centro-oeste", "norte"]


# --- 4. Funções de Conexão e Manipulação do Banco de Dados ---
def conectar_bd():
    """
    Tenta estabelecer uma conexão com o banco de dados PostgreSQL.
    Retorna o objeto de conexão se for bem-sucedido, caso contrário, retorna None.
    """
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT
        )
        return conn
    except Error as e:
        # Manter este print para caso a conexão falhe, é importante para depuração.
        print(f"Erro ao conectar ao banco de dados: {e}")
        return None

def criar_tabela_vendas(conn):
    """
    Cria a tabela 'vendas_bi' no banco de dados se ela ainda não existir.
    """
    cursor = None
    try:
        cursor = conn.cursor()
        create_table_query = """
        CREATE TABLE IF NOT EXISTS vendas_bi (
            id SERIAL PRIMARY KEY,
            produto VARCHAR(100) NOT NULL,
            regiao VARCHAR(50) NOT NULL,
            vendas INTEGER NOT NULL,
            data DATE NOT NULL
        );
        """
        cursor.execute(create_table_query)
        conn.commit()
    except Error as e:
        print(f"Erro ao criar a tabela: {e}") # Manter para depuração
    finally:
        if cursor:
            cursor.close()

def inserir_dados_vendas(conn, dados):
    """
    Insere dados na tabela 'vendas_bi' se a tabela estiver vazia.
    """
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM vendas_bi;")
        if cursor.fetchone()[0] == 0:
            insert_query = """
            INSERT INTO vendas_bi (produto, regiao, vendas, data)
            VALUES (%s, %s, %s, %s);
            """
            for registro in dados:
                cursor.execute(insert_query, (
                    registro["Produto"],
                    registro["Regiao"],
                    registro["Vendas"],
                    registro["Data"]
                ))
            conn.commit()
        else:
            pass # Dados já existem, não faz nada.
    except Error as e:
        print(f"Erro ao inserir dados: {e}") # Manter para depuração
        conn.rollback()
    finally:
        if cursor:
            cursor.close()

def buscar_vendas_totais_db(conn):
    """
    Busca o total geral de vendas no banco de dados.
    """
    cursor = None
    try:
        cursor = conn.cursor()
        query = "SELECT SUM(vendas) FROM vendas_bi;"
        cursor.execute(query)
        total = cursor.fetchone()[0] # Pega o primeiro (e único) resultado
        
        if total is not None:
            return f"\nO total geral de vendas é: R$ {total:,.2f}"
        else:
            return "\nNenhum dado de vendas encontrado."
    except Error as e:
        return f"Erro ao buscar vendas totais: {e}"
    finally:
        if cursor:
            cursor.close()

def buscar_vendas_por_produto_db(conn, produto):
    """
    Busca o total de vendas para um produto específico no banco de dados.
    """
    cursor = None
    try:
        cursor = conn.cursor()
        # Usar LIKE e % para busca flexível, e LOWER para case-insensitivity
        query = "SELECT SUM(vendas) FROM vendas_bi WHERE LOWER(produto) LIKE %s;"
        cursor.execute(query, (f"%{produto.lower()}%",))
        total = cursor.fetchone()[0]

        if total is not None:
            return f"\nAs vendas para '{produto}' foram de: R$ {total:,.2f}"
        else:
            return f"\nNão foram encontradas vendas para o produto '{produto}'."
    except Error as e:
        return f"Erro ao buscar vendas por produto: {e}"
    finally:
        if cursor:
            cursor.close()

def buscar_vendas_por_regiao_db(conn, regiao):
    """
    Busca o total de vendas para uma região específica no banco de dados.
    """
    cursor = None
    try:
        cursor = conn.cursor()
        # Usar LIKE e % para busca flexível, e LOWER para case-insensitivity
        query = "SELECT SUM(vendas) FROM vendas_bi WHERE LOWER(regiao) LIKE %s;"
        cursor.execute(query, (f"%{regiao.lower()}%",))
        total = cursor.fetchone()[0]

        if total is not None:
            return f"\nAs vendas na região '{regiao}' foram de: R$ {total:,.2f}"
        else:
            return f"\nNão foram encontradas vendas para a região '{regiao}'."
    except Error as e:
        return f"Erro ao buscar vendas por região: {e}"
    finally:
        if cursor:
            cursor.close()

def buscar_vendas_produto_regiao_db(conn, produto, regiao):
    """
    Busca o total de vendas para um produto específico em uma região específica.
    """
    cursor = None
    try:
        cursor = conn.cursor()
        # Usar LIKE e % para busca flexível, e LOWER para case-insensitivity
        query = """
        SELECT SUM(vendas) FROM vendas_bi
        WHERE LOWER(produto) LIKE %s AND LOWER(regiao) LIKE %s;
        """
        cursor.execute(query, (f"%{produto.lower()}%", f"%{regiao.lower()}%"))
        total = cursor.fetchone()[0]

        if total is not None:
            return f"\nAs vendas de '{produto}' na região '{regiao}' foram de: R$ {total:,.2f}"
        else:
            return f"\nNão foram encontradas vendas para '{produto}' na região '{regiao}'."
    except Error as e:
        return f"Erro ao buscar vendas por produto e região: {e}"
    finally:
        if cursor:
            cursor.close()

# --- 5. Funções de PLN (copiadas do seu teste) ---
def preprocessar_texto(texto):
    """
    Realiza o pré-processamento do texto: tokenização, remoção de stopwords e radicalização.
    """
    tokens = word_tokenize(texto.lower(), language='portuguese')
    tokens_sem_stopwords = [t for t in tokens if t not in stop_words_pt and t.isalpha()] # Adicionado .isalpha() para remover pontuação
    tokens_radicalizados = [stemmer.stem(t) for t in tokens_sem_stopwords]
    return tokens_radicalizados

def identificar_intencao_e_entidades(frase):
    """
    Identifica a intenção do usuário e extrai entidades (produto, região) da frase.
    """
    frase_original_lower = frase.lower()
    tokens_processados = preprocessar_texto(frase)
    
    intencao = "desconhecida"
    entidades = {}

    # 1. Identificar Intenção
    if "vend" in tokens_processados or "dado" in tokens_processados:
        if "produt" in tokens_processados or any(prod in frase_original_lower for prod in PRODUTOS_CONHECIDOS):
            intencao = "vendas_por_produto"
        elif "regi" in tokens_processados or any(reg in frase_original_lower for reg in REGIOES_CONHECIDAS):
            intencao = "vendas_por_regiao"
        else:
            intencao = "vendas_totais" # Se só fala "vendas" sem produto/região
    
    # Adicionar uma intenção mais genérica se não encontrar as específicas, mas ainda quiser dados
    if intencao == "desconhecida" and ("dado" in tokens_processados or "inform" in tokens_processados):
        intencao = "solicitacao_generica_dados"


    # 2. Extrair Entidades
    # Prioriza a correspondência exata ou a mais longa primeiro para produtos
    found_product = None
    for prod in sorted(PRODUTOS_CONHECIDOS, key=len, reverse=True):
        if prod in frase_original_lower:
            entidades["produto"] = prod
            found_product = prod
            break

    found_region = None
    for reg in sorted(REGIOES_CONHECIDAS, key=len, reverse=True):
        if reg in frase_original_lower:
            entidades["regiao"] = reg
            found_region = reg
            break

    # Ajusta a intenção se ambas as entidades estiverem presentes e a intenção principal for de vendas
    if intencao.startswith("vendas_") and "produto" in entidades and "regiao" in entidades:
        intencao = "vendas_produto_regiao"
    elif intencao == "vendas_totais" and "regiao" in entidades: # Se era vendas totais mas encontrou região
        intencao = "vendas_por_regiao"
    elif intencao == "vendas_totais" and "produto" in entidades: # Se era vendas totais mas encontrou produto
        intencao = "vendas_por_produto"

    return intencao, entidades

# --- 6. Lógica Principal do Chatbot ---
if __name__ == "__main__":
    conn = conectar_bd()
    if not conn:
        print("Não foi possível iniciar o chatbot sem conexão com o banco de dados.")
    else:
        criar_tabela_vendas(conn)
        inserir_dados_vendas(conn, base_dados_ficticia)

        print("\nOlá! Eu sou seu Chatbot de Vendas. Posso te ajudar com dados de vendas.")
        print("Experimente perguntar algo como 'Quanto vendeu o Celular X?' ou 'Vendas na Sudeste'.")
        print("Digite 'sair' para encerrar.")

        while True:
            pergunta_usuario = input("\nVocê: ")
            if pergunta_usuario.lower() == 'sair':
                print("Chatbot: Até mais! Obrigado por usar meus serviços.")
                break

            intencao, entidades = identificar_intencao_e_entidades(pergunta_usuario)
            
            resposta_chatbot = "Desculpe, não consegui entender sua solicitação. Por favor, tente novamente de outra forma."

            if intencao == "vendas_por_produto" and "produto" in entidades:
                resposta_chatbot = buscar_vendas_por_produto_db(conn, entidades['produto'])
            elif intencao == "vendas_por_regiao" and "regiao" in entidades:
                resposta_chatbot = buscar_vendas_por_regiao_db(conn, entidades['regiao'])
            elif intencao == "vendas_produto_regiao" and "produto" in entidades and "regiao" in entidades:
                resposta_chatbot = buscar_vendas_produto_regiao_db(conn, entidades['produto'], entidades['regiao'])
            elif intencao == "vendas_totais":
                resposta_chatbot = buscar_vendas_totais_db(conn)
            elif intencao == "desconhecida" or intencao == "solicitacao_generica_dados":
                # Poderíamos adicionar mais lógica aqui, como pedir mais informações ao usuário
                resposta_chatbot = "Desculpe, não entendi a intenção ou as entidades na sua pergunta. Você poderia ser mais específico(a) sobre o que busca? Ex: 'Vendas do [Produto]' ou 'Vendas na [Região]'."
            
            print(f"Chatbot: {resposta_chatbot}")

        conn.close()
