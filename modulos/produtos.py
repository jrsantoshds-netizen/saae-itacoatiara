"""
Módulo de Gerenciamento de Produtos
"""
import streamlit as st
import sqlite3
from datetime import datetime
from pathlib import Path
import pandas as pd
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO
import io

BASE_DIR = Path(__file__).parent.parent.resolve()
DB_PATH = BASE_DIR / "db.sqlite3"

def get_db_connection():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def criar_tabelas():
    """Cria as tabelas de produtos se não existirem"""
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute("""CREATE TABLE IF NOT EXISTS products (
        id_produto INTEGER PRIMARY KEY AUTOINCREMENT,
        nome_produto TEXT NOT NULL,
        tipo_produto TEXT,
        categoria_produto TEXT,
        descricao TEXT,
        estoque_minimo INTEGER DEFAULT 0,
        estoque_atual INTEGER DEFAULT 0,
        data_cadastro DATETIME DEFAULT CURRENT_TIMESTAMP,
        data_atualizacao DATETIME DEFAULT CURRENT_TIMESTAMP
    )""")
    
    conn.commit()
    conn.close()


def cadastrar_produto(nome, tipo, categoria, descricao, estoque_minimo, estoque_atual):
    """Cadastra um novo produto"""
    conn = get_db_connection()
    c = conn.cursor()
    
    try:
        c.execute("""INSERT INTO products 
                     (nome_produto, tipo_produto, categoria_produto, descricao, 
                      estoque_minimo, estoque_atual, data_cadastro)
                     VALUES (?, ?, ?, ?, ?, ?, ?)""",
                  (nome, tipo, categoria, descricao, estoque_minimo, estoque_atual, 
                   datetime.now()))
        conn.commit()
        return True, "✅ Produto cadastrado com sucesso!"
    except Exception as e:
        return False, f"❌ Erro ao cadastrar: {str(e)}"
    finally:
        conn.close()


def listar_produtos():
    """Lista todos os produtos"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("""SELECT id_produto, nome_produto, tipo_produto, categoria_produto, 
                        descricao, estoque_minimo, estoque_atual, data_cadastro 
                 FROM products ORDER BY nome_produto""")
    produtos = c.fetchall()
    conn.close()
    return [dict(p) for p in produtos]


def obter_produto(id_produto):
    """Obtém um produto específico"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM products WHERE id_produto = ?", (id_produto,))
    produto = c.fetchone()
    conn.close()
    return dict(produto) if produto else None


def atualizar_produto(id_produto, nome, tipo, categoria, descricao, estoque_minimo, estoque_atual):
    """Atualiza um produto existente"""
    conn = get_db_connection()
    c = conn.cursor()
    
    try:
        c.execute("""UPDATE products 
                     SET nome_produto = ?, tipo_produto = ?, categoria_produto = ?,
                         descricao = ?, estoque_minimo = ?, estoque_atual = ?, 
                         data_atualizacao = ?
                     WHERE id_produto = ?""",
                  (nome, tipo, categoria, descricao, estoque_minimo, estoque_atual, 
                   datetime.now(), id_produto))
        conn.commit()
        return True, "✅ Produto atualizado com sucesso!"
    except Exception as e:
        return False, f"❌ Erro ao atualizar: {str(e)}"
    finally:
        conn.close()


def excluir_produto(id_produto):
    """Exclui um produto"""
    conn = get_db_connection()
    c = conn.cursor()
    
    try:
        c.execute("DELETE FROM products WHERE id_produto = ?", (id_produto,))
        conn.commit()
        return True, "✅ Produto excluído com sucesso!"
    except Exception as e:
        return False, f"❌ Erro ao excluir: {str(e)}"
    finally:
        conn.close()


def gerar_pdf_relatorio(produtos_filtrados=None):
    """Gera um relatório PDF profissional"""
    
    if produtos_filtrados is None:
        produtos_filtrados = listar_produtos()
    
    # Criar buffer para PDF
    buffer = BytesIO()
    
    # Configurar documento
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.5*inch,
        leftMargin=0.5*inch,
        topMargin=0.75*inch,
        bottomMargin=0.5*inch
    )
    
    # Container para elementos
    elements = []
    
    # Estilos
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#00A3E0'),
        spaceAfter=10,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#0d2447'),
        spaceAfter=6,
        alignment=TA_LEFT,
        fontName='Helvetica-Bold'
    )
    
    # Cabeçalho com logo e título
    try:
        logo_path = BASE_DIR / "images" / "fundo.png"
        if logo_path.exists():
            #img = Image(str(logo_path), width=0.8*inch, height=0.8*inch)
            img = Image(str(logo_path), width=2.2*inch, height=1.5*inch)
        else:
            img = None
    except:
        img = None
    
    # Tabela de cabeçalho
    header_data = [
        [
            img if img else "",
            Paragraph("Relatório de Produtos", title_style)
        ]
    ]
    
    header_table = Table(header_data, colWidths=[1*inch, 6.5*inch])
    header_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    
    elements.append(header_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Data do relatório
    data_geracao = datetime.now().strftime("%d/%m/%Y às %H:%M:%S")
    elements.append(Paragraph(f"<i>Gerado em: {data_geracao}</i>", styles['Normal']))
    elements.append(Spacer(1, 0.2*inch))
    
    # Título da seção
    elements.append(Paragraph(f"Produtos Cadastrados: {len(produtos_filtrados)}", heading_style))
    elements.append(Spacer(1, 0.1*inch))
    
    if produtos_filtrados:
        # Preparar dados da tabela
        table_data = [
            ['ID', 'Nome', 'Tipo', 'Categoria', 'Estoque']
        ]
        
        for produto in produtos_filtrados:
            table_data.append([
                str(produto['id_produto']),
                produto['nome_produto'][:25],
                produto['tipo_produto'] or '-',
                produto['categoria_produto'] or '-',
                str(produto['estoque_atual'])
            ])
        
        # Criar tabela
        table = Table(table_data, colWidths=[0.6*inch, 2*inch, 1.2*inch, 1.2*inch, 1*inch])
        table.setStyle(TableStyle([
            # Cabeçalho
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#00A3E0')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            
            # Linhas alternadas
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F0F0F0')]),
            
            # Bordas
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ALIGN', (0, 1), (-1, -1), 'CENTER'),
            ('ALIGN', (1, 1), (1, -1), 'LEFT'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWHEIGHT', (0, 0), (-1, -1), 0.3*inch),
            
            # Padding
            ('LEFTPADDING', (0, 0), (-1, -1), 5),
            ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ]))
        
        elements.append(table)
    else:
        elements.append(Paragraph("<i>Nenhum produto encontrado.</i>", styles['Normal']))
    
    elements.append(Spacer(1, 0.3*inch))
    
    # Rodapé
    footer_text = f"""
    <font size="8">
    <hr/>
    SAAE Itacoatiara - Sistema de Gestão de Produtos<br/>
    Este relatório foi gerado automaticamente pelo sistema. Para dúvidas, contacte o Departamento de TI.
    </font>
    """
    elements.append(Paragraph(footer_text, styles['Normal']))
    
    # Gerar PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer


# Inicializar tabelas
criar_tabelas()
