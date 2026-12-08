# Rastreamento das chamadas de API do Unitv

**Amostra:** Unitv 4.14.1  
**Pacote indicado pelo inventário:** `com.gxgx.daqiandy`  
**Escopo:** análise estática, sem executar o APK e sem acessar os serviços originais.

## Estado da investigação

As cinco rotas solicitadas foram encontradas como strings no DEX da amostra:

- `film-api/v1.2.0/system/server/list`
- `film-api/v2.1.1/system/domain/getTestDomains`
- `film-api/v2.0.7/movie/getVideo`
- `film-api/v1.8.7/movie/getEpisodes`
- `film-live-tv/v1.1.0/livetv/channel/getVideoUrl`

**Importante:** encontrar uma string no DEX não comprova, por si só, qual método a utiliza, se a chamada é executada no fluxo atual, nem qual é o host final. A associação entre rota, classe, método, parâmetros e resposta permanece pendente de decompilação e xref.

## Matriz de rastreamento

| Rota | Papel sugerido pelo nome | O que falta comprovar |
|---|---|---|
| `system/server/list` | Obter lista/configuração de servidores | Classe chamadora, modelo da resposta, campos de host/base URL, cache e fallback |
| `system/domain/getTestDomains` | Obter domínios para teste/seleção | Se testa os hosts retornados pela rota anterior, critério de latência/saúde e persistência do escolhido |
| `movie/getVideo` | Obter dados necessários para reproduzir um filme/vídeo | Parâmetros enviados, relação entre ID e item de catálogo, estrutura da resposta e origem da URL de mídia |
| `movie/getEpisodes` | Obter episódios de uma série | Chave da série, temporada, paginação/ordenação, IDs de episódio e vínculo com metadados |
| `livetv/channel/getVideoUrl` | Obter URL/configuração de reprodução de canal ao vivo | ID do canal, cabeçalhos, formato da resposta, expiração/renovação e parâmetros do player |

## Perguntas que a decompilação deve responder

### 1. Descoberta de servidores

Localizar a implementação que chama `system/server/list` e seguir o fluxo da resposta até a configuração do cliente HTTP. Registrar:

- host inicial usado para consultar a lista;
- campos de resposta que representam domínio, protocolo, porta ou prefixo;
- se há uma lista de hosts alternativos;
- como o aplicativo escolhe, testa, ordena e persiste um host;
- se as chamadas subsequentes usam um único host selecionado ou serviços separados.

A rota `system/domain/getTestDomains` e a rota `system/domain/reportTestResult` (também encontrada no inventário) devem ser verificadas em conjunto para entender se há teste e reporte de disponibilidade.

### 2. Catálogo e metadados

Seguir o resultado de busca/recomendação até a tela de detalhes e comparar os campos usados em:

- identificação do filme/série;
- identificação da obra ou coleção;
- temporada e episódio;
- identificador enviado a `movie/getEpisodes`;
- identificador enviado a `movie/getVideo`.

Não assumir que o ID do catálogo seja um ID TMDB/IMDb. Só classificar o identificador após encontrar sua origem, tipo e uso no código.

### 3. Reprodução ao vivo

Seguir o clique em um canal até `livetv/channel/getVideoUrl`, identificando:

- ID do canal e parâmetros adicionais;
- campos da resposta usados pelo player;
- se a URL é direta, HLS/DASH ou uma configuração intermediária;
- headers, cookies ou tokens exigidos pelo próprio fluxo;
- comportamento de renovação, troca de fonte e tratamento de falhas.

O relatório final deve descrever o formato e o fluxo em nível técnico, sem reproduzir credenciais, tokens ou instruções de acesso a conteúdo protegido.

## Evidência disponível e limitações

O inventário atual é baseado em leitura estática do APK/DEX. A amostra não foi executada. Nesta etapa ainda não há:

- fontes Java/Kotlin produzidas pelo JADX;
- Smali decodificado pelo Apktool;
- referências cruzadas (`xref`) ligando strings a métodos;
- captura de tráfego;
- confirmação do host funcional ou do formato real das respostas.

A primeira tentativa de executar as ferramentas nesta sessão foi bloqueada pela ausência dos binários e pela indisponibilidade de rede para instalá-los. Não interpretar essa limitação como ausência de chamadas no aplicativo.

## Próximo procedimento reproduzível

Com Java 17+, JADX e Apktool instalados, executar localmente, mantendo o APK fora do repositório:

```bash
python scripts/analyze_unitv_apk.py /caminho/Unitv_v4.14.1_1123_15_07_official.apk --out reports/unitv
```

Depois, pesquisar as cinco rotas dentro de `reports/unitv/jadx/sources/` e cruzar os métodos encontrados com os modelos de request/response, o cliente HTTP e as classes de player. O resultado a ser versionado deve conter somente trechos relevantes e sanitizados, nunca o APK completo, tokens ou dados pessoais.

## Critério para encerrar cada rastreamento

Uma rota só será marcada como **rastreada** quando o relatório apontar:

1. classe e método chamador;
2. construção do request e parâmetros;
3. cliente HTTP/base URL efetivamente usados;
4. modelo/campos relevantes da resposta;
5. método seguinte que consome a resposta.

Até que esses itens sejam verificados, o status permanece **string identificada; fluxo não confirmado**.
