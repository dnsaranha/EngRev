# Unitv — mapa preliminar de telas e módulos

**Amostra:** Unitv 4.14.1  
**Base:** nomes de classes e strings extraídos dos arquivos DEX, mais nomes de arquivos em `assets/`.  
**Status:** inventário preliminar; não equivale a uma inspeção visual nem confirma que cada classe seja alcançável no fluxo principal.

## Regras da reconstrução

- Plataforma alvo: Android.
- Não criar login, cadastro, autenticação, QR login ou fluxo de conta.
- Não conectar o aplicativo reconstruído aos hosts/rotas originais.
- Usar dados de demonstração até existir catálogo e mídia próprios ou licenciados.
- Não assumir que o nome de uma classe revela integralmente o comportamento ou a aparência da tela.

## Mapa de componentes identificados

| Área funcional | Classes/recursos indicativos | Evidência atual | Destino na reconstrução |
|---|---|---|---|
| Inicialização e navegação | `SplashActivity`, `MainActivity` | Nomes encontrados em DEX | Navegação nativa simples; splash só se necessária |
| Início e destaques | `home_brazil.json`, `index_icon.json`, `MainActivity` | Nomes de assets e classe | Início com catálogo autorizado |
| TV ao vivo | `ChannelActivity`, `LiveTvVideoDetailActivity`, `live.json` | Nomes encontrados | Lista de canais licenciados e player |
| Filmes | `FilmLibraryActivity`, `FilmRankActivity`, `FilmRankNewActivity`, `movie_icon.json` | Nomes encontrados | Catálogo, categorias e detalhes |
| Séries e episódios | `VideoContentActivity`, `CollectionActivity` | Nomes encontrados | Detalhes, temporadas e episódios |
| Esportes | `SportLiveTVActivity`, `SportLiveTVNewActivity`, `SportVideoContentActivity`, `CricketScheduleActivity` | Nomes encontrados | Área esportiva somente com direitos de distribuição |
| Busca | `SearchActivity` | Nome encontrado; rota também aparece no mapa do roteador | Busca no catálogo próprio |
| Histórico e lista | `HistoryActivity`, `WatchlistActivity`, `watchlist*.json` | Nomes encontrados | Persistência local sem conta |
| Downloads | `DownloadCacheActivity`, `EpisodeDownloadActivity`, `download*.json` | Nomes encontrados | Avaliar depois; downloads apenas de mídia autorizada |
| Vídeos curtos | `ShortVideoPlayActivity`, `ShortPlayMoreActivity` | Nomes encontrados | Fora do primeiro incremento |
| Web e ajuda | `WebViewActivity`, `HelpCenterActivity`, `HelpCenterNewActivity`, `GameWebViewActivity` | Nomes encontrados | Só adicionar se fizer parte do escopo funcional |
| Perfil, login e QR | `MineFragment`, `QRCodeLoginActivity`, `QRCodeScanActivity` | Classes presentes no APK original | **Excluir** da reconstrução conforme solicitação |

## Implementação atualmente existente

O app independente em `android-rebuild/` contém um esqueleto Compose com abas Início, Ao vivo, Filmes, Séries e Minha lista, busca local, detalhes e um player Media3 para URL HTTP(S) informada pelo usuário. O catálogo é demonstrativo; não há catálogo real, backend, autenticação ou transmissão pré-configurada.

## Pendências para fechar o mapa

1. Executar Apktool e registrar o Manifest decodificado: Activities, Services, Receivers, Providers e permissões.
2. Executar JADX e rastrear as classes que realmente inicializam as abas e abrem cada tela.
3. Cruzar Activities/Fragments com layouts, navigation graph, strings e drawables.
4. Separar telas ativas, componentes auxiliares, telas de erro e código de SDK de terceiros.
5. Só então priorizar a implementação visual/funcional, sem copiar recursos proprietários sem autorização.

## Limite da evidência

Até a execução de JADX/Apktool, as tabelas acima são apenas uma lista de pistas estáticas. Nenhum comportamento, ordem de navegação, endpoint ativo ou aparência visual é considerado confirmado.
