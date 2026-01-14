import flet as ft
from PIL import Image, ImageOps
import os
import datetime

# --- CONFIGURAÇÕES DNP RX1 ---
DPI = 300 

def cm_para_px(cm):
    return int((cm / 2.54) * DPI)

# Definição dos dois tamanhos de papel
# Papel Grande (6x8 polegadas) - Para Imãs
LARGURA_6x8 = cm_para_px(15.2)
ALTURA_6x8 = cm_para_px(20.3)

# Papel Pequeno (4x6 polegadas) - Para Chaveiros (Economia)
# Na DNP, a largura é sempre fixa (15.2), o que muda é a altura do corte (10.2)
LARGURA_4x6 = cm_para_px(15.2)
ALTURA_4x6 = cm_para_px(10.2)

def gerar_folha_chaveiro_dnp(caminho_foto):
    """
    AGORA NO PAPEL 10x15 (4x6 polegadas).
    Meta: 8 fotos 3x4.
    Layout: 4 colunas x 2 linhas.
    """
    img_original = Image.open(caminho_foto)
    
    # Tamanho da foto 3x4
    w_alvo = cm_para_px(3.0)
    h_alvo = cm_para_px(4.0)
    
    # Cria folha branca no tamanho PEQUENO (10x15)
    folha = Image.new('RGB', (LARGURA_4x6, ALTURA_4x6), 'white')
    img_redimensionada = ImageOps.fit(img_original, (w_alvo, h_alvo), method=Image.Resampling.LANCZOS)
    
    # Configuração do Grid (4 colunas, 2 linhas)
    colunas = 4
    linhas = 2
    qtd_fotos = 8
    
    # Margens
    # Largura (15.2) - (4 * 3.0 = 12.0) = Sobra 3.2cm / 2 = 1.6cm de margem X
    margem_x = (LARGURA_4x6 - (colunas * w_alvo)) // 2
    # Altura (10.2) - (2 * 4.0 = 8.0) = Sobra 2.2cm / 2 = 1.1cm de margem Y
    margem_y = (ALTURA_4x6 - (linhas * h_alvo)) // 2
    
    espaco = cm_para_px(0.1) 
    
    for i in range(qtd_fotos):
        col = i % colunas
        linha = i // colunas
        
        pos_x = margem_x + (col * (w_alvo + espaco))
        pos_y = margem_y + (linha * (h_alvo + espaco))
        
        folha.paste(img_redimensionada, (pos_x, pos_y))
        
    nome_saida = f"DNP_Chaveiro_10x15_{datetime.datetime.now().strftime('%H%M%S')}.jpg"
    folha.save(nome_saida, quality=100, dpi=(300, 300)) 
    return nome_saida

def gerar_folha_ima_dnp(caminho_foto):
    """
    CONTINUA NO PAPEL 15x21 (6x8 polegadas) pois precisa de espaço.
    Meta: 6 fotos 5x7.
    """
    img_original = Image.open(caminho_foto)
    
    w_alvo = cm_para_px(5.0)
    h_alvo = cm_para_px(7.0)
    
    # Usa o papel GRANDE
    folha = Image.new('RGB', (LARGURA_6x8, ALTURA_6x8), 'white')
    
    img_redimensionada = ImageOps.fit(img_original, (w_alvo, h_alvo), method=Image.Resampling.LANCZOS)
    img_girada = img_redimensionada.rotate(90, expand=True)
    
    w_girado = img_girada.width
    h_girado = img_girada.height
    
    colunas = 2
    linhas = 3
    qtd_fotos = 6
    
    margem_x = (LARGURA_6x8 - (colunas * w_girado)) // 2
    margem_y = (ALTURA_6x8 - (linhas * h_girado)) // 2
    espaco = cm_para_px(0.1)
    
    for i in range(qtd_fotos):
        col = i % colunas
        linha = i // colunas
        
        pos_x = margem_x + (col * (w_girado + espaco))
        pos_y = margem_y + (linha * (h_girado + espaco))
        
        folha.paste(img_girada, (pos_x, pos_y))

    nome_saida = f"DNP_Ima_15x21_{datetime.datetime.now().strftime('%H%M%S')}.jpg"
    folha.save(nome_saida, quality=100, dpi=(300, 300))
    return nome_saida

# --- INTERFACE ---

def main(page: ft.Page):
    page.title = "DNP RX1 - Montador Inteligente"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.window_width = 450
    page.window_height = 600
    
    caminho_foto = ft.Ref[str]()
    img_preview = ft.Image(src="", width=150, height=150, fit=ft.ImageFit.CONTAIN, visible=False)
    txt_status = ft.Text("Selecione uma foto...")

    def on_result(e: ft.FilePickerResultEvent):
        if e.files:
            path = e.files[0].path
            caminho_foto.current = path
            img_preview.src = path
            img_preview.visible = True
            txt_status.value = f"Foto: {e.files[0].name}"
            page.update()

    file_picker = ft.FilePicker(on_result=on_result)
    page.overlay.append(file_picker)

    def click_chaveiro(e):
        if not caminho_foto.current:
            return
        try:
            arq = gerar_folha_chaveiro_dnp(caminho_foto.current)
            txt_status.value = f"Gerado 10x15: {arq}"
            txt_status.color = "blue"
            page.update()
            
            # IMPRESSÃO AUTOMÁTICA
            # OBS: A impressora precisa estar configurada para cortar 4x6 (10x15)
            # ou "Auto" nas preferências do Windows.
            os.startfile(arq, "print") 
            
        except Exception as ex:
            txt_status.value = f"Erro: {ex}"
            page.update()

    def click_ima(e):
        if not caminho_foto.current:
            return
        try:
            arq = gerar_folha_ima_dnp(caminho_foto.current)
            txt_status.value = f"Gerado 15x21: {arq}"
            txt_status.color = "blue"
            page.update()
            
            os.startfile(arq, "print")
            
        except Exception as ex:
            txt_status.value = f"Erro: {ex}"
            page.update()

    page.add(
        ft.Column([
            ft.Text("Montador DNP (Chaveiro Econômico)", size=20, weight="bold"),
            ft.ElevatedButton("Selecionar Foto", icon=ft.Icons.PHOTO, 
                              on_click=lambda _: file_picker.pick_files(allow_multiple=False)),
            img_preview,
            txt_status,
            ft.Divider(),
            ft.Text("Produtos:", weight="bold"),
            # Botão Chaveiro agora avisa que é 10x15
            ft.ElevatedButton("8 Chaveiros (Papel 10x15)", icon=ft.Icons.KEY, on_click=click_chaveiro),
            # Botão Imã continua 15x21
            ft.ElevatedButton("6 Imãs (Papel 15x21)", icon=ft.Icons.CROP_PORTRAIT, on_click=click_ima),
        ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    )

ft.app(target=main)