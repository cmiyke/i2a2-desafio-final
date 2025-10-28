import pandas as pd
import chardet


def detectar_encoding(arquivo):
    """Detecta o encoding do arquivo"""
    with open(arquivo, 'rb') as f:
        resultado = chardet.detect(f.read(100000))
    return resultado['encoding']

def analisar_arquivo(arquivo, nome):
    """Analisa um arquivo CSV e mostra informações sobre as chaves"""
    print(f"\n{'='*70}")
    print(f"Analisando: {nome}")
    print('='*70)
    
    # Detecta encoding
    encoding = detectar_encoding(arquivo)
    print(f"Encoding detectado: {encoding}")
    
    # Tenta ler com diferentes configurações
    tentativas = [
        {'encoding': encoding, 'sep': ';'},
        {'encoding': 'latin1', 'sep': ';'},
        {'encoding': 'utf-8', 'sep': ';'},
        {'encoding': 'cp1252', 'sep': ';'},
        {'encoding': encoding, 'sep': ','},
    ]
    
    df = None
    for config in tentativas:
        try:
            df = pd.read_csv(arquivo, **config, nrows=10, dtype=str)
            print(f"✓ Leitura bem-sucedida com: {config}")
            break
        except Exception as e:
            continue
    
    if df is None:
        print("✗ Não foi possível ler o arquivo com nenhuma configuração")
        return None
    
    # Mostra as colunas
    print(f"\nColunas encontradas ({len(df.columns)}):")
    for i, col in enumerate(df.columns, 1):
        print(f"  {i}. '{col}'")
    
    # Verifica se tem coluna de chave de acesso
    chave_col = None
    for col in df.columns:
        if 'CHAVE' in col.upper() and 'ACESSO' in col.upper():
            chave_col = col
            break
    
    if not chave_col:
        print("\n⚠️  Coluna 'CHAVE DE ACESSO' não encontrada!")
        return config
    
    print(f"\n✓ Coluna de chave encontrada: '{chave_col}'")
    
    # Lê o arquivo completo agora
    df_completo = pd.read_csv(arquivo, **config, dtype=str)
    
    # Analisa as chaves
    print(f"\nAnálise das chaves de acesso:")
    print(f"  Total de registros: {len(df_completo)}")
    print(f"  Chaves únicas: {df_completo[chave_col].nunique()}")
    
    # Mostra as primeiras 10 chaves
    print(f"\n  Primeiras 10 chaves (formato original):")
    for i, chave in enumerate(df_completo[chave_col].head(10), 1):
        tamanho = len(str(chave).replace(' ', '').replace('.', '').replace(',', ''))
        print(f"    {i:2}. {chave} (tamanho: {len(str(chave))}, dígitos: {tamanho})")
    
    # Verifica se tem notação científica
    tem_notacao = df_completo[chave_col].astype(str).str.contains('E\+|E-', regex=True, na=False).any()
    print(f"\n  Contém notação científica (E+/E-)? {'SIM ⚠️' if tem_notacao else 'NÃO ✓'}")
    
    # Verifica tamanhos
    tamanhos = df_completo[chave_col].astype(str).str.len().value_counts().head(5)
    print(f"\n  Distribuição dos tamanhos das chaves:")
    for tamanho, qtd in tamanhos.items():
        print(f"    {tamanho} caracteres: {qtd} registros")
    
    return config

def main():
    print("🔍 DIAGNÓSTICO DE ARQUIVOS CSV - NFe")
    print("="*70)
    
    # Arquivos a analisar
    arquivos = [
        ('NFE/Original_202505_NFe_NotaFiscal.csv', 'Arquivo de Notas Fiscais'),
        ('NFE/Original_202505_NFe_NotaFiscalItem.csv', 'Arquivo de Itens'),
    ]
    
    configs = {}
    for arquivo, nome in arquivos:
        try:
            config = analisar_arquivo(arquivo, nome)
            configs[arquivo] = config
        except FileNotFoundError:
            print(f"\n✗ Arquivo não encontrado: {arquivo}")
        except Exception as e:
            print(f"\n✗ Erro ao analisar {arquivo}: {str(e)}")
    
    print("\n" + "="*70)
    print("RESUMO E RECOMENDAÇÕES")
    print("="*70)
    
    if configs:
        print("\nConfigurações de leitura recomendadas:")
        for arquivo, config in configs.items():
            if config:
                print(f"\n{arquivo}:")
                print(f"  encoding: {config['encoding']}")
                print(f"  separador: {config['sep']}")
    
    print("\n💡 Próximos passos:")
    print("  1. Se as chaves estão em notação científica, o CSV foi salvo incorretamente")
    print("  2. Se as chaves têm 44 dígitos, podemos gerar os XMLs")
    print("  3. Compartilhe o resultado desta análise para continuarmos")

if __name__ == '__main__':
    # Instalar chardet se necessário: pip install chardet
    try:
        main()
    except ImportError:
        print("⚠️  Instale a biblioteca chardet: pip install chardet")