# Resident Evil HD Remaster Randomizer (PC / Steam)

[![release](https://img.shields.io/github/v/release/Michiy0/Resident-Evil-HD-Remaster-Randomizer?label=release&color=2563eb)](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest) [![License](https://img.shields.io/github/license/Michiy0/Resident-Evil-HD-Remaster-Randomizer?label=License&color=0a7bbb)](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/blob/main/LICENSE) ![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20Steam%20Deck-0078d6) [![Game](https://img.shields.io/badge/Game-Resident%20Evil%20HD%20Remaster%20%28Steam%29-a01c1c)](https://store.steampowered.com/app/304240/) [![Archipelago](https://img.shields.io/badge/Archipelago-0.6.8%2B-8b5cf6)](https://archipelago.gg) ![Languages](https://img.shields.io/badge/Languages-9-2e8b57) [![Ko-fi](https://img.shields.io/badge/Ko--fi-Apoiar-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/jojo_michiy0)

[English](README.en.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Italiano](README.it.md) · **Português** · [Русский](README.ru.md) · [日本語](README.ja.md) · [中文](README.zh.md)

> ⚠️ **Esta tradução ainda não foi revisada por um falante nativo.** A versão em inglês
> ([README.en.md](README.en.md)) é a referência e pode estar mais atualizada. Se encontrares um erro, avisa num
> [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues).

**[⬇ Transferir a versão mais recente](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** ·
[Comunicar um problema](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues)

O randomizer **muda os itens do jogo de lugar**: munições, ervas, fitas de tinta… já não estão onde
esperas, e cada novo jogo é diferente. O novo item aparece diretamente no chão e na pré-visualização antes de o apanhares.

Cada mistura tem um número, a **seed**. A mesma seed dá sempre exatamente a mesma mistura: partilha o
número e um amigo pode jogar o mesmo jogo que tu, cada um no seu PC ou na sua Steam Deck, para comparar tempos ou
estratégias.

> **Projeto de fã** não oficial, sem ligação à Capcom. Nenhum ficheiro do jogo está incluído: precisas
> de [Resident Evil HD Remaster no Steam](https://store.steampowered.com/app/304240/).

## Em resumo

- **Os itens mudam de lugar**: munições, ervas, fitas, punhais… e, se quiseres, também **as chaves e os itens de
  enigma**, com uma lógica que mantém o jogo sempre terminável.
- **Uma aplicação simples**: instala o randomizer, escolhe as opções, gera uma seed e pronto. Um clique traz de volta
  o jogo original.
- **Nada mais para instalar**: uma pequena DLL é carregada com o jogo e faz o trabalho. Nenhum ficheiro do jogo
  é modificado.
- **Qualidade de vida**: saltar portas, janela sem margens, 90 / 120 FPS, cursor do rato escondido e as definições
  de ecrã do jogo, integrados; **saltar os logótipos e o vídeo de abertura** e **saltar a introdução do início do
  jogo** (começas na sala de jantar, pronto para jogar, em poucos segundos); e ainda os botões **Iniciar o
  jogo** e **Adicionar ao Steam**.
- **Chris e Jill**: Chris no Muito fácil, Fácil e Normal, Jill no Muito fácil, Fácil e Normal, em novo jogo e em
  *Novo jogo+*; Especialista para os dois em *Novo jogo+* (a única forma que o jogo oferece).
- **Windows e Steam Deck**: uma aplicação para Windows e uma aplicação Linux nativa para a Steam Deck. Além disso, uma **aplicação para Steam Deck** feita para o comando e o modo Jogo, que se atualiza sozinha (ficheiro `…-steamdeck.tar.gz`).
- **9 idiomas**: inglês, francês, alemão, italiano, japonês, espanhol, português, russo e chinês (por predefinição,
  o idioma do sistema).
- **Projeto comunitário**: qualquer jogador pode ajudar a levantar os inimigos do jogo com o modo levantamento
  integrado, ou comunicar um problema.
- **Tracker e sons**: um tracker no jogo com mapa, grelha de itens e menu de
  definições; as músicas e os sons do jogo misturados ou trocados pelos teus.
- **Archipelago (beta)**: joga Resident Evil HD Remaster num multimundo do [Archipelago](https://archipelago.gg),
  com outros jogadores e outros jogos (vê [Archipelago](#archipelago-beta)).

## Imagens

<p align="center"><img src="../images/avant_apres.gif" alt="A mesma sala no jogo original e com o randomizer" width="640"><br><sub>A mesma sala, jogo original e depois randomizer: o punhal sobre a mesa é agora uma erva verde, e a espingarda pendurada na parede foi trocada por um carregador de pistola — visíveis de imediato, sem apanhar nada</sub></p>

<table>
<tr>
<td align="center"><img src="../images/appli_generer_en.png" alt="Gerar uma seed: personagem, dificuldade e o quadro «A tua seed»" width="420"><br><sub>Gerar uma seed: personagem, dificuldade e o quadro «A tua seed»</sub></td>
<td align="center"><img src="../images/appli_accueil_en.png" alt="Início: o jogo, a DLL e depois uma seed" width="420"><br><sub>Início: o jogo, a DLL e depois uma seed</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_cles_en.png" alt="Chaves e itens de enigma, listas abertas" width="420"><br><sub>Chaves e itens de enigma, listas abertas</sub></td>
<td align="center"><img src="../images/appli_spoiler_en.png" alt="Spoiler: a lista completa de mudanças, colorida por tipo de item" width="420"><br><sub>Spoiler: a lista completa de mudanças, colorida por tipo de item</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_chaos_en.png" alt="Caos: as opções perigosas com os seus riscos, depois a diversão" width="420"><br><sub>Caos: as opções perigosas com os seus riscos, depois a diversão</sub></td>
<td align="center"><img src="../images/appli_indices_en.png" alt="Dicas: uma de cada vez" width="420"><br><sub>Dicas: uma de cada vez</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_qualite_en.png" alt="Qualidade de vida: definições de ecrã, saltar portas, cursor escondido" width="420"><br><sub>Qualidade de vida: definições de ecrã, saltar portas, cursor escondido</sub></td>
<td align="center"><img src="../images/appli_archipelago_en.png" alt="Archipelago: os três passos (criar o ficheiro, enviá-lo ao anfitrião, entrar na partida)" width="420"><br><sub>Archipelago: os três passos (criar o ficheiro, enviá-lo ao anfitrião, entrar na partida)</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_portes_en.png" alt="Portas aleatórias: três níveis e cada opção explicada" width="420"><br><sub>Portas aleatórias: três níveis e cada opção explicada</sub></td>
<td align="center"><img src="../images/appli_archipelago_jeu_en.png" alt="Archipelago, No jogo: como o baú à distância funciona e as suas teclas" width="420"><br><sub>Archipelago, No jogo: como o baú à distância funciona e as suas teclas</sub></td>
</tr>
</table>

## Situação

| Disponível | Em breve |
|---|---|
| **Chris, Muito fácil, Fácil e Normal** (jogo inteiro levantado, laboratório incluído; Muito fácil por Arver, Normal por Nefer); **Chris, Especialista** (só *Novo jogo+*, jogo inteiro levantado por Nico); **Jill, Muito fácil e Normal** (jogo inteiro levantado por Nefer; lógica das chaves adaptada: gazua, isqueiro, lança-granadas; opção garrafas vazias do V-JOLT, aleatórias ou sempre antes da Planta 42); **Jill, Fácil** (jogo inteiro levantado por Arver); **Jill, Especialista** (só *Novo jogo+*, jogo inteiro levantado por Nico). Novo jogo e *Novo jogo+* | — |
| Cerca de 260 locais por dificuldade: munições (pistola, espingarda e magnum), ervas verdes, vermelhas e azuis, fitas, punhais, granadas de luz, pistola de autodefesa, sprays e kits de primeiros socorros | — |
| Opções **Chaves aleatórias** e **Itens de enigma aleatórios**, **com lógica**: o jogo pode sempre ser terminado (uma chave nunca fica atrás da porta que abre). Cada item pode ser marcado ou desmarcado; os 3 discos MO um por um. Mansão, pátio, residência e laboratório, enigmas incluídos | O espécime de abelha e a isca sem anzol (o enigma do aquário bloqueia se forem movidos) |
| **Itens visíveis no chão**: o novo item aparece na sala e na pré-visualização, incluindo itens largados ou revelados durante o jogo (coleira do cão, emblemas do túmulo), itens obtidos ao examinar algo (emblema da lareira, anzol) e itens apanhados durante uma cena curta; opção **Baú inicial aleatório** (também em *Novo jogo+*); opção **Chave do armário desde o início** | — |
| Opção **Armas aleatórias**, escolhendo quais armas misturar (pistola, espingarda, espingarda de assalto, magnum; lança-granadas com Jill) e **Arma garantida no início** (no inventário ao começar, com munições; com Jill, substitui a pistola inicial); opção **Faca inicial aleatória** (podes começar sem arma!); modelos reais no chão para a faca (a própria faca com Jill), a Samurai Edge e o lança-foguetes ilimitados | — |
| **Inimigos aleatórios** (alfa, Windows, Linux e Steam Deck): em cerca de vinte salas, os inimigos comuns são substituídos. Escolha das famílias, um regulador de frequência para cada inimigo, número de Tyrants e de Lisa Trevor; os chefes e os inimigos das cenas ficam no lugar. Os ficheiros dos inimigos são extraídos do teu próprio jogo com um clique. Também no Archipelago (alfa): cada jogador com esta opção extrai os ficheiros no seu próprio computador | |
| **Portas aleatórias** (alfa, Windows, Linux e Steam Deck): cada porta leva a outra sala, no jogo inteiro, e uma porta leva sempre de volta ao sítio de onde vieste. Três níveis (Fácil, Normal, Difícil) e opções: **fechaduras aleatórias**, **sala inicial aleatória**, **porta da sala de trajes**, **baú em qualquer lado no início** (até ao primeiro baú de verdade), **teclado da sala médica já aberto** e, com Chris, **salvar Rebecca sem contagem decrescente**. A lógica mantém o jogo possível de terminar; verificado por cálculo, ainda não terminado no jogo | Archipelago |
| **Remover itens**: cura, munições, fitas ou itens de defesa podem ser removidos; outros itens comuns ocupam o lugar. **Pistolas de autodefesa por todo o lado** (Caos): as famílias escolhidas passam a ser pistolas de uma só bala. As duas também funcionam no Archipelago | — |
| **Cantil**: cantil aleatório (sempre encontrável) e cantil já cheio (2 cargas) | — |
| Separador **Caos**, em duas partes. **Diversão**: **armas bónus** (Samurai Edge e lança-foguetes com munições ilimitadas, cada uma no lugar de um item aleatório). **Perigoso**: **cápsula de combustível já cheia** (explode se correres, fores atingido ou disparares!), itens importantes na estufa, **foguetes de sinalização em qualquer lado**, **emblema dourado baralhado**, **lança-chamas baralhado** (Chris: tem-no contigo antes de apanhares o item do corredor da rocha, a porta fecha-se atrás de ti), **pistola de autodefesa possível no início** (com a arma garantida, a pistola de autodefesa, de uma só bala, conta como arma inicial: pode sair como qualquer arma, mas nunca no lugar da faca; se não sair, pode estar em qualquer outro lado, baú inicial incluído), **só o final garantido** e **sem lógica** (caos puro, o jogo fica quase sempre bloqueado); **zombie muito perigoso (Forest)** (o zombie bónus coberto de granadas: disparar contra ele = game over imediato; senão é removido, mesmo com o bónus desbloqueado) | — |
| Separador **Dicas**: onde está cada item importante (área, depois sala exata) e se cada sala esconde algo, cada dica oculta até ao clique, com barra de pesquisa. **Spoiler** com um código de cores por tipo de item (chaves, itens de enigma, armas, cura, munições, fitas, itens de defesa), munições das armas escritas por extenso e inventário inicial | — |
| Separador **Qualidade de vida**: **saltar portas** (sem animação de abertura), **janela sem margens**, **90 / 120 FPS** (sem margens ou em janela), **cursor do rato escondido** e as definições de ecrã do jogo (resolução, taxa de atualização, sincronização vertical); botões **Iniciar o jogo** e **Adicionar ao Steam** (atalho não Steam com imagens próprias e, na Steam Deck, comandos próprios: trackpad direito = rato, trackpad esquerdo = deslocar a página); **saltar os logótipos e o vídeo de abertura** (direto para o ecrã de título), **saltar a introdução do início do jogo** (Chris e Jill: sem vídeo de chegada, sem cenas no átrio, sem a cena de Barry; começas na sala de jantar, pronto para jogar) | — |
| **Sons e músicas**: músicas, ambientes e efeitos do jogo misturados, ou trocados pelos teus ficheiros; pacotes de sons para partilhar | — |
| **Interface no jogo**: tracker no mapa do jogo, grelha dos itens importantes, planta da sala, mensagens e menu de definições | — |
| Windows e **Steam Deck** (testado no jogo com Proton, incluindo no cartão SD); Linux | — |
| **[Archipelago](#archipelago-beta)** (beta): Chris (Muito fácil, Fácil, Normal, Especialista em *Novo jogo+*) e Jill (Muito fácil, Fácil, Normal, Especialista em *Novo jogo+*); o mundo é instalado pela aplicação, o `.yaml` tem a sua própria janela de opções, o cliente inicia com o jogo; os itens de outros jogadores mostram o logótipo do Archipelago e o nome real, os itens recebidos vão para um baú à distância; **DeathLink** | Itens dados por uma cena (como o lança-granadas de Barry) |

**Versão do jogo necessária**: o `bhd.exe` atual do Steam (9.640.360 bytes). A aplicação verifica isso; com qualquer
outra versão, o randomizer fica inativo e o jogo não é alterado.

## O que ainda falta fazer

O randomizer já pode ser jogado, mas ainda há muito previsto, mais ou menos nesta ordem:

1. **[Archipelago](#archipelago-beta)** (beta): os itens dados por uma cena.
2. **O lança-chamas** (só Chris): testar no jogo a opção do separador *Caos*.
3. **Inimigos aleatórios** (alfa): terminar o levantamento dos inimigos e levá-los ao Archipelago.
4. **Portas aleatórias** (alfa): terminar partidas inteiras com elas e levá-las ao Archipelago.

## Archipelago (beta)

O [Archipelago](https://archipelago.gg) é um randomizer multijogo: os itens do teu jogo podem ir parar nos jogos de
outros jogadores (e vice-versa), cada um no seu próprio jogo, ao mesmo tempo.

<p align="center"><img src="../images/messages_archipelago.gif" alt="Mensagens no jogo: itens recebidos e enviados a outros jogadores, com os ícones de itens do jogo" width="720"><br><sub>Os itens recebidos de outros jogadores e os que envias aparecem no canto superior esquerdo, com o ícone do item do jogo — sem precisares de olhar para a aplicação enquanto jogas</sub></p>

**O que é preciso**: [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 ou mais recente, e
a aplicação do randomizer.

### Preparação

O separador *Archipelago* da aplicação mostra três passos, assinalados a verde depois de feitos:

1. **Cria o teu ficheiro de jogador**: clica em **Criar o meu ficheiro .yaml**. Abre-se uma janela com tudo o que o ficheiro contém: nome de jogador,
   personagem, dificuldade e as opções que existem no Archipelago. Um início rápido (Descoberta, Clássico, Caos) ou **Copiar as minhas opções
   solo** preenche-as por ti. Estas escolhas estão à parte do modo solo e ficam guardadas. Clica em **Gerar o meu .yaml**.
2. **Envia-o ao anfitrião**: **Mostrar o meu ficheiro** abre a pasta dele. Se o anfitrião és tu, clica em **Eu sou o anfitrião**: o botão instala o
   mundo (`re_hd_remaster.apworld`) no Archipelago, com os passos para criar a partida. À mão: o ficheiro está na página de versões; vai para a
   pasta `custom_worlds` do Archipelago.
3. **Entra na partida**: indica o servidor (endereço:porta) e a palavra-passe, se houver (o teu nome já lá está), e clica em **Ativar**. O cliente
   inicia então sozinho **com o jogo**: nenhuma janela para deixar aberta. No Linux / Steam Deck, o separador dá uma opção de inicialização para
   copiar para o Steam (ainda não testada).
4. **Jogar**: começa um **novo jogo** com a personagem e a dificuldade do teu `.yaml`.

### No jogo

<p align="center"><img src="../images/logo_archipelago_tourne.gif" alt="Um item do Archipelago no jogo: o logótipo do Archipelago a girar no chão da sala do gerador" width="480"><br><sub>Um item que pertence a outro jogador: o logótipo do Archipelago gira sobre si mesmo para ser bem visto</sub></p>

- **Itens do Archipelago** (os de outros jogadores): um pequeno logótipo do Archipelago. Ao apanhá-lo, o jogo mostra o
  nome real do item e o dono (por exemplo *Map Bombs (Nefer)*); ele vai para o dono e nunca ocupa espaço no
  inventário, mesmo cheio.
- **Itens recebidos**: chegam ao **baú**. Como no começo nenhum baú é acessível sem chave, um **baú à distância**
  abre em qualquer lado com a tecla **B** (teclado) ou **L3 + R3** (os dois analógicos pressionados, comando), a
  partir do primeiro item recebido. Ele é desativado para toda a partida assim que entras numa sala com um baú
  de verdade (uma mensagem avisa).
- **Teclas do baú à distância**: muda-as no separador *Archipelago* da aplicação, subseparador *Teclas no jogo* (valem a partir do próximo início do jogo).
- **Itens de defesa** recebidos (punhal, granada de luz, bateria de lítio da Jill): direto para o **arsenal
  tático**, como ao apanhá-los.
- **Objetivo**: chegar ao final avisa o servidor de que a tua partida terminou.
- **Chaves e itens de enigma**: mesma lógica do modo solo, a partida pode sempre ser concluída.
- As **munições e as fitas de tinta** recebidas somam-se ao espaço do baú que já as contém (até 255 por espaço, como no jogo), em vez de formar vários montinhos.
- **O endereço do servidor mudou?** Abre o menu no jogo (**F1**, ou **LB + RB + Start**), página *Archipelago*: desliga-te, muda o endereço, o nome ou a palavra-passe e volta a ligar-te, com o teclado ou o comando. Também te podes ligar a partir daí sem teres ativado o Archipelago na aplicação (novo, ainda não testado no jogo).
- **DeathLink** (caixa no separador *Archipelago* da aplicação): quando morres, os outros jogadores morrem; quando um deles morre, a tua personagem morre assim que tiveres o controlo (nunca durante uma porta ou uma cena). As mensagens de morte aparecem em vermelho.

### Limites da beta

- **Chris**: Muito fácil, Fácil, Normal e Especialista (*Novo jogo+*); **Jill**: Muito fácil, Fácil, Normal e
  Especialista (*Novo jogo+*).
- A opção **Sem lógica** não faz parte do Archipelago.

## Instalação

### Que ficheiro descarregar?

Está tudo na página **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases)**. Escolhe um só ficheiro:

| | Aplicação completa | Aplicação simplificada |
|---|---|---|
| **Windows** | `ResidentEvilHDRemasterRandomizer-v…-windows.zip` | `ResidentEvilHDRemasterRandomizer-v…-windows-simple.zip` |
| **Linux** | `ResidentEvilHDRemasterRandomizer-v…-linux.tar.gz` | `ResidentEvilHDRemasterRandomizer-v…-linux-simple.tar.gz` |
| **Steam Deck** (alfa) | — | `ResidentEvilHDRemasterRandomizer-v…-steamdeck.tar.gz` |

⚠️ A aplicação para Steam Deck está em **ALFA**: as suas novidades ainda não foram testadas numa Steam Deck real.

O randomizer é exatamente o mesmo nas duas. A aplicação completa tem ainda temas sazonais, música de fundo e animações; a simplificada não. Cada uma atualiza-se com os seus próprios ficheiros. A aplicação para Steam Deck só tem uma versão: sem temas, música nem animações. `re_hd_remaster.apworld` só serve para instalar à mão o mundo do Archipelago.

### Windows

1. Transfere `ResidentEvilHDRemasterRandomizer-v…-windows.zip` nas
   **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** e extrai onde quiseres.
2. Abre `Resident Evil HD Remaster Randomizer.exe`. A pasta do jogo é encontrada sozinha (senão: **Procurar…**).
3. Página **Início**: clica em **Instalar a DLL** (uma vez). A página **Gerar uma seed** é desbloqueada.
4. Escolhe as opções e clica em **Gerar a seed** (deixa marcada “Instalar a seed no jogo”).
5. Inicia o jogo pelo Steam com a **personagem e a dificuldade escolhidas na aplicação** (Chris, Fácil por predefinição).
   Para o Fácil, na pergunta sobre o teu estilo de jogo, escolhe a 2ª resposta, **“II. Gamer”** (Normal: **“I. Old school”**). A partir de um
   jogo terminado (“Novo jogo+”), escolhe a dificuldade pelo nome. Com outra personagem ou outra dificuldade, a
   seed não é aplicada.

Para trocar de seed: gera uma nova e reinicia o jogo. A aplicação **atualiza-se sozinha**: verifica ao abrir e a
cada 10 minutos enquanto fica aberta (ou de imediato com o botão ⟳).

> **SmartScreen / antivírus**: o exe não é assinado (projeto amador). O Windows pode mostrar “O Windows
> protegeu o seu PC” → *Mais informações* → *Executar mesmo assim*. Alguns antivírus podem acusar a DLL por
> engano: ela usa um ponto de interrupção de hardware (como o Cheat Engine). Todo o código-fonte está neste
> repositório.

### Steam Deck / Linux

A aplicação tem uma **versão Linux nativa** (sem Proton); o jogo continua a correr com o Proton.

1. No **modo Ambiente de trabalho**, transfere `ResidentEvilHDRemasterRandomizer-v…-linux.tar.gz` e extrai.
2. Faz duplo clique em `Resident Evil HD Remaster Randomizer` (se for preciso: botão direito → *Propriedades* →
   *Permissões* → “É executável”). O jogo é encontrado na tua biblioteca Steam, incluindo no cartão SD.
3. Página **Início**: **Instalar a DLL**, depois **Copiar** a opção de inicialização e colar uma vez no Steam
   (*Propriedades do jogo → Opções de inicialização*):
   ```
   WINEDLLOVERRIDES="xinput1_4=n,b" %command%
   ```
   Se usas o **BhdTool** (ou outro mod em `dinput8.dll`), marca *Carregar também dinput8.dll*.
4. **Gerar a seed** e iniciar o jogo.

Opcional: executa `sh install.sh` na pasta extraída para adicionar a aplicação ao menu de aplicações (sem `sudo`; `uninstall.sh` remove-a).

Para usar a aplicação no **modo Jogo**, clica em **Adicionar ao Steam** na parte de baixo da aplicação (com o Steam fechado):
é adicionada como jogo não Steam, com imagens e comandos próprios (os botões controlam a aplicação, trackpad
direito = rato, trackpad esquerdo = deslocar a página). O botão **Sair**, no canto superior direito, fecha a aplicação
corretamente.

**Voltar ao jogo original**: na aplicação, **Desinstalar a DLL** (na Steam Deck, remove também a opção de inicialização).

## Uso

A aplicação tem uma **barra lateral** à esquerda com oito páginas. Ao fundo da barra: **Adicionar ao Steam**, as
atualizações (canal **Estável** ou **Teste**) e o idioma («Automático» = idioma do sistema, senão inglês). O botão
☰ reduz a barra aos ícones. No topo de cada página: o estado do jogo (randomizer instalado, seed instalada) e o
botão **Iniciar o jogo**.

- **Início** — três etapas, cada uma com um ✓ quando concluída: a **pasta do jogo**, a **DLL do randomizer**
  (instalar, atualizar, desinstalar; no Linux / Steam Deck, a opção de inicialização para copiar para o Steam) e a
  **seed instalada**.
- **Gerar uma seed** — desbloqueada com a DLL instalada. Uma fila de separadores no topo: *Personagem e dificuldade*,
  *Arma/Item/Baú*, *Chaves e itens de enigma*, *Caos*, *Inimigos* e *Portas*.
  Cada opção é uma linha com o seu interruptor e uma explicação, colorida conforme o risco (cinzento: info, âmbar:
  cuidado, vermelho: pode tornar o jogo impossível); as listas (armas, chaves, itens de enigma…) abrem-se por baixo
  da sua opção. Chris e Jill são dois grandes cartões. Em baixo,
  o quadro **A tua seed** fica visível: personagem e dificuldade, número de opções ativas, **predefinições**
  (Descoberta, Clássico, Caos, ou as tuas, guardadas com um nome), a semente (o dado sorteia uma) e **Gerar a seed** —
  mesma semente + mesmas opções = mesmo resultado. Deixa marcada *Instalar a seed no jogo* para a instalar diretamente
  (jogo fechado).
- **A minha seed** — **Dicas** (onde está cada item importante, zona e depois sala exata, e o que cada sala esconde;
  cada dica fica escondida até ao clique) e três visões de spoiler, cada uma escondida atrás de um véu até clicares em
  *Mostrar o spoiler*: **Itens** (inventário inicial e todas as mudanças, em cores por tipo de item, com pesquisa e
  ordenação), **Inimigos** e **Salas e portas** (aonde leva cada porta, qual chave ela pede e uma **pesquisa de caminho**
  entre duas salas).
- **Qualidade de vida** — as definições de imagem do jogo (resolução, frequência, ecrã inteiro / janela / sem
  margens, 30 / 60 / 90 / 120 FPS, sincronização vertical), saltar portas e cursor oculto. Valem no próximo início do
  jogo.
- **Sons e músicas** — à parte das seeds; nada muda até instalares a tua escolha. Baralha as músicas, os ambientes e os efeitos do jogo
  (inimigos, armas, portas e cenários), ou põe os teus ficheiros no lugar deles (MP3, OGG, WAV, FLAC), ao acaso ou um por um com *Eu escolho*.
  Um botão repõe os sons originais. Os teus ficheiros e os lugares deles podem ser partilhados num **pacote de sons**, sem nenhum som do jogo.
- **Archipelago** (beta) — quatro subpáginas: *Passos* (o teu `.yaml`, o anfitrião, entrar), *Teclas no jogo* (o baú à distância), *Ajuda* e *Registo* (vê [Archipelago](#archipelago-beta)).
- **Ajudar o projeto** — o modo levantamento (vê abaixo).
- **Créditos** — autor, testadores, agradecimentos.

As mensagens (seed gerada, DLL instalada…) aparecem numa faixa em baixo da janela que desaparece sozinha. A aplicação não escreve
na pasta do jogo enquanto o jogo está aberto.

**Comando**: a aplicação já não é usada com comando (rato e teclado). Uma aplicação à parte, feita para a Steam
Deck, está disponível (ficheiro `…-steamdeck.tar.gz`).

### Interface no jogo e tracker

Ativada por predefinição e muito recomendada, sobretudo com o Archipelago (separador **Qualidade de vida** para desligar: não aparece mais nada, nem as mensagens
do Archipelago). **F1**, ou **LB + RB + Start** no comando, abre um menu de definições sobre o jogo. O jogo não fica em pausa. As teclas **F1** e **T** podem ser mudadas: neste menu ou na página «Qualidade de vida».

O mesmo menu também permite **gravar em qualquer lado, sem fita** (*Geral*), desligar ou voltar a ligar as músicas e os sons alterados, e escolher as cores do tracker: branco se o item está acessível, amarelo se é arriscado, vermelho se ainda não está (novo, ainda não testado no jogo).

- **Tracker**, no mapa do jogo, nas salas já visitadas (exceto documentos e mapas): oculto, só pontos (predefinição), pontos com importância, ou ícone do item
  com uma lista de nomes (com o Archipelago, também os itens dos outros jogadores). A tecla **T** oculta-o ou mostra-o.
- **Durante o jogo**: uma grelha ligeiramente transparente de chaves, itens de enigma e armas (em cores: já obtido; escuro: ainda não) e, abaixo, uma pequena
  planta da sala onde estás, contigo e os itens restantes. Tudo pode ser ajustado (a grelha e a planta podem ser colocadas livremente, juntas ou separadas, e depois bloqueadas) ou desligado; **T** oculta ou mostra ambos.
- **Mensagens**: quais, frase completa ou curta, local, ícones, duração, tamanho, posição.
- **Nome da sala**, no canto superior direito (desligado por predefinição).

A ideia foi inspirada no [PopTracker](https://github.com/black-sliver/PopTracker) e no [mod de mapa anotado](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/270).
O código, as imagens e os dados deles não foram reutilizados: tudo foi escrito para este projeto.

### Compatibilidade

- **BhdTool**: compatível (usa `dinput8.dll`, o randomizer usa `xinput1_4.dll`).
- **Outro mod que instale um `xinput1_4.dll`**: incompatível. A aplicação deteta-o e nunca lhe mexe.

## Mods recomendados

### RESCALE 2.0

[RESCALE 2.0](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/102) (Arcturium) restaura os
2.500 cenários do jogo, os fundos pré-renderizados por onde a personagem anda: muito mais detalhes e uma imagem
mais limpa, na resolução original do jogo. Instalação: copia a pasta `nativePC` dele para a pasta do jogo,
substituindo os ficheiros.

## Ajudar o projeto

Os itens já foram levantados em todas as dificuldades; em algumas ainda faltam os **inimigos** (os inimigos
aleatórios são provisórios nelas). Qualquer pessoa pode ajudar, jogando:

1. Atualiza a DLL e remove a seed instalada (página **Início**), depois marca o **modo levantamento** (página **Ajudar o
   projeto**). Itens, inimigos e portas são levantados ao mesmo tempo.
2. Começa um jogo NOVO: numa partida já iniciada, faltariam os itens apanhados e os inimigos mortos.
3. Passa por todas as salas. Ao entrar, espera cerca de 2 segundos antes de apanhar algo ou disparar, depois joga
   normalmente.
4. Volta mais tarde às salas já vistas: os inimigos mudam ao longo da história (por exemplo, os Hunters chegam
   depois da Planta 42).
5. Abre o registo (botão **Abrir o registo**) e anexa-o a um
   [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues), indicando a personagem e a dificuldade.

**Dica: o [BhdTool](https://github.com/eleval/BhdTool) poupa muito tempo** (ir para qualquer sala; menu
com **F5**).

## Comunicar um problema

Abre um [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) e anexa
`randomizer_journal.txt` (botão **Abrir o registo**), com a seed, as opções, a plataforma e o que aconteceu.

## Para desenvolvedores

Vê a [versão em inglês](README.en.md#for-developers) (funcionamento, conteúdo do repositório, compilação).

## Créditos

- **Autor**: **Jojo / Michiyo** (Delage Jordan) — [perfil no GitHub](https://github.com/Michiy0).
- 🏅 **Principal beta tester**: **Nefer** (Quentin B) — “FAIBLE” · testes beta e boa parte do levantamento dos itens · levantamentos completos de Jill no Muito fácil e Normal, e de Chris no Normal · ajuda no levantamento dos inimigos · muitas ideias de funções e conselhos sobre o design da aplicação
- 🏅 **Principal beta tester**: **Nico** (De Oliveira Gomes Nicolas) — “Number One Chris Fan” 👊 · levantamentos completos de Chris e Jill no Especialista · ajuda no levantamento dos inimigos · muitas ideias de funções e conselhos sobre o design da aplicação · ideia do Chris a disparar o lança-foguetes no trenó de Natal
- **Testes e levantamento dos itens**: **Arver** (Arnaud L.) — “J'ai pas la Ref” - StanX25 · levantamentos completos de Chris no Muito fácil e Jill no Fácil
- **Logótipo**: **Bana Tarbiflette** · ideia do dançarino do tema Halloween · depuração do Archipelago
- **[BhdTool](https://github.com/eleval/BhdTool)** (eleval, GPLv3): nomes e ligações das salas, o saltar portas do separador *Qualidade de vida*, uma grande ajuda nos levantamentos. A correção do som do elevador do laboratório vem do mod Door Skip de FluffyQuack.
- **[Archipelago](https://archipelago.gg)**: o randomizer multijogos que permite jogar em multimundo. O **ARCtool** (FluffyQuack) serviu para explorar os ficheiros do jogo.
- Inspirado em randomizers da comunidade (BioRand, o antigo randomizer de Benn Powell). Os dados de itens de Benn Powell foram comparados com os nossos levantamentos. Obrigado a Benn: descobre o seu jogo, [DeadOS](https://store.steampowered.com/app/1590850/DeadOS/), no Steam.

## Licença

GPLv3 — vê [LICENSE](../LICENSE).

Podes usar, modificar e partilhar este projeto livremente. Em troca, qualquer cópia ou versão modificada tem de manter a menção do autor (**Jojo / Michiyo** e colaboradores) e um link para esta página: vê [NOTICE](../NOTICE).
