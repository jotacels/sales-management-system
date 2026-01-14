# Arquivo: main.py
import flet as ft
import datetime
import logging
import os
from PIL import Image, ImageOps # Biblioteca de Imagem

# Nossos módulos
import database as db
from catalogo_config import CATALOGO_DE_VENDA
from database import InsufficientStockError, ItemNotFoundError
from fpdf import FPDF

# Configuração de Logs
logger = logging.getLogger(__name__)

# --- LÓGICA DE DIAGRAMAÇÃO (DNP RX1) ---
DPI = 300 
def cm_para_px(cm):
    return int((cm / 2.54) * DPI)

# Definições de Papel DNP
LARGURA_6x8 = cm_para_px(15.2)
ALTURA_6x8 = cm_para_px(20.3)
LARGURA_4x6 = cm_para_px(15.2)
ALTURA_4x6 = cm_para_px(10.2)

def gerar_folha_chaveiro_dnp(caminho_foto):
    """Gera 8 fotos 3x4 no papel 10x15 (4x6)."""
    img_original = Image.open(caminho_foto)
    img_original = ImageOps.exif_transpose(img_original)
    
    # Rotação Inteligente: Se for paisagem, vira retrato
    if img_original.width > img_original.height:
        img_original = img_original.rotate(-90, expand=True)

    w_alvo, h_alvo = cm_para_px(3.0), cm_para_px(4.0)
    folha = Image.new('RGB', (LARGURA_4x6, ALTURA_4x6), 'white')
    img_redimensionada = ImageOps.fit(img_original, (w_alvo, h_alvo), method=Image.Resampling.LANCZOS)
    
    colunas, linhas = 4, 2
    margem_x = (LARGURA_4x6 - (colunas * w_alvo)) // 2
    margem_y = (ALTURA_4x6 - (linhas * h_alvo)) // 2
    espaco = cm_para_px(0.1)
    
    for i in range(8):
        col, linha = i % colunas, i // colunas
        pos_x = margem_x + (col * (w_alvo + espaco))
        pos_y = margem_y + (linha * (h_alvo + espaco))
        folha.paste(img_redimensionada, (pos_x, pos_y))
        
    nome_saida = f"DNP_Chaveiro_10x15_{datetime.datetime.now().strftime('%H%M%S')}.jpg"
    folha.save(nome_saida, quality=100, dpi=(300, 300))
    return nome_saida

def gerar_folha_ima_dnp(caminho_foto):
    """Gera 6 imãs 5x7 no papel 15x21 (6x8)."""
    img_original = Image.open(caminho_foto)
    img_original = ImageOps.exif_transpose(img_original)

    # ROTAÇÃO INTELIGENTE PARA IMÃS
    # O Imã é 5x7 (Retrato). Se a foto vier Deitada (Paisagem),
    # giramos ela para ficar em pé antes de cortar.
    if img_original.width > img_original.height:
        img_original = img_original.rotate(-90, expand=True)

    w_alvo, h_alvo = cm_para_px(5.0), cm_para_px(7.0)
    folha = Image.new('RGB', (LARGURA_6x8, ALTURA_6x8), 'white')
    
    img_redimensionada = ImageOps.fit(img_original, (w_alvo, h_alvo), method=Image.Resampling.LANCZOS)
    
    # Gira o resultado final para caber no layout da folha
    img_girada = img_redimensionada.rotate(90, expand=True)
    
    w_girado, h_girado = img_girada.width, img_girada.height
    colunas, linhas = 2, 3
    margem_x = (LARGURA_6x8 - (colunas * w_girado)) // 2
    margem_y = (ALTURA_6x8 - (linhas * h_girado)) // 2
    espaco = cm_para_px(0.1)
    
    for i in range(6):
        col, linha = i % colunas, i // colunas
        pos_x = margem_x + (col * (w_girado + espaco))
        pos_y = margem_y + (linha * (h_girado + espaco))
        folha.paste(img_girada, (pos_x, pos_y))

    nome_saida = f"DNP_Ima_15x21_{datetime.datetime.now().strftime('%H%M%S')}.jpg"
    folha.save(nome_saida, quality=100, dpi=(300, 300))
    return nome_saida

# --- UI HELPER ---
def formatar_moeda(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def criar_snackbar(page, texto, sucesso=True):
    cor = "green" if sucesso else "red"
    page.snack_bar = ft.SnackBar(ft.Text(texto, color="white"), bgcolor=cor)
    page.snack_bar.open = True
    page.update()

# --- PDF GENERATOR ---
def gerar_pdf_vendas(nome_arquivo):
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 16)
        hoje = datetime.date.today().strftime("%d/%m/%Y")
        pdf.cell(0, 10, f"Relatório de Vendas - {hoje}", ln=True)
        pdf.ln(5)
        
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 10, "Vendas Realizadas:", ln=True)
        pdf.set_font("Helvetica", "", 10)
        
        vendas = db.get_historico_vendas_hoje()
        total = 0
        if not vendas:
            pdf.cell(0, 7, "Nenhuma venda registrada.", ln=True)
        else:
            for item, preco, hora in vendas:
                pdf.cell(0, 7, f"[{hora}] {item} - {formatar_moeda(preco)}", ln=True)
                total += preco
        
        pdf.set_font("Helvetica", "B", 12)
        pdf.line(10, pdf.get_y() + 5, 200, pdf.get_y() + 5)
        pdf.ln(10)
        pdf.cell(0, 7, f"Total Faturado: {formatar_moeda(total)}", ln=True)
        
        pdf.ln(5)
        pdf.cell(0, 10, "Estoque Atual:", ln=True)
        pdf.set_font("Helvetica", "", 10)
        for item, qtd in db.get_estoque():
            pdf.cell(0, 7, f"{item.title()}: {qtd} un", ln=True)

        pdf.output(nome_arquivo)
        return True
    except Exception as e:
        logger.exception(f"Erro PDF: {e}")
        return False

# --- APP PRINCIPAL ---
def main(page: ft.Page):
    page.title = "Sistema Papai Noel - Gestão Completa"
    page.window_width = 1000
    page.window_height = 700

    # --- MEMÓRIA DE PREÇOS (O Segredo) ---
    # Cria uma cópia dos preços originais.
    # Vamos atualizar ESSA lista quando você vender algo com preço diferente.
    precos_atuais = {}
    for item, dados in CATALOGO_DE_VENDA.items():
        precos_atuais[item] = dados['preco_padrao']

    # === ABA 1: CAIXA ===
    dropdown_venda = ft.Dropdown(
        label="Selecione o Produto",
        options=[ft.dropdown.Option(k) for k in CATALOGO_DE_VENDA.keys()],
        expand=True
    )
    txt_preco = ft.TextField(label="Preço (R$)", width=150, keyboard_type=ft.KeyboardType.NUMBER)
    coluna_vendas = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)

    def atualizar_vendas_dia():
        coluna_vendas.controls.clear()
        total = 0
        vendas = db.get_historico_vendas_hoje()
        if not vendas:
            coluna_vendas.controls.append(ft.Text("Sem vendas hoje."))
        else:
            for item, preco, hora in vendas:
                coluna_vendas.controls.append(ft.Text(f"[{hora}] {item} - {formatar_moeda(preco)}"))
                total += preco
        coluna_vendas.controls.insert(0, ft.Text(f"Total Hoje: {formatar_moeda(total)}", size=16, weight="bold"))
        page.update()

    def on_produto_change(e):
        item = dropdown_venda.value
        if item:
            # Pega o preço da NOSSA MEMÓRIA ATUAL (que pode ter mudado)
            preco_na_memoria = precos_atuais[item]
            txt_preco.value = f"{preco_na_memoria:.2f}"
            page.update()
    
    dropdown_venda.on_change = on_produto_change

    def on_vender_click(e):
        item = dropdown_venda.value
        try:
            preco_digitado = float(txt_preco.value)
            if preco_digitado <= 0: raise ValueError
            
            # --- ATUALIZA A MEMÓRIA DE PREÇO ---
            # Se você mudou o preço agora, o sistema "aprende" para a próxima vez
            precos_atuais[item] = preco_digitado
            
            regra = CATALOGO_DE_VENDA[item]["reduz_estoque"]
            db.registrar_venda_e_atualizar_estoque(item, preco_digitado, regra)
            
            criar_snackbar(page, f"Venda de '{item}' registrada!")
            atualizar_vendas_dia()
            atualizar_estoque_ui()
            
        except ValueError:
            criar_snackbar(page, "Preço inválido.", False)
        except (InsufficientStockError, ItemNotFoundError) as err:
            criar_snackbar(page, str(err), False)
        except Exception as ex:
            criar_snackbar(page, f"Erro: {ex}", False)

    aba_caixa = ft.Container(content=ft.Column([
        ft.Text("Caixa", size=20, weight="bold"),
        ft.Row([dropdown_venda, txt_preco]),
        ft.FilledButton("Registrar Venda", icon=ft.Icons.POINT_OF_SALE, on_click=on_vender_click, width=float("inf")),
        ft.Divider(),
        coluna_vendas
    ], expand=True), padding=10)

    # === ABA 2: ESTOQUE ===
    coluna_estoque = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)

    def atualizar_estoque_ui():
        coluna_estoque.controls.clear()
        for nome, qtd in db.get_estoque():
            txt_qtd = ft.TextField(value=str(qtd), width=70, text_align="center")
            
            def salvar(e, n=nome, t=txt_qtd):
                try:
                    db.atualizar_estoque(n, int(t.value))
                    criar_snackbar(page, f"Estoque '{n}' atualizado!")
                except Exception as ex:
                    criar_snackbar(page, str(ex), False)
            
            coluna_estoque.controls.append(ft.Row([
                ft.Text(nome.title(), expand=True),
                txt_qtd,
                ft.IconButton(ft.Icons.CHECK, icon_color="green", on_click=salvar)
            ]))
        page.update()

    aba_estoque = ft.Container(content=ft.Column([
        ft.Text("Gerenciar Estoque", size=20, weight="bold"),
        ft.Text("Altere a quantidade e clique no Check."),
        ft.Divider(),
        coluna_estoque
    ], expand=True), padding=10)

    # === ABA 3: HISTÓRICO ===
    def on_pdf_click(e):
        arquivo = f"Vendas_{datetime.date.today().strftime('%Y_%m_%d')}.pdf"
        if gerar_pdf_vendas(arquivo): criar_snackbar(page, f"PDF salvo: {arquivo}")
        else: criar_snackbar(page, "Erro ao gerar PDF", False)

    aba_historico = ft.Container(content=ft.Column([
        ft.Text("Relatórios", size=20, weight="bold"),
        ft.FilledButton("Gerar PDF do Dia", icon=ft.Icons.PICTURE_AS_PDF, on_click=on_pdf_click)
    ]), padding=10)

    # === ABA 4: IMPRESSÃO DNP (FUSÃO) ===
    caminho_foto = ft.Ref[str]()
    img_preview = ft.Image(src="", width=150, height=150, fit=ft.ImageFit.CONTAIN, visible=False)
    txt_imp_status = ft.Text("Selecione uma foto...")

    def on_file_result(e: ft.FilePickerResultEvent):
        if e.files:
            caminho_foto.current = e.files[0].path
            img_preview.src = e.files[0].path
            img_preview.visible = True
            txt_imp_status.value = f"Foto: {e.files[0].name}"
            page.update()
    
    file_picker = ft.FilePicker(on_result=on_file_result)
    page.overlay.append(file_picker)

    def on_imprimir_click(e, tipo):
        if not caminho_foto.current:
            criar_snackbar(page, "Selecione uma foto primeiro!", False)
            return
        try:
            if tipo == "chaveiro":
                arq = gerar_folha_chaveiro_dnp(caminho_foto.current)
                msg = f"Chaveiro 10x15 gerado: {arq}"
            elif tipo == "ima":
                arq = gerar_folha_ima_dnp(caminho_foto.current)
                msg = f"Imã 15x21 gerado: {arq}"
            
            txt_imp_status.value = msg
            txt_imp_status.color = "blue"
            page.update()
            
            # AUTO IMPRESSÃO
            os.startfile(arq, "print")
            criar_snackbar(page, "Enviado para impressora!")
            
        except Exception as ex:
            txt_imp_status.value = f"Erro: {ex}"
            page.update()

    aba_impressao = ft.Container(content=ft.Column([
        ft.Text("Montador DNP RX1", size=20, weight="bold"),
        ft.ElevatedButton("Selecionar Foto", icon=ft.Icons.PHOTO, on_click=lambda _: file_picker.pick_files(allow_multiple=False)),
        img_preview,
        txt_imp_status,
        ft.Divider(),
        ft.Text("Clique para Imprimir (Auto):", weight="bold"),
        ft.ElevatedButton("8 Chaveiros (Papel 10x15)", icon=ft.Icons.KEY, on_click=lambda e: on_imprimir_click(e, "chaveiro")),
        ft.ElevatedButton("6 Imãs (Papel 15x21)", icon=ft.Icons.CROP_PORTRAIT, on_click=lambda e: on_imprimir_click(e, "ima")),
    ], alignment="center", horizontal_alignment="center"), padding=10)

    # === MONTAGEM GERAL ===
    tabs = ft.Tabs(selected_index=0, expand=True, tabs=[
        ft.Tab(text="CAIXA", icon=ft.Icons.POINT_OF_SALE, content=aba_caixa),
        ft.Tab(text="ESTOQUE", icon=ft.Icons.INVENTORY, content=aba_estoque),
        ft.Tab(text="HISTÓRICO", icon=ft.Icons.CALENDAR_MONTH, content=aba_historico),
        ft.Tab(text="IMPRESSÃO DNP", icon=ft.Icons.PRINT, content=aba_impressao),
    ])

    page.add(tabs)
    db.iniciar_banco()
    atualizar_estoque_ui()
    atualizar_vendas_dia()

if __name__ == "__main__":
    ft.app(target=main)