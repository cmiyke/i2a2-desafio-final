import xml.etree.ElementTree as ET
from xml.dom import minidom
import random
from datetime import datetime, timedelta
import os

# ==============================================================================
# 1. DADOS DE ENTRADA (MOCK DATA)
# ==============================================================================

# Lista de 50 Pessoas Físicas (Do seu primeiro request)
# Estrutura: [Nome, CPF, Logradouro, Número, Bairro, CEP, UF, Município, cMun]
PESSOAS_FISICAS = [
    ["Ana Beatriz Silva", "11122233345", "Rua das Flores", "125", "Centro", "85801001", "PR", "Cascavel", "4104808"],
    ["Bruno Santos Lima", "22233344456", "Av. Brasil", "879", "Liberdade", "01504000", "SP", "Sao Paulo", "3550308"],
    ["Carla Mendes Souza", "33344455567", "Alameda das Rosas", "45", "Vila Nova", "90220021", "RS", "Porto Alegre", "4314902"],
    ["Daniel Oliveira Costa", "44455566678", "Travessa da Se", "1021", "Jardim Botanico", "22461000", "RJ", "Rio de Janeiro", "3304557"],
    ["Elisa Ferreira Rocha", "55566677789", "Estrada do Sol", "147", "Lagoa", "40296710", "BA", "Salvador", "2927408"],
    ["Fabio Gomes Pereira", "66677788890", "Rua Sete de Setembro", "58", "Centro", "30130007", "MG", "Belo Horizonte", "3106200"],
    ["Gabriela Alves Nunes", "77788899901", "Rua das Acacias", "2055", "Boa Viagem", "51020001", "PE", "Recife", "2611606"],
    ["Hugo Vieira Castro", "88899900012", "Av. Beira Mar", "310", "Meireles", "60165150", "CE", "Fortaleza", "2304400"],
    ["Ingrid Ribeiro Melo", "99900011123", "Quadra Sul", "15", "Asa Sul", "70351000", "DF", "Brasilia", "5300108"],
    ["Joao Paulo Teixeira", "00011122234", "Rua do Comercio", "987", "Nazare", "66050030", "PA", "Belem", "1501402"],
    ["Katia Regina Silva", "11223344567", "Rua da Paz", "500", "Centro", "80020000", "PR", "Curitiba", "4106903"],
    ["Lucas Henrique Barros", "22334455678", "Av. Paulista", "1800", "Bela Vista", "01311200", "SP", "Sao Paulo", "3550308"],
    ["Marina Vasconcelos", "33445566789", "Rua da Gloria", "77", "Gloria", "20241180", "RJ", "Rio de Janeiro", "3304557"],
    ["Nelson Martins Pires", "44556677890", "Rua do Principe", "10", "Centro", "89201000", "SC", "Joinville", "4209102"],
    ["Olivia Mendes Braga", "55667788901", "Rua Pernambuco", "321", "Boa Esperanca", "38407170", "MG", "Uberlandia", "3170206"],
    ["Pedro Rocha Neto", "66778899012", "Rua Bahia", "201", "Centro", "79002071", "MS", "Campo Grande", "5002704"],
    ["Renata Correia Dias", "77889900123", "Rua das Laranjeiras", "155", "Horto Florestal", "13480000", "SP", "Limeira", "3527106"],
    ["Sergio Lima Filho", "88990011234", "Rua da Alfandega", "400", "Centro", "69005001", "AM", "Manaus", "1302603"],
    ["Tatiana Alves Pinto", "99001122345", "Av. Teresina", "90", "Renascenca", "64017000", "PI", "Teresina", "2211001"],
    ["Ulysses Sousa Melo", "00112233456", "Rua Sao Bento", "100", "Centro", "87013000", "PR", "Maringa", "4113805"],
    ["Valeria Reis Costa", "12345678901", "Av. Parana", "303", "Vila A", "85857050", "PR", "Foz do Iguacu", "4107505"],
    ["Wilson Teixeira Leal", "23456789012", "Rua dos Coqueiros", "510", "Pituba", "41830000", "BA", "Salvador", "2927408"],
    ["Xenia Fontes Sales", "34567890123", "Rua Goias", "12", "Centro", "74000010", "GO", "Goiania", "5208707"],
    ["Yara Motta Pires", "45678901234", "Av. Ibirapuera", "40", "Moema", "04028000", "SP", "Sao Paulo", "3550308"],
    ["Zeca Camargo Silva", "56789012345", "Rua Piaui", "777", "Higienopolis", "01241001", "SP", "Sao Paulo", "3550308"],
    ["Alice Bernardes", "67890123456", "Rua do Ouro", "99", "Savassi", "30130170", "MG", "Belo Horizonte", "3106200"],
    ["Benicio Ramos", "78901234567", "Av. Atlantica", "2000", "Copacabana", "22070010", "RJ", "Rio de Janeiro", "3304557"],
    ["Celina Duarte", "89012345678", "Rua dos Holandeses", "350", "Ponta D'Areia", "65095640", "MA", "Sao Luis", "2111300"],
    ["Davi Eneas", "90123456789", "Av. Ceara", "1500", "Centro", "78005370", "MT", "Cuiaba", "5103403"],
    ["Erica Freitas", "01234567890", "Rua Padre Eustaquio", "60", "Padre Eustaquio", "30720020", "MG", "Belo Horizonte", "3106200"],
    ["Flavio Guerra", "12300045678", "Rua da Alfandega", "111", "Centro", "20070000", "RJ", "Rio de Janeiro", "3304557"],
    ["Helena Improta", "23450067890", "Rua do Sol", "880", "Centro", "59020460", "RN", "Natal", "2408102"],
    ["Igor Justino", "34560089012", "Av. Alberto Torres", "1450", "Imbetiba", "27913060", "RJ", "Macae", "3302403"],
    ["Julia Leite", "45670001234", "Rua Rio Grande do Sul", "22", "Santo Antonio", "86060570", "PR", "Londrina", "4113706"],
    ["Kleber Moura", "56780023456", "Rua Acre", "555", "Bairro Novo", "50730040", "PE", "Recife", "2611606"],
    ["Laura Nunes", "67890045678", "Rua Equador", "50", "Petropolis", "59012550", "RN", "Natal", "2408102"],
    ["Marcos Osorio", "78900067890", "Av. Mato Grosso", "135", "Centro", "79002070", "MS", "Campo Grande", "5002704"],
    ["Natalia Prado", "89010089012", "Rua Uruguai", "30", "Ponta Negra", "59090120", "RN", "Natal", "2408102"],
    ["Osvaldo Quintela", "90120001234", "Rua Venezuela", "110", "Vila Mariana", "04119000", "SP", "Sao Paulo", "3550308"],
    ["Paula Ribeiro", "01230023456", "Rua Argentina", "70", "Centro", "95020180", "RS", "Caxias do Sul", "4305108"],
    ["Ricardo Soares", "12340045678", "Av. Chile", "250", "Centro", "20031170", "RJ", "Rio de Janeiro", "3304557"],
    ["Sandra Toledo", "23450067890", "Rua Bolivia", "95", "Bairro Industrial", "32210200", "MG", "Contagem", "3118601"],
    ["Thiago Uzeda", "34560089012", "Rua Colombia", "1200", "Lago Sul", "71600000", "DF", "Brasilia", "5300108"],
    ["Vera Vasconcelos", "45670001234", "Av. Peru", "44", "Tirol", "59015000", "RN", "Natal", "2408102"],
    ["Wagner Xavier", "56780023456", "Rua Equador", "50", "Petropolis", "59012550", "RN", "Natal", "2408102"],
    ["Yasmin Zafra", "67890045678", "Rua Mexico", "300", "Aldeota", "60135000", "CE", "Fortaleza", "2304400"],
    ["Agata Oliveira", "78900067890", "Av. Panama", "780", "Centro", "57020000", "AL", "Maceio", "2704302"],
    ["Bernardo Queiroz", "89010089012", "Rua Jamaica", "150", "Jatiuca", "57036000", "AL", "Maceio", "2704302"],
    ["Camila Rodrigues", "90120001234", "Rua Haiti", "22", "Farolandia", "49032010", "SE", "Aracaju", "2800308"],
    ["Douglas Tavares", "01230023456", "Rua Cuba", "1001", "Grageru", "49027010", "SE", "Aracaju", "2800308"],
]

# Lista de Itens de Supermercado Fictícios (50 ITENS)
# Estrutura: [Código Produto, Descrição, NCM, Unidade, Valor Unitário]
ITENS_SUPERMERCADO = [
    # 1. Básicos
    ["1001", "Arroz Tio Zeca 5kg", "10063090", "UN", 19.90],
    ["1002", "Feijao Preto Tipo 1 1kg", "07133399", "UN", 8.50],
    ["1003", "Oleo de Soja 900ml", "15079011", "UN", 6.25],
    ["1004", "Leite Integral UHT 1L", "04012010", "UN", 4.99],
    ["1005", "Cafe Torrado e Moido 500g", "09012100", "UN", 12.00],
    ["1006", "Acucar Refinado 1kg", "17019900", "UN", 4.10],
    ["1007", "Sal Refinado 1kg", "25010020", "UN", 2.50],
    ["1008", "Farinha de Trigo 1kg", "11010010", "UN", 4.90],

    # 2. Mercearia
    ["2001", "Macarrao Espaguete 500g", "19021900", "UN", 3.50],
    ["2002", "Molho de Tomate Tradicional 340g", "20029090", "UN", 2.80],
    ["2003", "Pao de Forma Tradicional", "19059090", "UN", 7.99],
    ["2004", "Queijo Mussarela Fatiado 150g", "04061010", "UN", 9.50],
    ["2005", "Biscoito Cream Cracker 200g", "19053100", "UN", 3.99],
    ["2006", "Geleia de Morango 300g", "20079910", "UN", 10.50],
    ["2007", "Atum Solido em Oleo 170g", "16041410", "UN", 8.90],
    ["2008", "Maionese Tradicional 500g", "21039021", "UN", 7.50],

    # 3. Congelados e Carnes
    ["3001", "Carne Bovina Acem (Embalado)", "02013000", "KG", 35.00],
    ["3002", "Peito de Frango Congelado (Bandeja)", "02071400", "KG", 15.00],
    ["3003", "Ovos Brancos Duzia", "04071100", "UN", 10.00],
    ["3004", "Linguica Suina para Churrasco", "16010000", "KG", 24.90],
    ["3005", "Pao de Queijo Congelado 400g", "19012000", "UN", 13.90],

    # 4. Limpeza e Higiene
    ["4001", "Detergente Liquido Neutro 500ml", "34022000", "UN", 1.99],
    ["4002", "Sabao em Po Acao Total 1kg", "34029010", "UN", 11.50],
    ["4003", "Papel Higienico Folha Dupla 12un", "48181000", "UN", 18.00],
    ["4004", "Creme Dental Mentolado 90g", "33061000", "UN", 3.99],
    ["4005", "Agua Sanitaria 1L", "28289011", "UN", 5.50],
    ["4006", "Sabonete Barra Leve 4 Pague 3", "34011190", "UN", 8.90],
    ["4007", "Shampoo Cabelos Normais 300ml", "33051000", "UN", 15.90],
    ["4008", "Desodorante Aerosol 150ml", "33072010", "UN", 12.50],

    # 5. Bebidas
    ["5001", "Cerveja Lager 350ml (Pack 12)", "22030000", "UN", 45.00],
    ["5002", "Refrigerante Cola 2L", "22021000", "UN", 8.50],
    ["5003", "Agua Mineral Sem Gas 1,5L", "22011000", "UN", 2.20],
    ["5004", "Suco Concentrado de Laranja 1L", "20093100", "UN", 14.50],
    ["5005", "Vinho Tinto Suave 750ml", "22042911", "UN", 25.00],

    # 6. Hortifrúti (por KG ou UN)
    ["6001", "Banana Prata", "08039000", "KG", 5.99],
    ["6002", "Maca Gala", "08081000", "KG", 8.90],
    ["6003", "Tomate Italiano", "07020000", "KG", 4.50],
    ["6004", "Batata Inglesa", "07019000", "KG", 3.80],
    ["6005", "Cebola Roxa", "07031019", "KG", 6.20],
    ["6006", "Alface Americana", "07051900", "UN", 3.00],
    ["6007", "Laranja Pera", "08051100", "KG", 2.99],
    ["6008", "Limao Taiti", "08055000", "KG", 4.15],
    ["6009", "Pimentao Verde", "07096000", "KG", 7.50],

    # 7. Diversos
    ["7001", "Pilhas Alcalinas AA (4un)", "85065090", "UN", 22.90],
    ["7002", "Fosforo Caixa c/ 10", "36050000", "UN", 2.50],
    ["7003", "Vassoura de Piacava", "96039000", "UN", 19.90],
    ["7004", "Guardanapo Papel 50un", "48237000", "UN", 3.10],
    ["7005", "Saco de Lixo 50L (10un)", "39249000", "UN", 8.50],
    ["7006", "Racao para Caes Adultos 1kg", "23091000", "UN", 15.50],
    ["7007", "Revista Semanal", "49029000", "UN", 12.00],
    ["7008", "Isqueiro Recarregavel", "96131000", "UN", 6.00],
    ["7009", "Gelo Filtrado 5kg", "22011000", "UN", 10.00],
    ["7010", "Flores (Vaso Pequeno)", "06031900", "UN", 29.90],
]

# Dados do Emitente (Supermercado Fictício)
EMITENTE = {
    "CNPJ": "12345678000199",
    "xNome": "SUPERMERCADO FICCAO LTDA",
    "xFant": "SUPRIMAIS",
    "IE": "123456789",
    "CNAE": "4711302",
    "CRT": "1", # Regime Normal
    "xLgr": "Av. Central", "nro": "1500", "xBairro": "Industrial",
    "cMun": "4106903", "xMun": "Curitiba", "UF": "PR", "CEP": "80020000", "cPais": "1058", "xPais": "BRASIL"
}


# ==============================================================================
# 2. FUNÇÕES AUXILIARES
# ==============================================================================

def generate_random_date(month, year):
    """Gera uma data aleatória dentro do mês/ano especificado."""
    start_date = datetime(year, month, 1, 9, 0, 0)
    # Garante que não ultrapasse o último dia do mês
    if month == 12:
        end_date = datetime(year + 1, 1, 1) - timedelta(seconds=1)
    else:
        end_date = datetime(year, month + 1, 1) - timedelta(seconds=1)

    time_diff = end_date - start_date
    random_seconds = random.randint(0, int(time_diff.total_seconds()))
    return start_date + timedelta(seconds=random_seconds)

def generate_nfe_key(uf_code, nfe_number, date_time):
    """Simula a geração da chave de acesso (simplificada)."""
    # A chave completa tem 44 dígitos
    # cUF (2), AAMM (4), CNPJ (14), mod (2), serie (3), nNF (9), tpEmis (1), cNF (8), cDV (1)
    
    # 1. cUF + AAMM
    start = f"{uf_code}{date_time.strftime('%y%m')}"
    # 2. CNPJ
    cnpj_part = EMITENTE['CNPJ'].replace('.', '').replace('/', '').replace('-', '')
    # 3. mod + serie + nNF
    nfe_part = f"55001{str(nfe_number).zfill(9)}"
    # 4. tpEmis (1)
    emis_part = "1"
    # 5. cNF (8) - Código Numérico Aleatório
    cnf = str(random.randint(10000000, 99999999)) 
    # 6. cDV (1) - Dígito Verificador (Simulado)
    cdv = str(random.randint(0, 9)) 

    chave_43_digits = start + cnpj_part + nfe_part + emis_part + cnf
    chave_acesso = chave_43_digits + cdv
    
    return chave_acesso, cdv, cnf


def format_value(value):
    """Formata valor para o padrão XML (2 casas decimais, ponto como separador)."""
    return f"{value:.2f}"

def escape_xml(text):
    """Escapa caracteres especiais para XML."""
    if text is None:
        return ""
    text = str(text)
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")
    text = text.replace('"', "&quot;")
    text = text.replace("'", "&apos;")
    return text

# ==============================================================================
# 3. FUNÇÃO PRINCIPAL DE GERAÇÃO DO XML
# ==============================================================================

def create_nfe_xml(nfe_number, dest_data, date_time, products_bought):
    """
    Cria o objeto XML da NF-e (Modelo 55)
    """
    
    # Namespace Padrão
    NS = "http://www.portalfiscal.inf.br/nfe"
    
    # Chave e Dígito Verificador (Simulados)
    UF_EMITENTE = 41 # PR
    chave_acesso, cDV, cNF = generate_nfe_key(UF_EMITENTE, nfe_number, date_time)
    
    # ------------------------------------------------------------------
    # 3.1. <nfeProc> e <NFe>
    # ------------------------------------------------------------------
    nfeProc = ET.Element(f"{{{NS}}}nfeProc", versao="4.00")
    NFe = ET.SubElement(nfeProc, f"{{{NS}}}NFe")
    infNFe = ET.SubElement(NFe, f"{{{NS}}}infNFe", Id=f"NFe{chave_acesso}", versao="4.00")
    
    # ------------------------------------------------------------------
    # 3.2. <ide> - Identificação da NF-e
    # ------------------------------------------------------------------
    ide = ET.SubElement(infNFe, f"{{{NS}}}ide")
    ET.SubElement(ide, f"{{{NS}}}cUF").text = str(UF_EMITENTE)
    ET.SubElement(ide, f"{{{NS}}}cNF").text = cNF
    ET.SubElement(ide, f"{{{NS}}}natOp").text = "VENDA CONSUMIDOR FINAL"
    ET.SubElement(ide, f"{{{NS}}}mod").text = "55"
    ET.SubElement(ide, f"{{{NS}}}serie").text = "1"
    ET.SubElement(ide, f"{{{NS}}}nNF").text = str(nfe_number)
    # Formato AAAA-MM-DDThh:mm:ssTZD
    ET.SubElement(ide, f"{{{NS}}}dhEmi").text = date_time.strftime("%Y-%m-%dT%H:%M:%S-03:00")
    ET.SubElement(ide, f"{{{NS}}}tpNF").text = "1" # Saída
    ET.SubElement(ide, f"{{{NS}}}idDest").text = "1" # Operação Interna
    ET.SubElement(ide, f"{{{NS}}}cMunFG").text = EMITENTE['cMun']
    ET.SubElement(ide, f"{{{NS}}}tpImp").text = "1" # Retrato
    ET.SubElement(ide, f"{{{NS}}}tpEmis").text = "1" # Normal
    ET.SubElement(ide, f"{{{NS}}}cDV").text = cDV
    ET.SubElement(ide, f"{{{NS}}}tpAmb").text = "2" # Homologação/Teste
    ET.SubElement(ide, f"{{{NS}}}finNFe").text = "1" # Normal
    ET.SubElement(ide, f"{{{NS}}}indFinal").text = "1" # Consumidor Final
    ET.SubElement(ide, f"{{{NS}}}indPres").text = "1" # Operação Presencial
    ET.SubElement(ide, f"{{{NS}}}procEmi").text = "0"
    ET.SubElement(ide, f"{{{NS}}}verProc").text = "1.0"
    
    # ------------------------------------------------------------------
    # 3.3. <emit> - Emitente (Supermercado)
    # ------------------------------------------------------------------
    emit = ET.SubElement(infNFe, f"{{{NS}}}emit")
    ET.SubElement(emit, f"{{{NS}}}CNPJ").text = EMITENTE['CNPJ']
    ET.SubElement(emit, f"{{{NS}}}xNome").text = EMITENTE['xNome']
    
    enderEmit = ET.SubElement(emit, f"{{{NS}}}enderEmit")
    ET.SubElement(enderEmit, f"{{{NS}}}xLgr").text = EMITENTE['xLgr']
    ET.SubElement(enderEmit, f"{{{NS}}}nro").text = EMITENTE['nro']
    ET.SubElement(enderEmit, f"{{{NS}}}xBairro").text = EMITENTE['xBairro']
    ET.SubElement(enderEmit, f"{{{NS}}}cMun").text = EMITENTE['cMun']
    ET.SubElement(enderEmit, f"{{{NS}}}xMun").text = EMITENTE['xMun']
    ET.SubElement(enderEmit, f"{{{NS}}}UF").text = EMITENTE['UF']
    ET.SubElement(enderEmit, f"{{{NS}}}CEP").text = EMITENTE['CEP']
    ET.SubElement(enderEmit, f"{{{NS}}}cPais").text = EMITENTE['cPais']
    ET.SubElement(enderEmit, f"{{{NS}}}xPais").text = EMITENTE['xPais']
    
    ET.SubElement(emit, f"{{{NS}}}IE").text = EMITENTE['IE']
    ET.SubElement(emit, f"{{{NS}}}CRT").text = EMITENTE['CRT']
    
    # ------------------------------------------------------------------
    # 3.4. <dest> - Destinatário (Pessoa Física)
    # ------------------------------------------------------------------
    dest = ET.SubElement(infNFe, f"{{{NS}}}dest")
    ET.SubElement(dest, f"{{{NS}}}CPF").text = dest_data[1] # CPF
    ET.SubElement(dest, f"{{{NS}}}xNome").text = dest_data[0] # Nome
    
    enderDest = ET.SubElement(dest, f"{{{NS}}}enderDest")
    ET.SubElement(enderDest, f"{{{NS}}}xLgr").text = dest_data[2] # Logradouro
    ET.SubElement(enderDest, f"{{{NS}}}nro").text = dest_data[3] # Número
    ET.SubElement(enderDest, f"{{{NS}}}xBairro").text = dest_data[4] # Bairro
    ET.SubElement(enderDest, f"{{{NS}}}cMun").text = dest_data[8] # cMun
    ET.SubElement(enderDest, f"{{{NS}}}xMun").text = dest_data[7] # Município
    ET.SubElement(enderDest, f"{{{NS}}}UF").text = dest_data[6] # UF
    ET.SubElement(enderDest, f"{{{NS}}}CEP").text = dest_data[5] # CEP
    ET.SubElement(enderDest, f"{{{NS}}}cPais").text = "1058"
    ET.SubElement(enderDest, f"{{{NS}}}xPais").text = "BRASIL"
    
    ET.SubElement(dest, f"{{{NS}}}indIEDest").text = "9" # Não Contribuinte
    
    # ------------------------------------------------------------------
    # 3.5. <det> - Detalhes dos Produtos
    # ------------------------------------------------------------------
    total_produtos = 0.0
    for i, (prod_code, qtd) in enumerate(products_bought.items()):
        
        # Busca dados do item
        item_data = next((item for item in ITENS_SUPERMERCADO if item[0] == prod_code), None)
        if not item_data: continue

        v_unitario = item_data[4]
        v_produto = v_unitario * qtd
        total_produtos += v_produto
        
        det = ET.SubElement(infNFe, f"{{{NS}}}det", nItem=str(i + 1))
        
        # Detalhes do Produto
        prod = ET.SubElement(det, f"{{{NS}}}prod")
        ET.SubElement(prod, f"{{{NS}}}cProd").text = prod_code
        ET.SubElement(prod, f"{{{NS}}}cEAN").text = "SEM GTIN"
        ET.SubElement(prod, f"{{{NS}}}xProd").text = item_data[1]
        ET.SubElement(prod, f"{{{NS}}}NCM").text = item_data[2]
        ET.SubElement(prod, f"{{{NS}}}CFOP").text = "5102" # Venda de mercadoria adquirida ou recebida de terceiros
        ET.SubElement(prod, f"{{{NS}}}uCom").text = item_data[3]
        ET.SubElement(prod, f"{{{NS}}}qCom").text = format_value(qtd)
        ET.SubElement(prod, f"{{{NS}}}vUnCom").text = format_value(v_unitario)
        ET.SubElement(prod, f"{{{NS}}}vProd").text = format_value(v_produto)
        ET.SubElement(prod, f"{{{NS}}}cEANTrib").text = "SEM GTIN"
        ET.SubElement(prod, f"{{{NS}}}uTrib").text = item_data[3]
        ET.SubElement(prod, f"{{{NS}}}qTrib").text = format_value(qtd)
        ET.SubElement(prod, f"{{{NS}}}vUnTrib").text = format_value(v_unitario)

        # Impostos Simplificados (ICMS Simples Nacional - CSOSN 102 - Não Tributada)
        imposto = ET.SubElement(det, f"{{{NS}}}imposto")
        ICMS = ET.SubElement(imposto, f"{{{NS}}}ICMS")
        ICMSSN102 = ET.SubElement(ICMS, f"{{{NS}}}ICMSSN102")
        ET.SubElement(ICMSSN102, f"{{{NS}}}orig").text = "0"
        ET.SubElement(ICMSSN102, f"{{{NS}}}CSOSN").text = "102"
        
        # IPI (Não Incide)
        IPI = ET.SubElement(imposto, f"{{{NS}}}IPI")
        IPINT = ET.SubElement(IPI, f"{{{NS}}}IPINT")
        ET.SubElement(IPINT, f"{{{NS}}}CST").text = "53" # Saída Não Tributada

        # PIS e COFINS (Simplificados)
        PIS = ET.SubElement(imposto, f"{{{NS}}}PIS")
        PISSN = ET.SubElement(PIS, f"{{{NS}}}PISSN")
        ET.SubElement(PISSN, f"{{{NS}}}CST").text = "49"
        
        COFINS = ET.SubElement(imposto, f"{{{NS}}}COFINS")
        COFINSSN = ET.SubElement(COFINS, f"{{{NS}}}COFINSSN")
        ET.SubElement(COFINSSN, f"{{{NS}}}CST").text = "49"

    # ------------------------------------------------------------------
    # 3.6. <total> - Totais da NF-e
    # ------------------------------------------------------------------
    total_nota = round(total_produtos, 2)
    
    total = ET.SubElement(infNFe, f"{{{NS}}}total")
    ICMSTot = ET.SubElement(total, f"{{{NS}}}ICMSTot")
    ET.SubElement(ICMSTot, f"{{{NS}}}vBC").text = "0.00"
    ET.SubElement(ICMSTot, f"{{{NS}}}vICMS").text = "0.00"
    ET.SubElement(ICMSTot, f"{{{NS}}}vICMSDeson").text = "0.00"
    ET.SubElement(ICMSTot, f"{{{NS}}}vBCST").text = "0.00"
    ET.SubElement(ICMSTot, f"{{{NS}}}vST").text = "0.00"
    ET.SubElement(ICMSTot, f"{{{NS}}}vProd").text = format_value(total_produtos)
    ET.SubElement(ICMSTot, f"{{{NS}}}vFrete").text = "0.00"
    ET.SubElement(ICMSTot, f"{{{NS}}}vSeg").text = "0.00"
    ET.SubElement(ICMSTot, f"{{{NS}}}vDesc").text = "0.00"
    ET.SubElement(ICMSTot, f"{{{NS}}}vII").text = "0.00"
    ET.SubElement(ICMSTot, f"{{{NS}}}vIPI").text = "0.00"
    ET.SubElement(ICMSTot, f"{{{NS}}}vPIS").text = "0.00"
    ET.SubElement(ICMSTot, f"{{{NS}}}vCOFINS").text = "0.00"
    ET.SubElement(ICMSTot, f"{{{NS}}}vOutro").text = "0.00"
    ET.SubElement(ICMSTot, f"{{{NS}}}vNF").text = format_value(total_nota)
    
    # ------------------------------------------------------------------
    # 3.7. <transp> - Transporte (Sem Transportadora)
    # ------------------------------------------------------------------
    transp = ET.SubElement(infNFe, f"{{{NS}}}transp")
    ET.SubElement(transp, f"{{{NS}}}modFrete").text = "9" # Sem Ocorrência de Transporte

    # ------------------------------------------------------------------
    # 3.8. <pag> - Pagamento (Simples)
    # ------------------------------------------------------------------
    pag = ET.SubElement(infNFe, f"{{{NS}}}pag")
    detPag = ET.SubElement(pag, f"{{{NS}}}detPag")
    ET.SubElement(detPag, f"{{{NS}}}tPag").text = "01" # Dinheiro (Para simplificar)
    ET.SubElement(detPag, f"{{{NS}}}vPag").text = format_value(total_nota)

    # ------------------------------------------------------------------
    # 3.9. <infCpl> - Informações Adicionais (Opcional)
    # ------------------------------------------------------------------
    infAdic = ET.SubElement(infNFe, f"{{{NS}}}infAdic")
    ET.SubElement(infAdic, f"{{{NS}}}infCpl").text = "Simulacao de Nota Fiscal Eletronica para estudo de mercado. Nao possui validade fiscal."
    
    # ------------------------------------------------------------------
    # 3.10. Formatação e Retorno
    # ------------------------------------------------------------------
    # Registra o namespace padrão
    ET.register_namespace('', NS)
    
    # Converte para string XML
    xml_str = ET.tostring(nfeProc, encoding='unicode', method='xml')
    
    # Beautify (indentação) do XML
    dom = minidom.parseString(xml_str.encode('utf-8'))
    pretty_xml = dom.toprettyxml(indent="  ", encoding="utf-8")

    return pretty_xml, chave_acesso, total_nota

# ==============================================================================
# 4. GERAÇÃO DOS LOTES (600 ARQUIVOS)
# ==============================================================================

def generate_simulation_files():
    """Gera os 600 arquivos XML aleatórios."""
    
    # Configurações do Lote
    MESES = [(1, 2025), (2, 2025), (3, 2025)]
    NFES_POR_MES = 50
    NF_INICIAL = 1000 # Número inicial fictício da NF
    
    # Cria diretório de saída
    OUTPUT_DIR = "nfe_simulacao_supermercado"
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    nfe_counter = NF_INICIAL

    print(f"Total de itens disponiveis para venda: {len(ITENS_SUPERMERCADO)}")

    for month, year in MESES:
        mes_nome = datetime(year, month, 1).strftime("%b").upper()
        
        print(f"\n--- Gerando {NFES_POR_MES} NF-e para {mes_nome}/{year} ---")
        
        for i in range(NFES_POR_MES):
            
            # 1. Seleciona Destinatário Aleatório
            dest_data = random.choice(PESSOAS_FISICAS)
            
            # 2. Gera Data Aleatória
            date_time = generate_random_date(month, year)
            
            # 3. Seleciona Itens e Quantidades Aleatórias (5 a 15 itens)
            num_items = random.randint(5, 15)
            
            # Escolhe 'num_items' produtos únicos
            selected_items = random.sample(ITENS_SUPERMERCADO, num_items)
            
            products_bought = {}
            for item in selected_items:
                prod_code = item[0]
                unit = item[3]
                
                # Simula a quantidade com base na unidade de medida (Unit/Kg)
                if prod_code in ["5001", "5005"]: # Cerveja/Vinho (chance de packs)
                    qtd = random.choices([1, 2, 6, 12], weights=[70, 20, 5, 5], k=1)[0]
                elif unit == "KG": # Produtos por peso (Hortifrúti e Carnes)
                    # Simula peso entre 0.5kg e 3.5kg
                    qtd = round(random.uniform(0.5, 3.5), 2)
                else: # Unidades
                    qtd = random.choices([1, 2, 3, 4], weights=[60, 25, 10, 5], k=1)[0]
                
                products_bought[prod_code] = qtd

            # 4. Cria e Salva o XML
            try:
                xml_content, chave_acesso, total_nota = create_nfe_xml(nfe_counter, dest_data, date_time, products_bought)
                
                file_name = f"NFE_{chave_acesso}.xml"
                file_path = os.path.join(OUTPUT_DIR, file_name)
                
                with open(file_path, "wb") as f:
                    f.write(xml_content)
                    
                print(f"  Gerado NF {nfe_counter} ({dest_data[0]}) - R${total_nota:.2f} -> {file_name}")
            
            except Exception as e:
                print(f"  ERRO ao gerar NF {nfe_counter}: {str(e)}")
                continue

            nfe_counter += 1
            
    total_gerado = nfe_counter - NF_INICIAL
    print(f"\nProcesso concluido. {total_gerado} arquivos XML gerados na pasta '{OUTPUT_DIR}'.")
    print("Simulacao finalizada com sucesso!")

# Executa a função de geração
if __name__ == "__main__":
    generate_simulation_files()