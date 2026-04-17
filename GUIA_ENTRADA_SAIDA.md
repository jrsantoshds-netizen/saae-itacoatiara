# 🔄 Entrada e Saída de Produtos - SAAE

## Funcionalidades Implementadas

A nova tela de **Entrada e Saída de Produtos** oferece um sistema completo para gerenciar movimentação de estoque com geração automática de recibos profissionais e relatórios de movimentação.

## 🎯 3 Abas Principais

### 1. ➕ **Registrar Movimentação**

Registra entradas e saídas de produtos com atualização automática do estoque.

**Campos Disponíveis:**
- 🔍 Produto (selectbox com todos os produtos cadastrados)
- 📥/📤 Tipo de Movimentação (Entrada ou Saída)
- 📦 Quantidade
- 👤 Responsável (preenchido automaticamente com seu usuário)
- 👥 Recebedor/Entregador
- 📝 Observação

**Funcionalidades:**
- ✅ Validação de quantidade (saída não pode ser maior que estoque)
- ✅ Cálculo automático do novo estoque
- ✅ Exibição do estoque atual e mínimo
- ✅ Aviso se estoque ficará abaixo do mínimo
- ✅ Geração automática de recibo após registro
- ✅ Atualização instantânea do banco de dados

**Como Usar:**
1. Selecione o produto
2. Escolha Entrada ou Saída
3. Informe a quantidade
4. Preencha os dados do responsável
5. Clique em "✅ Registrar"
6. Baixe o recibo automaticamente gerado

---

### 2. 📋 **Histórico de Movimentações**

Visualiza todas as movimentações realizadas com filtros avançados.

**Filtros Disponíveis:**
- Tipo de movimentação (Entrada, Saída ou Todas)
- Responsável
- Nome do produto

**Recursos:**
- 📊 Total de registros com filtro aplicado
- 📅 Tabela com data/hora de cada movimentação
- 🔍 Visualização detalhada de cada recibo
- 📥 Download do recibo em PDF

**Dados Exibidos:**
- Número do Recibo
- Data e Hora
- Tipo (Entrada/Saída)
- Produto
- Quantidade
- Estoque Anterior/Novo
- Responsável
- Recebedor

**Como Usar:**
1. Use os filtros para refinar a busca
2. Clique em um recibo da tabela para ver detalhes
3. Clique em "📥 Baixar Recibo" para obter o PDF

---

### 3. 📄 **Relatório de Movimentações**

Gera relatório profissional em PDF com todas as movimentações.

**Opções:**
- 📥 Incluir Entradas
- 📤 Incluir Saídas

**O que o Relatório Inclui:**
- ✅ Logo da SAAE Itacoatiara
- ✅ Cabeçalho profissional
- ✅ Data e hora de geração
- ✅ Tabela com todas as movimentações filtradas
- ✅ Estoque anterior e novo
- ✅ Responsáveis envolvidos
- ✅ Rodapé com informações da empresa

**Como Usar:**
1. Selecione quais tipos de movimentação incluir
2. Clique em "📥 Gerar PDF"
3. Clique em "⬇️ Baixar Relatório PDF"

---

## 📊 Banco de Dados

### Estrutura da Tabela `movimentacoes`

```sql
CREATE TABLE movimentacoes (
    id_mov INTEGER PRIMARY KEY AUTOINCREMENT,
    id_produto INTEGER NOT NULL,
    nome_produto TEXT NOT NULL,
    tipo_mov TEXT NOT NULL,          -- 'Entrada' ou 'Saída'
    quantidade INTEGER NOT NULL,
    observacao TEXT,
    usuario TEXT,                     -- Quem registrou
    recebedor TEXT,                   -- Quem recebeu
    estoque_anterior INTEGER,
    estoque_novo INTEGER,
    data_mov DATETIME,
    numero_recibo TEXT UNIQUE,        -- REC-YYYYMMDDHHMMSS
    FOREIGN KEY(id_produto) REFERENCES produtos(id_produto)
)
```

---

## 📄 Formato do Recibo

Cada recibo gerado em PDF inclui:

```
┌─────────────────────────────────┐
│      SAAE ITACOATIARA          │
│  RECIBO DE ENTRADA/SAÍDA       │
│                                │
│ Nº Recibo: REC-20260414190830  │
│ Data: 14/04/2026 às 19:08:30   │
├─────────────────────────────────┤
│ INFORMAÇÕES DO PRODUTO          │
│ Nome: [Produto]                │
│ ID: [ID]                       │
│ Quantidade: [Qty] [Tipo]       │
│ Estoque Anterior: [Qtd]        │
│ Estoque Novo: [Qtd]            │
├─────────────────────────────────┤
│ RESPONSÁVEIS                    │
│ Responsável: [Usuário]         │
│ Recebedor: [Nome]              │
├─────────────────────────────────┤
│ OBSERVAÇÃO                      │
│ [Texto]                         │
└─────────────────────────────────┘
```

---

## 🔒 Regras de Negócio

### Validações Implementadas

✅ **Entrada:**
- Quantidade deve ser maior que 0
- Registra automaticamente qualquer quantidade

✅ **Saída:**
- Quantidade não pode ser maior que estoque atual
- Sistema avisa antes de registrar
- Bloqueia saídas inválidas

✅ **Geral:**
- Responsável obrigatório
- Data/hora registrada automaticamente
- Estoque do produto atualizado automaticamente
- Número de recibo único

---

## 💡 Exemplos de Uso

### Exemplo 1: Entrada de Produto

```
Produto: Cloro em Pó
Tipo: Entrada
Quantidade: 50
Responsável: João Silva
Recebedor: Maria Santos
Observação: Recebida nota fiscal 12345

Resultado:
- Estoque anterior: 100
- Estoque novo: 150
- Recibo gerado: REC-20260414153045
```

### Exemplo 2: Saída de Produto

```
Produto: Cloro em Pó
Tipo: Saída
Quantidade: 30
Responsável: Pedro Costa
Recebedor: Departamento de Manutenção
Observação: Transferência para manutenção

Resultado:
- Estoque anterior: 150
- Estoque novo: 120
- Recibo gerado: REC-20260414160215
```

---

## 📊 Integração com Gestão de Produtos

A movimentação **atualiza automaticamente** o estoque do produto:

- Entrada: `estoque_novo = estoque_anterior + quantidade`
- Saída: `estoque_novo = estoque_anterior - quantidade`

Você pode visualizar os estoques atualizados na aba **👥 Cadastro** → **🔍 Consulta**

---

## 🐛 Troubleshooting

### Erro: "Quantidade insuficiente"
- Você tenta sair mais do que tem em estoque
- Verifique o saldo atual na consulta de produtos

### Recibo não gera após registrar
- Verifique se a movimentação foi registrada na aba Histórico
- Tente gerar manualmente pela aba Histórico

### Estoque não atualiza
- Aguarde alguns segundos
- Recarregue a página (F5)
- Verifique na aba **👥 Cadastro** → **🔍 Consulta**

---

## 📞 Suporte

Para dúvidas ou problemas, entre em contato com o Departamento de TI da SAAE Itacoatiara.

---

**Última atualização:** 14 de abril de 2026
