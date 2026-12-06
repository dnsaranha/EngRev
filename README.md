# EngRev — Android Reverse Engineering Toolkit

Toolkit para análise estática de APKs Android e captura dinâmica autorizada de tráfego HTTP/HTTPS.

## Fundação implementada

- Interface web FastAPI para upload e análise de APK.
- CLI para análise local.
- Extração de URLs e indicadores de segredos em arquivos do pacote.
- Decodificação opcional de AndroidManifest.xml com Apktool.
- Coleta de permissões, componentes exportados e configurações de segurança.
- Add-on mitmproxy para registrar metadados de fluxos em JSONL.
- Helpers ADB para configurar/remover proxy de dispositivo de teste.
- Testes unitários e Dockerfile.

Os resultados são indicadores de triagem, não prova conclusiva de vulnerabilidade.

## Instalação

Python 3.11+; para análise completa instale também Apktool, Android Platform Tools e mitmproxy.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[analysis,traffic,dev]"
```

## Interface web

```bash
uvicorn engrev.web:app --reload
```

Abra http://127.0.0.1:8000. Health check: /health.

## CLI

```bash
engrev analyze ./aplicativo.apk --output reports/analysis.json
pytest
```

## Captura dinâmica autorizada

O add-on fica em engrev/traffic.py. A captura pode ser iniciada por engrev.capture.start_capture(). Configure o aparelho/emulador de laboratório para usar o IP e a porta do proxy, gere tráfego e examine o JSONL configurado. Remova o proxy ao terminar.

A descriptografia TLS exige que o aplicativo/ambiente de teste confie no CA de teste do mitmproxy. Certificate pinning pode impedir a inspeção; o EngRev não desativa nem contorna pinning. Nesse caso, registre a limitação e utilize uma build de teste autorizada.

## Segurança

Use somente APKs, dispositivos, contas e redes próprios ou com autorização expressa. Cabeçalhos e URLs capturados podem conter dados sensíveis; proteja os relatórios. Não publique APKs confidenciais, tokens, certificados privados ou keystores no Git.

## Próximas etapas

- Análise DEX com Androguard e mapeamento de APIs sensíveis.
- Parser de Manifest binário e recursos.
- Sessões de captura gerenciadas pela interface.
- Correlação de endpoints estáticos e tráfego observado.
- Relatórios HTML/PDF com evidências e recomendações.
- Testes de integração com APK de laboratório e emulador real.
