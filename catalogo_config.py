#Coloque estoque    
ITENS_DE_ESTOQUE = [
    "papel foto",
    "porta marrom",
    "porta branco liso",
    "porta preto liso",
    "porta florido",
    "porta dourado",
    "chaveiro",
    "ima",
    "enfeite natal",
    "globo natal",
    "caneca branca",
    "caneca coracao",
    "caneca colher"
]

#Catálogo de Vendas
CATALOGO_DE_VENDA = {
    "Foto Revelada": {
        "preco_padrao": 35.00,
        "reduz_estoque": "papel foto"
    },

    "Foto C/ Porta Marrom": {
        "preco_padrao": 70.00,
        "reduz_estoque": "porta marrom"
    },
    "Foto C/ Porta Branco Liso": {
        "preco_padrao": 70.00,
        "reduz_estoque": "porta branco liso"
    },
    "Foto C/ Porta Preto Liso": {
        "preco_padrao": 70.00,
        "reduz_estoque": "porta preto liso"
    },
    "Foto C/ Porta Florido": {
        "preco_padrao": 70.00,
        "reduz_estoque": "porta florido"
    },
    "Foto C/ Porta Dourado": {
        "preco_padrao": 70.00,
        "reduz_estoque": "porta dourado"
    },

    "Chaveiros": {
        "preco_padrao": 50.00,
        "reduz_estoque": "chaveiro"
    },
    "Imas de Geladeira": {
        "preco_padrao": 50.00,
        "reduz_estoque": "ima"
    },
    "Enfeites de Natal": {
        "preco_padrao": 50.00,
        "reduz_estoque": "enfeite natal"
    },
    "Globo de Natal": {
        "preco_padrao": 55.00,
        "reduz_estoque": "globo natal"
    },

    "Combo Chaveiro + Enfeite": {
        "preco_padrao": 50.00,
        "reduz_estoque": ["chaveiro", "enfeite natal"]
    },

    "Caneca Branca": {
        "preco_padrao": 45.00,
        "reduz_estoque": "caneca branca"
    },
    "Caneca Coração": {
        "preco_padrao": 55.00,
        "reduz_estoque": "caneca coracao"
    },
    "Caneca Colher": {
        "preco_padrao": 60.00,
        "reduz_estoque": "caneca colher"
    }
}