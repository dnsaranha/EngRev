# Reconstrução Android — EngRev

## Objetivo
Criar uma implementação Android independente, compilável e evolutiva, usando o APK fornecido apenas como fonte de evidências técnicas e de comportamento observável.

> Este projeto não contém o código-fonte original do app analisado, não reproduz conteúdo audiovisual protegido, não reutiliza credenciais/chaves/serviços privados e não implementa bypass de DRM, paywall, autenticação ou certificate pinning. Catálogo, contas e transmissões devem ser integrados somente a fontes próprias ou licenciadas.

## Evidências iniciais do APK fornecido
- Arquivo ZIP/APK válido; 7.623 entradas.
- DEX principal: `classes.dex` (62.524.944 bytes).
- Bibliotecas nativas encontradas para `arm64-v8a` e `armeabi-v7a`.
- Recursos JSON em `assets/`, incluindo arquivos com nomes relacionados a home, live, filmes, partidas, downloads e watchlist.
- Metadados de build indicam Android Gradle Plugin 8.13.2.
- A inspeção estrutural não revela por si só o backend, regras de negócio, endpoints funcionais nem direitos de uso dos conteúdos.

## Escopo funcional confirmado
- Plataforma: Android.
- Não implementar login, cadastro, QR login, autenticação ou telas de conta que dependam de autenticação.
- Não integrar endpoints, hosts, tokens ou serviços identificados no APK original.

## Projeto Android independente
O diretório `android-rebuild/` contém um primeiro aplicativo Android em Kotlin + Jetpack Compose:
- navegação inferior: Início, Ao vivo, Filmes, Séries e Minha lista;
- busca local no catálogo demonstrativo;
- telas de detalhes e player demonstrativo;
- dados de demonstração claramente identificados;
- nenhuma conexão com endpoints extraídos do APK.

## Como abrir
1. Abra `android-rebuild/` no Android Studio.
2. Aguarde a sincronização Gradle.
3. Execute no emulador ou dispositivo.
4. Substitua o catálogo demonstrativo por uma API própria/licenciada antes de produção.

## Próximas etapas
1. Executar build e testes em CI com Android SDK.
2. Inspecionar Manifest, recursos e DEX com Apktool/JADX, registrando evidências e limitações. A análise completa ainda está pendente da execução real dessas ferramentas sobre o APK.
3. Produzir inventário de telas e fluxos observáveis sem copiar conteúdo proprietário.
4. Definir backend autorizado para catálogo, lista pessoal e playback, sem exigir login.
5. Implementar persistência, acessibilidade, estados de erro/loading e testes instrumentados.
