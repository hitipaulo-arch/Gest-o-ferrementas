# 🔧 Gerenciador de Ferramentas

Sistema web desenvolvido em Flask para gerenciar ferramentas com integração ao Google Sheets.

## 📋 Funcionalidades

- ✅ Listagem de ferramentas
- ✅ Adicionar novas ferramentas
- ✅ Editar ferramentas existentes
- ✅ Excluir ferramentas
- ✅ Busca por nome, código, tipo ou localização
- ✅ Controle de status (Disponível, Em Uso, Manutenção)
- ✅ Estatísticas em tempo real
- ✅ Interface responsiva e moderna
- ✅ Integração com Google Sheets

## 🚀 Como Configurar

### 1. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 2. Configurar Google Sheets API

1. Acesse o [Google Cloud Console](https://console.cloud.google.com/)
2. Crie um novo projeto ou selecione um existente
3. Ative a API do Google Sheets
4. Crie credenciais (Service Account)
5. Baixe o arquivo JSON de credenciais
6. Renomeie para `credentials.json` e coloque na pasta raiz do projeto
7. Compartilhe sua planilha do Google Sheets com o email da service account

### 3. Configurar a Planilha

Crie uma planilha no Google Sheets com a seguinte estrutura (primeira linha):

| ID | Nome | Código | Tipo | Localização | Status | Observações | Data Cadastro |
|----|------|--------|------|-------------|--------|-------------|---------------|

### 4. Configurar o app.py

Edite o arquivo `app.py` e configure:

```python
SPREADSHEET_ID = 'SEU_ID_DA_PLANILHA_AQUI'  # ID da sua planilha do Google Sheets
WORKSHEET_NAME = 'Ferramentas'  # Nome da aba
app.secret_key = 'sua-chave-secreta-aqui'  # Mude em produção
```

**Como encontrar o ID da planilha:**
- URL da planilha: `https://docs.google.com/spreadsheets/d/1AbC123XyZ.../edit`
- O ID é: `1AbC123XyZ...`

### 5. Executar a Aplicação

```bash
python app.py
```

Acesse: `http://localhost:5000`

## 📁 Estrutura do Projeto

```
Gerenciador-Ferramentas/
├── app.py                      # Aplicação Flask principal
├── credentials.json            # Credenciais do Google (não versionar!)
├── requirements.txt            # Dependências Python
├── README.md                   # Este arquivo
└── templates/
    ├── _base.html             # Template base
    ├── index.html             # Página de listagem
    └── form_ferramenta.html   # Formulário de adicionar/editar
```

## 🎨 Tecnologias Utilizadas

- **Flask** - Framework web Python
- **Google Sheets API** - Armazenamento de dados
- **gspread** - Biblioteca Python para Google Sheets
- **HTML5/CSS3** - Interface moderna e responsiva
- **JavaScript** - Interatividade no frontend

## 🔒 Segurança

- ⚠️ Nunca compartilhe o arquivo `credentials.json`
- ⚠️ Adicione `credentials.json` ao `.gitignore`
- ⚠️ Mude a `secret_key` em produção
- ⚠️ Use HTTPS em produção

## 📝 Tipos de Ferramentas Suportados

- ⚡ Elétrica
- 🔧 Manual
- 📏 Medição
- ✂️ Corte
- 💨 Pneumática
- 💧 Hidráulica
- 📦 Outro

## 🎯 Status das Ferramentas

- ✓ **Disponível** - Ferramenta livre para uso
- ⚠ **Em Uso** - Ferramenta em utilização
- 🔧 **Manutenção** - Ferramenta em reparo

## 📱 Interface Responsiva

O sistema funciona perfeitamente em:
- 💻 Desktop
- 📱 Tablet
- 📱 Smartphone

## 🐛 Solução de Problemas

### Erro ao conectar com Google Sheets
- Verifique se o arquivo `credentials.json` está na pasta raiz
- Confirme se a planilha foi compartilhada com o email da service account
- Verifique se a API do Google Sheets está ativada

### Ferramenta não aparece na lista
- Verifique se o `SPREADSHEET_ID` está correto
- Confirme se o nome da aba (`WORKSHEET_NAME`) está correto
- Verifique se há dados na planilha

## 📄 Licença

Este projeto é livre para uso pessoal e comercial.

## 👨‍💻 Desenvolvedor

Desenvolvido com ❤️ usando Flask + Google Sheets

---

**Data de criação:** Novembro 2025
