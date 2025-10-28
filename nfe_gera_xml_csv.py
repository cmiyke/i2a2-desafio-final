import pandas as pd
import xml.etree.ElementTree as ET
from xml.dom import minidom
import os
import re

def ler_csvs(arquivo_nfe, arquivo_itens):
    """Lê os arquivos CSV de notas fiscais e itens"""
    # Lê os arquivos com encoding ISO-8859-1 (Latin1) e todas as colunas como string
    df_nfe = pd.read_csv(arquivo_nfe, encoding='ISO-8859-1', sep=';', 
                         dtype=str, low_memory=False)
    df_itens = pd.read_csv(arquivo_itens, encoding='ISO-8859-1', sep=';',
                          dtype=str, low_memory=False)
    
    # Remove espaços em branco dos nomes das colunas
    df_nfe.columns = df_nfe.columns.str.strip()
    df_itens.columns = df_itens.columns.str.strip()
    
    # Limpa a chave de acesso removendo apenas espaços e garantindo 44 dígitos
    df_nfe['CHAVE DE ACESSO'] = df_nfe['CHAVE DE ACESSO'].apply(limpar_chave_acesso)
    df_itens['CHAVE DE ACESSO'] = df_itens['CHAVE DE ACESSO'].apply(limpar_chave_acesso)
    
    return df_nfe, df_itens

def limpar_chave_acesso(valor):
    """Limpa e padroniza a chave de acesso"""
    if pd.isna(valor):
        return ''
    
    # Converte para string e remove espaços
    valor_str = str(valor).strip()
    
    # Se já tem 44 dígitos, retorna direto
    if len(valor_str) == 44 and valor_str.isdigit():
        return valor_str
    
    # Remove todos os caracteres não numéricos
    apenas_numeros = re.sub(r'[^\d]', '', valor_str)
    
    # Se ficou com 44 dígitos, retorna
    if len(apenas_numeros) == 44:
        return apenas_numeros
    
    # Se está menor ou maior, pode ser problema de formatação
    # Retorna o que tem para debug
    return apenas_numeros if apenas_numeros else valor_str

def limpar_numero(valor):
    """Remove notação científica e formata números"""
    if pd.isna(valor):
        return ''
    
    # Remove espaços
    valor = str(valor).strip()
    
    # Se está em notação científica (ex: 1,32505E+43)
    if 'E+' in valor.upper() or 'E-' in valor.upper():
        # Substitui vírgula por ponto para conversão
        valor = valor.replace(',', '.')
        try:
            # Converte para float e depois para string sem notação científica
            num = float(valor)
            valor = f'{num:.0f}'
        except:
            pass
    
    # Remove pontos e vírgulas (mantém apenas dígitos)
    valor = re.sub(r'[^\d]', '', valor)
    
    return valor

def extrair_codigo_uf(uf):
    """Retorna o código da UF"""
    codigos = {
        'RO': '11', 'AC': '12', 'AM': '13', 'RR': '14', 'PA': '15', 'AP': '16',
        'TO': '17', 'MA': '21', 'PI': '22', 'CE': '23', 'RN': '24', 'PB': '25',
        'PE': '26', 'AL': '27', 'SE': '28', 'BA': '29', 'MG': '31', 'ES': '32',
        'RJ': '33', 'SP': '35', 'PR': '41', 'SC': '42', 'RS': '43', 'MS': '50',
        'MT': '51', 'GO': '52', 'DF': '53'
    }
    return codigos.get(uf, '13')

def extrair_numero_modelo(modelo_str):
    """Extrai o número do modelo (ex: '55 - NF-E...' -> '55')"""
    match = re.match(r'^(\d+)', str(modelo_str))
    return match.group(1) if match else '55'

def extrair_codigo_indicador(indicador_str):
    """Extrai código do indicador (ex: '1 - CONSUMIDOR FINAL' -> '1')"""
    match = re.match(r'^(\d+)', str(indicador_str))
    return match.group(1) if match else '0'

def extrair_codigo_destino(destino_str):
    """Extrai código do destino (ex: '2 - OPERAÇÃO INTERESTADUAL' -> '2')"""
    match = re.match(r'^(\d+)', str(destino_str))
    return match.group(1) if match else '1'

def formatar_cnpj_cpf(valor):
    """Formata CNPJ ou CPF removendo formatação"""
    if pd.isna(valor):
        return ''
    valor = limpar_numero(valor)
    # Se tem 11 dígitos é CPF, se tem 14 é CNPJ
    return valor.zfill(14) if len(valor) > 11 else valor.zfill(11)

def formatar_valor(valor, decimais=2):
    """Formata valores numéricos para o padrão XML"""
    if pd.isna(valor) or valor == '':
        return "0.00"
    
    # Remove separadores de milhar e troca vírgula por ponto
    valor_str = str(valor).replace('.', '').replace(',', '.')
    
    try:
        return f"{float(valor_str):.{decimais}f}"
    except:
        return "0.00"

def formatar_data(data_str):
    """Formata data para o padrão ISO (YYYY-MM-DDTHH:MM:SS-03:00)"""
    if pd.isna(data_str):
        return ''
    
    # Se já está no formato DD/MM/YYYY HH:MM
    if '/' in str(data_str):
        try:
            partes = str(data_str).split(' ')
            data = partes[0]
            hora = partes[1] if len(partes) > 1 else '00:00'
            
            dia, mes, ano = data.split('/')
            return f"{ano}-{mes.zfill(2)}-{dia.zfill(2)}T{hora}:00-03:00"
        except:
            return ''
    
    return str(data_str)

def criar_xml_nfe(nota, itens):
    """Cria o XML de uma nota fiscal com seus itens"""
    
    chave = nota.get('CHAVE DE ACESSO', '')
    
    # Elemento raiz
    nfe_proc = ET.Element('nfeProc', {
        'versao': '4.00',
        'xmlns': 'http://www.portalfiscal.inf.br/nfe'
    })
    
    # NFe
    nfe = ET.SubElement(nfe_proc, 'NFe', {'xmlns': 'http://www.portalfiscal.inf.br/nfe'})
    
    # infNFe
    inf_nfe = ET.SubElement(nfe, 'infNFe', {
        'versao': '4.00',
        'Id': f"NFe{chave}"
    })
    
    # ide - Identificação da NFe
    ide = ET.SubElement(inf_nfe, 'ide')
    uf_emit = nota.get('UF EMITENTE', 'AM')
    ET.SubElement(ide, 'cUF').text = extrair_codigo_uf(uf_emit)
    ET.SubElement(ide, 'cNF').text = chave[-8:] if len(chave) >= 8 else '00000001'
    ET.SubElement(ide, 'natOp').text = nota.get('NATUREZA DA OPERAÇÃO', '')
    ET.SubElement(ide, 'mod').text = extrair_numero_modelo(nota.get('MODELO', '55'))
    ET.SubElement(ide, 'serie').text = nota.get('SÉRIE', '1')
    ET.SubElement(ide, 'nNF').text = nota.get('NÚMERO', '1')
    ET.SubElement(ide, 'dhEmi').text = formatar_data(nota.get('DATA EMISSÃO', ''))
    ET.SubElement(ide, 'tpNF').text = '1'  # 0=Entrada, 1=Saída
    ET.SubElement(ide, 'idDest').text = extrair_codigo_destino(nota.get('DESTINO DA OPERAÇÃO', '1'))
    ET.SubElement(ide, 'cMunFG').text = '1302603'  # Código de Manaus (ajustar conforme necessário)
    ET.SubElement(ide, 'tpImp').text = '1'  # Formato de impressão DANFE
    ET.SubElement(ide, 'tpEmis').text = '1'  # Tipo de emissão normal
    ET.SubElement(ide, 'cDV').text = chave[-1] if chave else '0'
    ET.SubElement(ide, 'tpAmb').text = '1'  # 1=Produção (ajustar se necessário)
    ET.SubElement(ide, 'finNFe').text = '1'  # 1=NFe normal
    ET.SubElement(ide, 'indFinal').text = extrair_codigo_indicador(nota.get('CONSUMIDOR FINAL', '0'))
    ET.SubElement(ide, 'indPres').text = extrair_codigo_indicador(nota.get('PRESENÇA DO COMPRADOR', '0'))
    ET.SubElement(ide, 'procEmi').text = '0'  # Emissão própria
    ET.SubElement(ide, 'verProc').text = '1.0'
    
    # emit - Emitente
    emit = ET.SubElement(inf_nfe, 'emit')
    cnpj_emit = formatar_cnpj_cpf(nota.get('CPF/CNPJ Emitente', ''))
    ET.SubElement(emit, 'CNPJ').text = cnpj_emit
    ET.SubElement(emit, 'xNome').text = nota.get('RAZÃO SOCIAL EMITENTE', '')
    
    ender_emit = ET.SubElement(emit, 'enderEmit')
    ET.SubElement(ender_emit, 'xLgr').text = 'NÃO INFORMADO'
    ET.SubElement(ender_emit, 'nro').text = 'S/N'
    ET.SubElement(ender_emit, 'xBairro').text = 'NÃO INFORMADO'
    ET.SubElement(ender_emit, 'cMun').text = '1302603'
    ET.SubElement(ender_emit, 'xMun').text = nota.get('MUNICÍPIO EMITENTE', 'MANAUS')
    ET.SubElement(ender_emit, 'UF').text = uf_emit
    ET.SubElement(ender_emit, 'CEP').text = '00000000'
    ET.SubElement(ender_emit, 'cPais').text = '1058'
    ET.SubElement(ender_emit, 'xPais').text = 'BRASIL'
    
    ie_emit = limpar_numero(nota.get('INSCRIÇÃO ESTADUAL EMITENTE', ''))
    ET.SubElement(emit, 'IE').text = ie_emit if ie_emit else 'ISENTO'
    ET.SubElement(emit, 'CRT').text = '3'  # 3=Regime Normal
    
    # dest - Destinatário
    dest = ET.SubElement(inf_nfe, 'dest')
    
    cnpj_dest = formatar_cnpj_cpf(nota.get('CNPJ DESTINATÁRIO', ''))
    if len(cnpj_dest) == 11:
        ET.SubElement(dest, 'CPF').text = cnpj_dest
    else:
        ET.SubElement(dest, 'CNPJ').text = cnpj_dest
    
    ET.SubElement(dest, 'xNome').text = nota.get('NOME DESTINATÁRIO', '')
    
    ender_dest = ET.SubElement(dest, 'enderDest')
    ET.SubElement(ender_dest, 'xLgr').text = 'NÃO INFORMADO'
    ET.SubElement(ender_dest, 'nro').text = 'S/N'
    ET.SubElement(ender_dest, 'xBairro').text = 'NÃO INFORMADO'
    
    uf_dest = nota.get('UF DESTINATÁRIO', 'RR')
    cod_mun_dest = '1400100' if uf_dest == 'RR' else '0000000'
    ET.SubElement(ender_dest, 'cMun').text = cod_mun_dest
    ET.SubElement(ender_dest, 'xMun').text = 'NÃO INFORMADO'
    ET.SubElement(ender_dest, 'UF').text = uf_dest
    ET.SubElement(ender_dest, 'CEP').text = '00000000'
    ET.SubElement(ender_dest, 'cPais').text = '1058'
    ET.SubElement(ender_dest, 'xPais').text = 'BRASIL'
    
    # Indicador IE: 9=Não Contribuinte
    ind_ie = '9' if 'NÃO CONTRIBUINTE' in str(nota.get('INDICADOR IE DESTINATÁRIO', '')).upper() else '1'
    ET.SubElement(dest, 'indIEDest').text = ind_ie
    
    # det - Detalhamento dos itens
    for idx, item in enumerate(itens, start=1):
        det = ET.SubElement(inf_nfe, 'det', {'nItem': str(idx)})
        
        prod = ET.SubElement(det, 'prod')
        ET.SubElement(prod, 'cProd').text = str(item.get('NÚMERO PRODUTO', str(idx)))
        ET.SubElement(prod, 'cEAN').text = 'SEM GTIN'
        ET.SubElement(prod, 'xProd').text = item.get('DESCRIÇÃO DO PRODUTO/SERVIÇO', '')
        
        ncm = limpar_numero(item.get('CÓDIGO NCM/SH', ''))
        ET.SubElement(prod, 'NCM').text = ncm.zfill(8) if ncm else '00000000'
        
        cfop = limpar_numero(item.get('CFOP', ''))
        ET.SubElement(prod, 'CFOP').text = cfop.zfill(4) if cfop else '5102'
        
        ET.SubElement(prod, 'uCom').text = item.get('UNIDADE', 'UN')
        ET.SubElement(prod, 'qCom').text = formatar_valor(item.get('QUANTIDADE', 0), 4)
        ET.SubElement(prod, 'vUnCom').text = formatar_valor(item.get('VALOR UNITÁRIO', 0), 10)
        ET.SubElement(prod, 'vProd').text = formatar_valor(item.get('VALOR TOTAL', 0))
        ET.SubElement(prod, 'cEANTrib').text = 'SEM GTIN'
        ET.SubElement(prod, 'uTrib').text = item.get('UNIDADE', 'UN')
        ET.SubElement(prod, 'qTrib').text = formatar_valor(item.get('QUANTIDADE', 0), 4)
        ET.SubElement(prod, 'vUnTrib').text = formatar_valor(item.get('VALOR UNITÁRIO', 0), 10)
        ET.SubElement(prod, 'indTot').text = '1'
        
        # imposto - Impostos do item (simplificado - ICMS SN102)
        imposto = ET.SubElement(det, 'imposto')
        
        # ICMS - Simples Nacional
        icms = ET.SubElement(imposto, 'ICMS')
        icmssn102 = ET.SubElement(icms, 'ICMSSN102')
        ET.SubElement(icmssn102, 'orig').text = '0'  # 0=Nacional
        ET.SubElement(icmssn102, 'CSOSN').text = '102'  # Simples Nacional sem permissão de crédito
        
        # PIS
        pis = ET.SubElement(imposto, 'PIS')
        pisnt = ET.SubElement(pis, 'PISNT')
        ET.SubElement(pisnt, 'CST').text = '07'  # Operação isenta
        
        # COFINS
        cofins = ET.SubElement(imposto, 'COFINS')
        cofinsnt = ET.SubElement(cofins, 'COFINSNT')
        ET.SubElement(cofinsnt, 'CST').text = '07'  # Operação isenta
    
    # total - Totais da NFe
    total = ET.SubElement(inf_nfe, 'total')
    icms_tot = ET.SubElement(total, 'ICMSTot')
    
    valor_nf = formatar_valor(nota.get('VALOR NOTA FISCAL', 0))
    
    ET.SubElement(icms_tot, 'vBC').text = '0.00'
    ET.SubElement(icms_tot, 'vICMS').text = '0.00'
    ET.SubElement(icms_tot, 'vICMSDeson').text = '0.00'
    ET.SubElement(icms_tot, 'vFCP').text = '0.00'
    ET.SubElement(icms_tot, 'vBCST').text = '0.00'
    ET.SubElement(icms_tot, 'vST').text = '0.00'
    ET.SubElement(icms_tot, 'vFCPST').text = '0.00'
    ET.SubElement(icms_tot, 'vFCPSTRet').text = '0.00'
    ET.SubElement(icms_tot, 'vProd').text = valor_nf
    ET.SubElement(icms_tot, 'vFrete').text = '0.00'
    ET.SubElement(icms_tot, 'vSeg').text = '0.00'
    ET.SubElement(icms_tot, 'vDesc').text = '0.00'
    ET.SubElement(icms_tot, 'vII').text = '0.00'
    ET.SubElement(icms_tot, 'vIPI').text = '0.00'
    ET.SubElement(icms_tot, 'vIPIDevol').text = '0.00'
    ET.SubElement(icms_tot, 'vPIS').text = '0.00'
    ET.SubElement(icms_tot, 'vCOFINS').text = '0.00'
    ET.SubElement(icms_tot, 'vOutro').text = '0.00'
    ET.SubElement(icms_tot, 'vNF').text = valor_nf
    
    # transp - Transporte
    transp = ET.SubElement(inf_nfe, 'transp')
    ET.SubElement(transp, 'modFrete').text = '9'  # 9=Sem frete
    
    # pag - Pagamento
    pag = ET.SubElement(inf_nfe, 'pag')
    det_pag = ET.SubElement(pag, 'detPag')
    ET.SubElement(det_pag, 'tPag').text = '99'  # Outros
    ET.SubElement(det_pag, 'vPag').text = valor_nf
    
    return nfe_proc

def prettify_xml(elem):
    """Formata o XML de forma legível"""
    rough_string = ET.tostring(elem, encoding='utf-8')
    reparsed = minidom.parseString(rough_string)
    return reparsed.toprettyxml(indent="  ", encoding='utf-8').decode('utf-8')

def gerar_xmls(arquivo_nfe, arquivo_itens, pasta_saida='NFE/xmls_gerados'):
    """Gera os arquivos XML das notas fiscais"""
    
    # Cria pasta de saída se não existir
    if not os.path.exists(pasta_saida):
        os.makedirs(pasta_saida)
    
    # Lê os arquivos CSV
    print("Lendo arquivos CSV...")
    df_nfe, df_itens = ler_csvs(arquivo_nfe, arquivo_itens)
    
    print(f"Total de notas: {len(df_nfe)}")
    print(f"Total de itens: {len(df_itens)}")
    print("\nColunas NFe:", list(df_nfe.columns))
    print("Colunas Itens:", list(df_itens.columns))
    
    # Debug: mostra as primeiras chaves de acesso
    print("\n--- DEBUG: Primeiras 5 chaves de acesso ---")
    print("NFe (primeiras 5):")
    for i, chave in enumerate(df_nfe['CHAVE DE ACESSO'].head(5)):
        print(f"  {i+1}. {chave}")
    print("\nItens (primeiras 5):")
    for i, chave in enumerate(df_itens['CHAVE DE ACESSO'].head(5)):
        print(f"  {i+1}. {chave}")
    
    # Verifica se há chaves em comum
    chaves_nfe = set(df_nfe['CHAVE DE ACESSO'].unique())
    chaves_itens = set(df_itens['CHAVE DE ACESSO'].unique())
    chaves_comuns = chaves_nfe.intersection(chaves_itens)
    print(f"\nChaves únicas em NFe: {len(chaves_nfe)}")
    print(f"Chaves únicas em Itens: {len(chaves_itens)}")
    print(f"Chaves em comum: {len(chaves_comuns)}")
    
    if len(chaves_comuns) == 0:
        print("\n⚠️  AVISO: Nenhuma chave de acesso em comum entre os arquivos!")
        print("Verifique se os arquivos estão corretos.")
        return
    
    # Processa cada nota fiscal
    for idx, row in df_nfe.iterrows():
        chave_acesso = row.get('CHAVE DE ACESSO')
        
        if pd.isna(chave_acesso) or chave_acesso == '':
            print(f"Nota {idx + 1}: Chave de acesso não encontrada. Pulando...")
            continue
        
        # Filtra os itens desta nota
        itens_nota = df_itens[df_itens['CHAVE DE ACESSO'] == chave_acesso]
        
        if len(itens_nota) == 0:
            print(f"Nota {chave_acesso}: Nenhum item encontrado. Pulando...")
            continue
        
        # Converte linha para dicionário
        nota_dict = row.to_dict()
        itens_dict = itens_nota.to_dict('records')
        
        # Cria o XML
        try:
            xml_root = criar_xml_nfe(nota_dict, itens_dict)
            xml_string = prettify_xml(xml_root)
            
            # Salva o arquivo
            nome_arquivo = f"{chave_acesso}.xml"
            caminho_arquivo = os.path.join(pasta_saida, nome_arquivo)
            
            with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                f.write(xml_string)
            
            print(f"✓ Gerado: {nome_arquivo} ({len(itens_nota)} itens)")
        
        except Exception as e:
            print(f"✗ Erro ao gerar XML da nota {chave_acesso}: {str(e)}")
            import traceback
            traceback.print_exc()
    
    print(f"\n{'='*60}")
    print(f"Processo concluído! XMLs salvos em: {pasta_saida}")
    print(f"{'='*60}")

if __name__ == '__main__':
    # Configurar os nomes e caminhos dos arquivos ORIGINAIS
    arquivo_nfe = 'NFE/Original_202505_NFe_NotaFiscal.csv'
    arquivo_itens = 'NFE/Original_202505_NFe_NotaFiscalItem.csv'
    
    # Verifica se os arquivos existem
    if not os.path.exists(arquivo_nfe):
        print(f"ERRO: Arquivo não encontrado: {arquivo_nfe}")
        print(f"Procurando em: {os.path.abspath(arquivo_nfe)}")
        print("\nArquivos disponíveis na pasta NFE:")
        if os.path.exists('NFE'):
            for arquivo in os.listdir('NFE'):
                if arquivo.endswith('.csv'):
                    print(f"  - {arquivo}")
        else:
            print("  Pasta NFE não encontrada!")
        exit(1)
    
    if not os.path.exists(arquivo_itens):
        print(f"ERRO: Arquivo não encontrado: {arquivo_itens}")
        exit(1)
    
    # Gerar os XMLs
    gerar_xmls(arquivo_nfe, arquivo_itens)