# 📦 Gestão de Produtos - SAAE

## Funcionalidades Implementadas

A nova tela de Gestão de Produtos oferece um sistema completo de CRUD (Create, Read, Update, Delete) com integração a banco de dados SQLite e geração de relatórios PDF profissionais.

## 🎯 5 Abas Principais

### 1. ➕ **Cadastro**
- Formulário completo para cadastrar novos produtos
- Campos: Nome, Tipo, Categoria, Descrição, Estoque Mínimo, Estoque Atual, Preço
- Validação de campos obrigatórios
- Botão de limpeza de formulário

**Como usar:**
1. Preencha todos os campos
2. Clique em "✅ Cadastrar"
3. Receba confirmação de sucesso

---

### 2. ✏️ **Editar**
- Selecione um produto da lista
- Modifique qualquer informação
- Salve as alterações automaticamente

**Como usar:**
1. Selecione o produto no dropdown
2. Os dados atuais serão carregados
3. Faça as alterações necessárias
4. Clique em "✅ Salvar Alterações"

---

### 3. 🗑️ **Excluir**
- Selecione o produto a ser excluído
- Visualize os detalhes antes de confirmar
- Exclusão permanente após confirmação

**Como usar:**
1. Selecione o produto no dropdown
2. Revise os dados (ID, estoque, preço)
3. Clique em "🗑️ Confirmar Exclusão"

⚠️ **Atenção:** Esta ação é irreversível!

---

### 4. 🔍 **Consulta**
- Visualize todos os produtos cadastrados
- Filtros por: Nome, Tipo, Categoria
- Estatísticas em tempo real:
  - Total de produtos
  - Valor total em estoque
  - Produtos abaixo do estoque mínimo
  - Estoque total

**Métricas Exibidas:**
- 📦 Total de Produtos
- 💰 Valor em Estoque
- ⚠️ Abaixo do Mínimo
- 📊 Estoque Total

**Como usar:**
1. Use os filtros para refinar a busca
2. Visualize as estatísticas automáticas
3. Analise a tabela de dados

---

### 5. 📄 **Relatório PDF**
- Geração de relatório profissional em PDF
- Cabeçalho com logo e informações da SAAE
- Tabela formatada com dados dos produtos
- Opções de filtro:
  - Relatório Completo
  - Apenas abaixo do estoque mínimo

**Como usar:**
1. Escolha o tipo de relatório desejado
2. Clique em "📥 Gerar PDF"
3. Clique em "⬇️ Baixar Relatório PDF"

**O que o PDF inclui:**
- ✅ Logo da SAAE Itacoatiara
- ✅ Cabeçalho profissional
- ✅ Data e hora de geração
- ✅ Tabela formatada com cores
- ✅ Rodapé com informações da empresa
- ✅ Nomes de arquivo com data/hora

---

## 📊 Banco de Dados

### Estrutura da Tabela `produtos`

```sql
CREATE TABLE produtos (
    id_produto INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_produto TEXT NOT NULL,
    tipo_produto TEXT,
    categoria_produto TEXT,
    descricao TEXT,
    estoque_minimo INTEGER DEFAULT 0,
    estoque_atual INTEGER DEFAULT 0,
    preco REAL DEFAULT 0.0,
    data_cadastro DATETIME,
    data_atualizacao DATETIME
)
```

---

## 💻 Tecnologias Utilizadas

| Tecnologia | Uso |
|---|---|
| **Streamlit** | Interface web |
| **SQLite3** | Banco de dados |
| **ReportLab** | Geração de PDF |
| **Pandas** | Análise de dados |
| **Pillow** | Processamento de imagens |

---

## 🔧 Instalação de Dependências

As dependências já foram instaladas, mas caso precise reinstalar:

```bash
pip install -r requirements_streamlit.txt
```

---

## 📝 Exemplos de Uso

### Cadastrando um Produto

```
Nome: Cloro em Pó
Tipo: Químico
Categoria: Desinfetante
Descrição: Cloro em pó 70% - 1kg
Estoque Mínimo: 50
Estoque Atual: 150
Preço: R$ 25.50
```

### Filtrando Produtos

1. Va para a aba **🔍 Consulta**
2. Digite "Cloro" no filtro de nome
3. Selecione "Químico" no filtro de tipo
4. Os resultados serão filtrados automaticamente

### Gerando Relatório

1. Va para a aba **📄 Relatório PDF**
2. Marque "Relatório Completo" ou "Apenas produtos abaixo do estoque mínimo"
3. Clique em "📥 Gerar PDF"
4. Downloads o arquivo PDF

---

## ✨ Recursos Adicionais

### Validações Implementadas

✅ Nome obrigatório  
✅ Validação de números positivos  
✅ Tratamento de exceções  
✅ Mensagens de erro claras  

### Segurança

✅ Database com SQLite3  
✅ Gerenciamento de transações  
✅ Tratamento de erros robusto  

### UX/UI

✅ Ícones intuitivos  
✅ Cores temáticas (azul SAAE)  
✅ Feedback visual imediato  
✅ Formulários responsivos  

---

## 🐛 Troubleshooting

### Erro: "Nenhum produto cadastrado"
- Cadastre alguns produtos primeiro na aba **➕ Cadastro**

### Erro ao gerar PDF
- Verifique se a pasta `images/` existe (opcional)
- O PDF não depende da imagem para funcionar

### Filtros não funcionando
- Certifique-se de que há produtos com os mesmos tipos/categorias

---

## 📞 Suporte

Para dúvidas ou problemas, entre em contato com o Departamento de TI da SAAE Itacoatiara.

---

**Última atualização:** 14 de abril de 2026
