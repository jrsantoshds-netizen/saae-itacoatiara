# SAAE - Sistema de Gestão (Streamlit)

## Requisitos
- Python 3.8+
- pip

## Instalação

### 1. Criar e ativar ambiente virtual
```bash
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
# ou
.venv\Scripts\activate  # Windows
```

### 2. Instalar dependências
```bash
pip install -r requirements_streamlit.txt
```

### 3. Configurar variáveis de ambiente (Opcional)
Copie o arquivo `.env.example` para `.env` e preencha as credenciais de email:
```bash
cp .env.example .env
```

Edite `.env` com suas credenciais:
```
SENDER_EMAIL=seu_email@gmail.com
SENDER_PASSWORD=sua_app_password
```

**Nota**: Para Gmail, use uma [Senha de Aplicativo](https://myaccount.google.com/apppasswords)

## Executar a Aplicação

### Localmente
```bash
streamlit run app_streamlit.py
```
Acesse: `http://localhost:8501`

### Na Rede
```bash
streamlit run app_streamlit.py --server.address 0.0.0.0 --server.port 8501
```

Acesse de outro computador: `http://IP_DO_SERVIDOR:8501`

Para ver o IP do seu computador:
- **macOS/Linux**: `ifconfig | grep "inet "`
- **Windows**: `ipconfig`

## Usuários Padrão

A aplicação cria um banco de dados SQLite (`db.sqlite3`) na primeira execução.

Para criar um usuário de teste:
1. Clique em "Cadastrar"
2. Preencha os dados
3. Defina uma senha com pelo menos 8 caracteres
4. Faça login

## Estrutura do Projeto

```
├── app_streamlit.py          # Aplicação principal Streamlit
├── db.sqlite3                # Banco de dados (criado automaticamente)
├── requirements_streamlit.txt # Dependências Python
├── .env.example              # Arquivo de exemplo de configuração
├── images/                   # Imagens (logo, etc)
└── ...
```

## Funcionalidades

- ✅ Autenticação de usuários
- ✅ Recuperação de senha por email
- ✅ Dashboard
- ✅ Cadastro de produtos
- ✅ Controle de estoque
- ✅ Gestão de recibos

## Troubleshooting

### Erro: "Imagem não encontrada"
A aplicação funcionará sem a imagem de fundo. Para adicioná-la:
1. Crie uma pasta `images/` na raiz do projeto
2. Coloque a imagem `saae-1-150x1501.png` dentro

### Erro: "Banco de dados não encontrado"
A aplicação criará o banco automaticamente na primeira execução.

### Erro ao enviar email
Verifique se:
1. As variáveis `SENDER_EMAIL` e `SENDER_PASSWORD` estão configuradas
2. Você está usando uma "Senha de Aplicativo" (não a senha normal do Gmail)
3. A connexão com a internet está funcionando
