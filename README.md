# EngRev — Android RE Toolkit

Projeto de análise estática de APKs Android e captura dinâmica autorizada de tráfego HTTP/HTTPS.

## Código-fonte

A versão empacotada Android RE Toolkit v1.2 contém a aplicação completa, incluindo interface web, CLI, analisadores, captura via mitmproxy, testes e configuração Docker. Consulte o arquivo `android_re_toolkit_v1_2.zip` quando ele for publicado no repositório.

## Segurança e uso responsável

Use somente APKs, dispositivos, contas e redes próprios ou para os quais você tenha autorização expressa. A captura registra metadados de tráfego; HTTPS depende da confiança no CA de teste e pode não funcionar quando o aplicativo usa certificate pinning. O projeto não tenta contornar pinning.

## Validação

A versão 1.2 foi validada com compilação Python e testes automatizados unitários. A captura real em dispositivo e análise de APK dependem de ambiente com `mitmproxy`, `androguard` e um APK de teste.
