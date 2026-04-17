"""
Módulo de Movimentação de Produtos (Entrada/Saída)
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
    """Cria as tabelas de movimentação se não existirem"""
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute("""CREATE TABLE IF NOT EXISTS movimentacoes (
        id_mov INTEGER PRIMARY KEY AUTOINCREMENT,
        id_produto INTEGER NOT NULL,
        nome_produto TEXT NOT NULL,
        tipo_mov TEXT NOT NULL,
        quantidade INTEGER NOT NULL,
        observacao TEXT,
        usuario TEXT,
        recebedor TEXT,
        estoque_anterior INTEGER,
        estoque_novo INTEGER,
        data_mov DATETIME DEFAULT CURRENT_TIMESTAMP,
        numero_recibo TEXT,
        FOREIGN KEY(id_produto) REFERENCES products(id_produto)
    )""")
    
    conn.commit()
    conn.close()


def registrar_movimentacao(id_produto, nome_produto, tipo_mov, quantidade, observacao, usuario, recebedor, estoque_anterior, estoque_novo):
    """Registra uma movimentação de produto"""
    conn = get_db_connection()
    c = conn.cursor()
    
    try:
        # Gerar número de recibo
        numero_recibo = f"REC-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        c.execute("""INSERT INTO movimentacoes 
                     (id_produto, nome_produto, tipo_mov, quantidade, observacao, 
                      usuario, recebedor, estoque_anterior, estoque_novo, data_mov, numero_recibo)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                  (id_produto, nome_produto, tipo_mov, quantidade, observacao, 
                   usuario, recebedor, estoque_anterior, estoque_novo, datetime.now(), numero_recibo))
        conn.commit()
        conn.close()
        return True, numero_recibo, "✅ Movimentação registrada com sucesso!"
    except Exception as e:
        conn.close()
        return False, None, f"❌ Erro ao registrar: {str(e)}"


def listar_movimentacoes(filtro_tipo=None):
    """Lista todas as movimentações"""
    conn = get_db_connection()
    c = conn.cursor()
    
    if filtro_tipo and filtro_tipo != "Todas":
        c.execute("""SELECT * FROM movimentacoes 
                     WHERE tipo_mov = ? 
                     ORDER BY data_mov DESC""", (filtro_tipo,))
    else:
        c.execute("SELECT * FROM movimentacoes ORDER BY data_mov DESC")
    
    movimentacoes = c.fetchall()
    conn.close()
    return [dict(m) for m in movimentacoes]


def obter_movimentacao(id_mov):
    """Obtém uma movimentação específica"""
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM movimentacoes WHERE id_mov = ?", (id_mov,))
    movimentacao = c.fetchone()
    conn.close()
    return dict(movimentacao) if movimentacao else None


def gerar_recibo_pdf(movimentacao):
    """Gera um recibo de entrega/saída em PDF"""
    
    # Criar buffer para PDF
    buffer = BytesIO()
    
    # Configurar documento
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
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
        fontSize=20,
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
        fontName='Helvetica-Bold'
    )
    
    # Cabeçalho com logo
    try:
        logo_path = BASE_DIR / "images" / "fundo.png"
        if logo_path.exists():
            img = Image(str(logo_path), width=1*inch, height=1*inch)
        else:
            img = None
    except:
        img = None
    
    header_data = [
        [
            img if img else "",
            Paragraph(
                "<b>SAAE ITACOATIARA</b><br/>Serviço Autônomo de Água e Esgoto<br/>"
                f"<b>{'RECIBO DE ENTRADA' if movimentacao['tipo_mov'] == 'Entrada' else 'RECIBO DE SAÍDA'}</b>",
                title_style
            )
        ]
    ]
    
    header_table = Table(header_data, colWidths=[1.2*inch, 5.3*inch])
    header_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    
    elements.append(header_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Número do recibo
    elements.append(Paragraph(f"<b>Nº Recibo:</b> {movimentacao['numero_recibo']}", styles['Normal']))
    elements.append(Spacer(1, 0.1*inch))
    
    # Data
    data_mov = datetime.fromisoformat(movimentacao['data_mov']).strftime("%d/%m/%Y às %H:%M:%S")
    elements.append(Paragraph(f"<b>Data/Hora:</b> {data_mov}", styles['Normal']))
    elements.append(Spacer(1, 0.2*inch))
    
    # Divisora
    elements.append(Paragraph("_" * 80, styles['Normal']))
    elements.append(Spacer(1, 0.15*inch))
    
    # Informações do Produto
    elements.append(Paragraph("<b>INFORMAÇÕES DO PRODUTO</b>", heading_style))
    elements.append(Spacer(1, 0.1*inch))
    
    produto_data = [
        ['<b>Nome do Produto:</b>', movimentacao['nome_produto']],
        ['<b>ID do Produto:</b>', str(movimentacao['id_produto'])],
        ['<b>Quantidade:</b>', f"{movimentacao['quantidade']} {movimentacao['tipo_mov']}"],
        ['<b>Estoque Anterior:</b>', str(movimentacao['estoque_anterior'])],
        ['<b>Estoque Novo:</b>', str(movimentacao['estoque_novo'])],
    ]
    
    produto_table = Table(produto_data, colWidths=[2.5*inch, 3.5*inch])
    produto_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    
    elements.append(produto_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Informações de Responsáveis
    elements.append(Paragraph("<b>RESPONSÁVEIS</b>", heading_style))
    elements.append(Spacer(1, 0.1*inch))
    
    responsaveis_data = [
        ['<b>Usuário (Responsável):</b>', movimentacao['usuario'] or '-'],
        ['<b>Recebedor:</b>', movimentacao['recebedor'] or '-'],
    ]
    
    responsaveis_table = Table(responsaveis_data, colWidths=[2.5*inch, 3.5*inch])
    responsaveis_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    
    elements.append(responsaveis_table)
    elements.append(Spacer(1, 0.1*inch))
    
    # Observação
    if movimentacao['observacao']:
        elements.append(Paragraph("<b>Observação:</b>", heading_style))
        elements.append(Spacer(1, 0.05*inch))
        elements.append(Paragraph(movimentacao['observacao'], styles['Normal']))
        elements.append(Spacer(1, 0.2*inch))
    
    # Linha para assinatura
    elements.append(Spacer(1, 0.3*inch))
    elements.append(Paragraph("_" * 80, styles['Normal']))
    elements.append(Spacer(1, 0.05*inch))
    elements.append(Paragraph("Assinatura do Recebedor", styles['Normal']))
    
    # Rodapé
    elements.append(Spacer(1, 0.3*inch))
    footer_text = f"""
    <font size="8">
    <hr/>
    SAAE Itacoatiara - Sistema de Gestão de Produtos<br/>
    Este recibo foi gerado automaticamente pelo sistema. Guarde-o para sua segurança.
    </font>
    """
    elements.append(Paragraph(footer_text, styles['Normal']))
    
    # Gerar PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer


def gerar_relatorio_movimentacoes(movimentacoes_filtradas=None):
    """Gera um relatório PDF de movimentações"""
    
    if movimentacoes_filtradas is None:
        movimentacoes_filtradas = listar_movimentacoes()
    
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
    
    # Cabeçalho
    try:
        logo_path = BASE_DIR / "images" / "fundo.png"
        if logo_path.exists():
            img = Image(str(logo_path), width=2.2*inch, height=1.5*inch)
        else:
            img = None
    except:
        img = None
        #=======================
        # Logo centralizada
    #if img:
    #    logo_table = Table([[img]], colWidths=[7.5*inch])
    #        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    #        ('TOPPADDING', (0, 0), (-1, -1), 8),
    #    ]))
    #    elements.append(logo_table)
    #    elements.append(Spacer(1, 0.1*inch))
       
        #============    
    header_data = [
        [
            img if img else "",
            Paragraph(
                #"<b>SAAE ITACOATIARA</b><br/>Serviço Autônomo de Água e Esgoto<br/>Relatório de Movimentações",
                     "Relatório de Movimentações",
                
                title_style
            )
        ]
    ]
    
    header_table = Table(header_data, colWidths=[1*inch, 6.5*inch])
    header_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    
    elements.append(header_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Data do relatório
    data_geracao = datetime.now().strftime("%d/%m/%Y às %H:%M:%S")
    elements.append(Paragraph(f"<i>Gerado em: {data_geracao}</i>", styles['Normal']))
    elements.append(Spacer(1, 0.2*inch))
    
    elements.append(Paragraph(f"<b>Movimentações Registradas: {len(movimentacoes_filtradas)}</b>", styles['Heading2']))
    elements.append(Spacer(1, 0.1*inch))
    
    if movimentacoes_filtradas:
        # Tabela
        table_data = [
            ['Data', 'Tipo', 'Produto', 'Qtd', 'Est. Ant.', 'Est. Novo', 'Usuário', 'Recebedor']
        ]
        
        for mov in movimentacoes_filtradas:
            data_formatada = datetime.fromisoformat(mov['data_mov']).strftime("%d/%m/%Y %H:%M")
            table_data.append([
                data_formatada,
                mov['tipo_mov'],
                mov['nome_produto'][:20],
                str(mov['quantidade']),
                str(mov['estoque_anterior']),
                str(mov['estoque_novo']),
                mov['usuario'] or '-',
                mov['recebedor'] or '-'
            ])
        
        table = Table(table_data, colWidths=[0.9*inch, 0.8*inch, 1.5*inch, 0.5*inch, 0.7*inch, 0.7*inch, 0.9*inch, 0.9*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#00A3E0')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F0F0F0')]),
            
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ALIGN', (0, 1), (-1, -1), 'CENTER'),
            ('ALIGN', (2, 1), (2, -1), 'LEFT'),
            ('FONTSIZE', (0, 1), (-1, -1), 7),
            ('ROWHEIGHT', (0, 0), (-1, -1), 0.25*inch),
            
            ('LEFTPADDING', (0, 0), (-1, -1), 3),
            ('RIGHTPADDING', (0, 0), (-1, -1), 3),
        ]))
        
        elements.append(table)
    else:
        elements.append(Paragraph("<i>Nenhuma movimentação encontrada.</i>", styles['Normal']))
    
    elements.append(Spacer(1, 0.3*inch))
    
    # Rodapé
    footer_text = f"""
    <font size="8">
    <hr/>
    SAAE Itacoatiara - Sistema de Gestão de Produtos<br/>
    Este relatório foi gerado automaticamente pelo sistema.
    </font>
    """
    elements.append(Paragraph(footer_text, styles['Normal']))
    
    # Gerar PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer


# Inicializar tabelas
criar_tabelas()
