# Análise local do APK Unitv

O APK de 42 MB não deve ser commitado no repositório. Execute as ferramentas localmente com uma cópia que você tenha direito de analisar.

## Pré-requisitos
- Python 3.10+
- Java 17+
- JADX instalado e disponível como `jadx`
- Apktool instalado e disponível como `apktool`

Referências oficiais:
- https://github.com/skylot/jadx
- https://apktool.org/

## Execução
```bash
python scripts/analyze_unitv_apk.py /caminho/Unitv_v4.14.1_1123_15_07_official.apk --out reports/unitv
```

O script valida o ZIP, calcula SHA-256, inventaria recursos, assets, fontes, bibliotecas nativas e strings de API, e executa:
- `apktool d -f` para decodificar Manifest, recursos e Smali;
- `jadx --show-bad-code` para produzir fontes Java aproximadas e recursos decodificados.

Os diretórios completos de saída são locais e não devem ser versionados. Compartilhe apenas relatórios textuais filtrados e sem tokens/segredos.

## Limitações e segurança
JADX pode não recuperar todo o código original. APKTool gera Smali, não código-fonte Java/Kotlin. O script é estático: não executa o app nem acessa hosts encontrados. Não tenta contornar DRM, autenticação ou proteções de rede.
