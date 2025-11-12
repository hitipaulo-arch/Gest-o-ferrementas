import datetime
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, abort, flash
import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
import os
import time

# --- 1. CONFIGURAÇÃO INICIAL (Google Sheets & Flask) ---

SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive.file'
]

# --- LÓGICA DE CREDENCIAIS ---
try:
    CREDS_FILE = Path(__file__).parent / 'credentials.json'
    creds = Credentials.from_service_account_file(CREDS_FILE, scopes=SCOPES)
    print("Credenciais carregadas com sucesso.")
except FileNotFoundError:
    print("ERRO: Ficheiro 'credentials.json' não encontrado.")
    exit()
except Exception as e:
    print(f"ERRO CRÍTICO AO CARREGAR CREDENCIAIS: {e}")
    exit()
# --- FIM DA LÓGICA DE CREDENCIAIS ---

client = gspread.authorize(creds)

# --- INFORMAÇÕES DA SUA PLANILHA ---
SHEET_ID = '1MI8grJylWcn7N2mfm4QCuXEqqKd6EV3C353WTpZ_w3g'
SHEET_TAB_NAME = 'Cadastro Novo'
# --- FIM ---

try:
    spreadsheet = client.open_by_key(SHEET_ID)
    sheet = spreadsheet.worksheet(SHEET_TAB_NAME)
    print(f"Conectado com sucesso à planilha '{SHEET_TAB_NAME}'!")
except Exception as e:
    print(f"Erro ao conectar na planilha (verifique permissões de partilha e nome da aba): {e}")
    exit()

app = Flask(__name__)

# --- CHAVE SECRETA ---
app.secret_key = 'uma-chave-secreta-muito-dificil-de-adivinhar'

# --- Define os cabeçalhos (10 colunas) ---
HEADERS = [
    'ID', 'Cód. MTC', 'Marca', 'Categoria', 'Modelo', 'Número de série',
    'Quantidade', 'Patrimônio (Ativo)', 'Responsável', 'Departamento'
]

# --- CONTROLE DE CACHE DE DESEMPENHO ---
_cache = {}
_cache_expiry_seconds = 120  # Cache válido por 120 segundos (2 minutos)

def clear_cache():
    """Limpa o cache, forçando a próxima leitura a ir ao Google Sheets."""
    print("LIMPANDO O CACHE...")
    _cache.clear()

# --- FUNÇÃO HELPER COM CACHE ---
def get_all_data_as_dicts():
    """
    Busca todos os dados e converte para dicionário.
    - Ignora linhas que não tenham um ID válido na Coluna A.
    """
    global _cache
    current_time = time.time()
    
    if 'data' in _cache and (current_time - _cache.get('timestamp', 0) < _cache_expiry_seconds):
        print("Lendo dados do CACHE.")
        return _cache['data'][0], _cache['data'][1] # Retorna (final_data, headers)

    print("Lendo dados do GOOGLE SHEETS (cache expirou ou vazio).")
    try:
        all_values = sheet.get_all_values()
        if not all_values or len(all_values) < 2:
            print("Planilha está vazia ou contém apenas cabeçalhos.")
            return [], [] 
            
        headers_from_sheet = all_values[0]
        data_rows = all_values[1:]
        
        if headers_from_sheet != HEADERS:
             print("===================================================================")
             print("ALERTA: Os cabeçalhos na Planilha não batem 100% com os do app.py.")
             print("Cabeçalhos da Planilha:", headers_from_sheet)
             print("Cabeçalhos esperados (app.py):", HEADERS)
             print("VERIFIQUE SE SUA PLANILHA TEM AS 10 COLUNAS EXATAS.")
             print("===================================================================")
        
        final_data = []
        for i, row in enumerate(data_rows):
            physical_row_num = i + 2 

            if not any(row):
                continue # Pula linhas totalmente em branco
            
            row_data_map = dict(zip(headers_from_sheet, row + [''] * (len(headers_from_sheet) - len(row))))
            
            id_value = str(row_data_map.get('ID', '')).strip()
            if not id_value:
                print(f"ALERTA: Ignorando linha {physical_row_num}. A Coluna A (ID) está vazia.")
                continue 
            
            final_data.append(row_data_map)
        
        _cache['data'] = (final_data, headers_from_sheet)
        _cache['timestamp'] = current_time
            
        return final_data, headers_from_sheet
        
    except Exception as e:
        print(f"Erro dentro do get_all_data_as_dicts: {e}")
        return [], []

# --- FUNÇÃO HELPER PARA BUSCAR ID ---
def find_physical_row_by_id(id_to_find):
    """
    Encontra o número da linha física (ex: 5) para um ID (ex: 2).
    Retorna o número da linha ou None se não encontrar.
    """
    print(f"Procurando pela linha do ID: {id_to_find}")
    try:
        all_ids = sheet.col_values(1) 
        physical_row = all_ids.index(str(id_to_find)) + 1
        return physical_row
    except ValueError:
        print(f"ID {id_to_find} não encontrado na Coluna A.")
        return None
    except Exception as e:
        print(f"Erro ao buscar ID: {e}")
        return None

# --- (MODIFICADO) 2. ROTA PRINCIPAL (Listar e Buscar Ferramentas) ---
@app.route('/')
def index():
    """Exibe a página inicial com a lista de ferramentas."""
    try:
        all_data, _ = get_all_data_as_dicts() 
        if not all_data:
            return render_template('index.html', ferramentas=[], query="")
        
        query = request.args.get('q', '').lower().strip()
        if query:
            filtered_data = []
            for row in all_data:
                # --- AQUI ESTÁ A CORREÇÃO ---
                # Mudamos de '== query' (correspondência exata)
                # para 'query in ...' (verificar se CONTÉM)
                if any(query in str(value).lower().strip() for value in row.values()):
                    filtered_data.append(row)
            ferramentas = filtered_data
        else:
            ferramentas = all_data
            
        return render_template('index.html', ferramentas=ferramentas, query=query)
        
    except Exception as e:
        print(f"Erro ao carregar index: {e}")
        return f"<h1>Erro ao carregar dados da planilha.</h1><p>Erro: {e}</p>"

# --- 3. ROTAS DE FORMULÁRIO (Adicionar e Editar) ---

@app.route('/nova_ferramenta')
def nova_ferramenta():
    """Exibe o formulário para adicionar uma nova ferramenta."""
    return render_template(
        'form_ferramenta.html',
        title="Cadastrar Nova Ferramenta",
        tool={} 
    )

@app.route('/editar/<int:row_id>')
def editar_ferramenta(row_id):
    """Exibe o formulário preenchido para editar uma ferramenta."""
    try:
        physical_row = find_physical_row_by_id(row_id)
        
        if not physical_row:
            flash(f"Erro: Ferramenta com ID {row_id} não encontrada.", "error")
            return redirect(url_for('index'))
        
        row_values = sheet.row_values(physical_row)
        headers_from_sheet = sheet.row_values(1)
        tool_data = dict(zip(headers_from_sheet, row_values))
        
        return render_template(
            'form_ferramenta.html',
            title="Editar Ferramenta",
            tool=tool_data 
        )
    except Exception as e:
        print(f"Erro ao buscar ferramenta para edição: {e}")
        flash(f"Erro ao carregar ferramenta: {e}", "error")
        return redirect(url_for('index'))


# --- 4. ROTA DE SALVAMENTO ---
@app.route('/salvar', methods=['POST'])
def salvar_ferramenta():
    """Recebe os dados do formulário e CRIA ou ATUALIZA na planilha."""
    
    try:
        # Pega o ID (hidden) para saber se é EDIÇÃO
        row_id_str = request.form.get('id', '') 
        
        # --- Lista de 10 colunas, na ordem da planilha ---
        nova_linha_dados = [
            "", # Coluna A: ID (Será preenchido abaixo)
            request.form.get('cod_mtc', ''),    # Coluna B: Cód. MTC
            request.form.get('marca', ''),      # Coluna C: Marca
            request.form.get('categoria', ''),  # Coluna D: Categoria
            request.form.get('modelo', ''),     # Coluna E: Modelo
            request.form.get('numero_serie', ''), # Coluna F: Número de série
            request.form.get('quantidade', ''), # Coluna G: Quantidade
            request.form.get('patrimonio', ''), # Coluna H: Patrimônio (Ativo)
            request.form.get('responsavel', ''),# Coluna I: Responsável
            request.form.get('departamento', '')# Coluna J: Departamento
        ]

        if row_id_str:
            # --- LÓGICA DE ATUALIZAÇÃO (UPDATE) ---
            row_id = int(row_id_str)
            
            nova_linha_dados[0] = row_id_str 
            
            physical_row = find_physical_row_by_id(row_id)
            
            if not physical_row:
                flash(f"Erro: ID {row_id} não encontrado para atualizar.", "error")
                return redirect(url_for('index'))
            
            sheet.update(f'A{physical_row}:J{physical_row}', [nova_linha_dados])
            print(f"Ferramenta ID {row_id} (Linha {physical_row}) atualizada.")
            
            flash(f"Ferramenta ID {row_id} ({request.form.get('modelo', '')}) atualizada com sucesso!", "success")
            
        else:
            # --- LÓGICA DE CRIAÇÃO (CREATE) - ID AUTOMÁTICO ---
            try:
                all_ids_str = sheet.col_values(1)[1:] 
                all_ids_int = [int(id_str) for id_str in all_ids_str if id_str.isdigit()]
                max_id = max(all_ids_int) if all_ids_int else 0
                novo_id = max_id + 1
            except Exception as e:
                print(f"Erro CRÍTICO ao gerar novo ID: {e}")
                flash(f"Erro CRÍTICO ao gerar novo ID: {e}", "error")
                return redirect(url_for('index'))

            nova_linha_dados[0] = novo_id

            sheet.append_row(nova_linha_dados, value_input_option='USER_ENTERED')
            print(f"Nova ferramenta ID {novo_id} criada.")
            flash(f"Nova ferramenta ID {novo_id} ({request.form.get('modelo', '')}) criada com sucesso!", "success")
        
        clear_cache()
        return redirect(url_for('index'))
        
    except Exception as e:
        print(f"Erro ao salvar dados: {e}")
        flash(f"Erro ao salvar dados: {e}", "error")
        return redirect(url_for('index'))

# --- 5. ROTA DE RESUMO (Agrupar por Modelo) ---
@app.route('/resumo')
def resumo():
    """Exibe uma página com ferramentas agrupadas por modelo."""
    try:
        all_data, headers = get_all_data_as_dicts() 
        if not all_data:
            return render_template('resumo.html', summary=[])
        
        if 'Modelo' not in headers:
            print("Erro: A coluna 'Modelo' não foi encontrada nos cabeçalhos da planilha.")
            return "<h1>Erro: Coluna 'Modelo' não encontrada na planilha.</h1>"
            
        df = pd.DataFrame(all_data)
        df['Modelo'] = df['Modelo'].fillna('Sem Modelo')
        grouped = df.groupby('Modelo')
        
        summary_list = []
        for name, group in grouped:
            summary_list.append({
                "Modelo": name,
                "Quantidade": len(group),
                "Itens": group.to_dict('records') 
            })
            
        return render_template('resumo.html', summary=summary_list)
        
    except Exception as e:
        print(f"Erro ao carregar resumo: {e}")
        return f"<h1>Erro ao carregar o resumo.</h1><p>Erro: {e}</p>"


# --- Ponto de Entrada Principal ---
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)