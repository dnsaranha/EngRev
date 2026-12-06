# Unitv 4.14.1 — inventário estático preliminar do APK

## Identificação da amostra
- Arquivo analisado: `Unitv_v4.14.1_1123_15_07_official.apk`
- SHA-256: `2c608daef6d6835fea74f99d9395845a581ba41a643377d1b751726d44ddebae`
- Tamanho: 42.433.882 bytes (aprox. 40,5 MiB)
- Formato: APK/ZIP válido
- Entradas ZIP: 7.623
- Pacote identificado por nomes de classes DEX: `com.gxgx.daqiandy`
- DEX: `classes.dex` a `classes5.dex`
- Bibliotecas nativas: ABIs `arm64-v8a` e `armeabi-v7a`

> Este relatório é uma primeira leitura estática do conteúdo da amostra. O APK não foi executado e, nesta etapa, JADX/Apktool ainda não foram executados neste ambiente. A análise aprofundada do Manifest, layouts XML decodificados e métodos Java/Kotlin depende da execução das ferramentas, agora automatizada no EngRev. Nomes de classes indicam componentes existentes no binário, não garantem que todos sejam acessíveis ou usados no fluxo principal.

## Inventário de recursos
| Tipo | Quantidade |
|---|---:|
| Recursos PNG | 3.984 |
| Recursos XML no diretório res | 3.059 |
| Recursos WebP | 111 |
| Recursos GIF | 6 |
| JSON em assets | 24 |
| XML em assets | 15 |
| Arquivos SVGA em assets | 14 |
| Recursos de fonte TTF/OTF | 2 |
| Bibliotecas nativas | 34 |

Arquivos de fonte encontrados:
- `res/2-m.otf`
- `res/RVa.ttf`

Arquivos web presentes em assets incluem componentes de visualização/anúncios (`assets/ad-viewer/*`, `assets/iads/*`). Não se deve assumir que esses HTML/JS representam a interface principal do app.

## Telas e módulos identificados por nomes de classes
Amostra de componentes do pacote `com.gxgx.daqiandy`:
- Inicialização e navegação: `SplashActivity`, `MainActivity`, `UnAvailableActivity`.
- Descoberta e catálogo: `SearchActivity`, `FilmLibraryActivity`, `FilmRankActivity`, `FilmRankNewActivity`, `CharacterTopicActivity`, `CharacterTopicDetailActivity`, `CollectionActivity`, `FilmLikeActivity`.
- Conteúdo e reprodução: `VideoContentActivity`, `LiveTvVideoDetailActivity`, `ShortVideoPlayActivity`, `ShortPlayMoreActivity`, `VideoFeatureActivity`, `LocalContentPlayActivity`, `ExpandedControlsActivity`, `ScreenHelperActivity`.
- TV e esportes: `ChannelActivity`, `SportLiveTVActivity`, `SportLiveTVNewActivity`, `SportVideoContentActivity`, `CricketContentActivity`, `CricketScheduleActivity`.
- Biblioteca do usuário: `HistoryActivity`, `WatchlistActivity`, `DownloadCacheActivity`, `EpisodeDownloadActivity`.
- Conta, perfil e configurações: há classes de perfil/configuração no binário; autenticação/login será deliberadamente excluída da reconstrução, conforme solicitado.
- Web e utilitários: `WebViewActivity`, `HelpCenterActivity`, `HelpCenterNewActivity`, `QRCodeScanActivity`, `GameWebViewActivity`.

A lista completa e a árvore de recursos devem ser produzidas pelo script com JADX/Apktool, pois os nomes acima são uma seleção baseada em strings de DEX, não a lista definitiva do Manifest.

## APIs e origens de dados — evidências estáticas

### 1. API funcional de catálogo — origem ainda não determinada
O DEX contém caminhos relativos que aparentam pertencer a uma API de catálogo/filmes:
- `/film-api/v0.1/movie/getRecommend`
- `/film-api/v0.1/movie/searchByKeywordAndHighLight`
- `/film-api/v1.1/movie`
- `/film-api/v1.1.0/movie/getMovieBySearchCondition`
- `/film-api/v1.1.0/movieexpress/uploadBehaviorData`
- `/film-api/v1.2.0/system/server/list`
- `/film-api/v1.3.0/banner/getConfigs`
- `/film-api/v1.3.0/bannerlocation/getById`
- `/film-api/v1.8.6/bannerlocation/getByIds`
- `/film-api/v1.8.6/configurationitem/getByGroups`
- `/film-api/v1.9.8/banner/getBannerByClientAndLocation`
- `/film-api/v1.9.8/banner/getMultipleBannerByClientAndLocation`

O caminho `/film-api/v1.2.0/system/server/list` sugere que o aplicativo pode obter uma lista/configuração de servidores em tempo de execução. A amostra estática revela os caminhos, mas não revelou de forma inequívoca o host base usado para essas chamadas. É necessário rastrear no código decompilado o cliente HTTP, a configuração de ambiente e a resposta dessa configuração. Não tratar os domínios abaixo como host confirmado do catálogo.

### 2. Serviços de anúncios/monetização — identificados como SDK/terceiros
O DEX contém endpoints em `mossturbo.com`, por exemplo:
- `api.mossturbo.com/v2/open/app`
- `api.mossturbo.com/v2/open/area`
- `api.mossturbo.com/v2/open/dna`
- `api.mossturbo.com/v2/open/m_adapter`
- `api.mossturbo.com/v2/open/placement`
- `api-sec.mossturbo.com/v2/open/app`
- `api-sec.mossturbo.com/v2/open/placement`
- `adx.mossturbo.com`, `tk.mossturbo.com`, `img.mossturbo.com`, `ssapi.mossturbo.com`

Os caminhos e nomes indicam infraestrutura de publicidade/medição, não o backend principal de filmes. Classificação como provável serviço de anúncios; confirmação por JADX depende de identificar os pacotes/classes chamadores.

### 3. Serviço adicional não classificado
Também aparecem:
- `se.mnbvcxzas.com/v2/open/api_hb`
- `se.mnbvcxzas.com/v2/open/ns`

A finalidade e a relação com o app não estão confirmadas nesta etapa. Não classificar como API de catálogo sem rastrear os chamadores.

### Conclusão sobre a origem original
**Ainda não é possível afirmar qual é o domínio original do catálogo/streaming.** Os caminhos `/film-api/*` são evidência direta de rotas funcionais, mas o host parece ser resolvido/configurado em tempo de execução ou estar armazenado de forma não evidente na extração de strings. A próxima execução JADX deve localizar quem chama `system/server/list`, como o host é montado e quais classes constroem as requisições de catálogo e playback.

Não foram feitas requisições aos domínios extraídos, nem tentativas de autenticação, acesso a conteúdo, extração de tokens ou contorno de DRM. Os domínios estão documentados apenas para identificação técnica.

## Escopo da reconstrução
- Sem login, cadastro, QR login ou autenticação.
- Sem conexão com os serviços originais.
- Sem reutilização de chaves, tokens, credenciais, conteúdo protegido ou endpoints privados.
- A reconstrução deverá usar backend próprio e catálogo/transmissões próprios ou licenciados.

## Próxima execução técnica
No diretório local com o APK:
1. `python scripts/analyze_unitv_apk.py /caminho/Unitv.apk --out reports/unitv`
2. O script chama `apktool d` e `jadx` se os executáveis estiverem no PATH.
3. Os resultados completos ficam em `reports/unitv/apktool/` e `reports/unitv/jadx/` (não versionar diretórios decompilados integrais).
4. Rever Manifest, Activity/Service/Receiver, layouts, strings, fontes, drawables e chamadas HTTP para fechar o inventário e identificar o host funcional.

## Ferramentas oficiais
- JADX: https://github.com/skylot/jadx — decompila DEX/APK em Java e também pode decodificar recursos. A documentação alerta que a decompilação pode ser parcial.
- Apktool: https://apktool.org/ — decodifica Manifest, recursos e DEX para XML/Smali e copia assets.
