# Resident Evil HD Remaster Randomizer (PC / Steam)

[![release](https://img.shields.io/github/v/release/Michiy0/Resident-Evil-HD-Remaster-Randomizer?label=release&color=2563eb)](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest) [![License](https://img.shields.io/github/license/Michiy0/Resident-Evil-HD-Remaster-Randomizer?label=License&color=0a7bbb)](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/blob/main/LICENSE) ![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20Steam%20Deck-0078d6) [![Game](https://img.shields.io/badge/Game-Resident%20Evil%20HD%20Remaster%20%28Steam%29-a01c1c)](https://store.steampowered.com/app/304240/) [![Archipelago](https://img.shields.io/badge/Archipelago-0.6.8%2B-8b5cf6)](https://archipelago.gg) ![Languages](https://img.shields.io/badge/Languages-9-2e8b57) [![Ko-fi](https://img.shields.io/badge/Ko--fi-Apoiar-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/jojo_michiy0)

[English](README.en.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Italiano](README.it.md) · **Português** · [Русский](README.ru.md) · [日本語](README.ja.md) · [中文](README.zh.md)

> ⚠️ **Esta tradução ainda não foi revisada por um falante nativo.** A versão em inglês
> ([README.en.md](README.en.md)) é a referência e pode estar mais atualizada. Se encontrar um erro, avise em um
> [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues).

**[⬇ Baixar a versão mais recente](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** ·
[Relatar um problema](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues)

O randomizer **muda os itens do jogo de lugar**: munição, ervas, fitas de tinta… não estão mais onde você
espera, e cada novo jogo é diferente. O novo item aparece direto no chão e na prévia antes de pegar.

Cada mistura tem um número, a **seed**. A mesma seed dá sempre exatamente a mesma mistura: compartilhe o
número e um amigo pode jogar o mesmo jogo que você, cada um no seu PC ou Steam Deck, para comparar tempos ou
estratégias.

> **Projeto de fã** não oficial, sem ligação com a Capcom. Nenhum arquivo do jogo está incluído: você precisa
> de [Resident Evil HD Remaster na Steam](https://store.steampowered.com/app/304240/).

## Em resumo

- **Os itens mudam de lugar**: munição, ervas, fitas, adagas… e, se quiser, também **as chaves e os itens de
  enigma**, com uma lógica que mantém o jogo sempre terminável.
- **Um app simples**: instale o randomizer, escolha as opções, gere uma seed e pronto. Um clique traz de volta
  o jogo original.
- **Nada mais para instalar**: uma pequena DLL é carregada com o jogo e faz o trabalho. Nenhum arquivo do jogo
  é modificado.
- **Qualidade de vida**: pular portas, janela sem bordas, 90 / 120 FPS, cursor do mouse escondido e as configurações
  de tela do jogo, integrados; **pular os logotipos e o vídeo de abertura** e **pular a introdução do início do
  jogo** (você começa na sala de jantar, pronto para jogar, em poucos segundos); além dos botões **Iniciar o
  jogo** e **Adicionar ao Steam**.
- **Chris e Jill**: Chris no Muito fácil, Fácil e Normal, Jill no Muito fácil, Fácil e Normal, em novo jogo e em
  *Mais uma vez*; Especialista para os dois em *Mais uma vez* (o único jeito que o jogo oferece).
- **Windows e Steam Deck**: um app para Windows e um app Linux nativo para o Steam Deck. Além disso, um **app para Steam Deck** feito para o controle e o modo Jogo, que se atualiza sozinho (arquivo `…-steamdeck.tar.gz`).
- **9 idiomas**: inglês, francês, alemão, italiano, japonês, espanhol, português, russo e chinês (por padrão,
  o idioma do sistema).
- **Projeto comunitário**: qualquer jogador pode ajudar a levantar os inimigos do jogo com o modo levantamento
  integrado, ou relatar um problema.
- **Tracker e sons** (por enquanto na [versão de teste](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases)): um tracker no jogo com mapa, grade de itens e menu de
  configurações; as músicas e os sons do jogo misturados ou trocados pelos seus.
- **Archipelago (beta)**: jogue Resident Evil HD Remaster num multimundo do [Archipelago](https://archipelago.gg),
  com outros jogadores e outros jogos (veja [Archipelago](#archipelago-beta)).

## Imagens

<p align="center"><img src="../images/avant_apres.gif" alt="A mesma sala no jogo original e com o randomizer" width="640"><br><sub>A mesma sala, jogo original e depois randomizer: a adaga sobre a mesa agora é uma erva verde, e a espingarda pendurada na parede foi trocada por um pente de pistola — visíveis na hora, sem pegar nada</sub></p>

<table>
<tr>
<td align="center"><img src="../images/appli_generer_en.png" alt="Gerar uma semente: personagem, dificuldade e o quadro «Sua seed»" width="420"><br><sub>Gerar uma semente: personagem, dificuldade e o quadro «Sua seed»</sub></td>
<td align="center"><img src="../images/appli_accueil_en.png" alt="Início: o jogo, a DLL e depois uma seed" width="420"><br><sub>Início: o jogo, a DLL e depois uma seed</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_cles_en.png" alt="Chaves e itens de enigma, listas abertas" width="420"><br><sub>Chaves e itens de enigma, listas abertas</sub></td>
<td align="center"><img src="../images/appli_spoiler_en.png" alt="Spoiler: a lista completa de mudanças, colorida por tipo de item" width="420"><br><sub>Spoiler: a lista completa de mudanças, colorida por tipo de item</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_chaos_en.png" alt="Caos: as opções perigosas com seus riscos, depois a diversão" width="420"><br><sub>Caos: as opções perigosas com seus riscos, depois a diversão</sub></td>
<td align="center"><img src="../images/appli_indices_en.png" alt="Dicas: uma de cada vez" width="420"><br><sub>Dicas: uma de cada vez</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_qualite_en.png" alt="Qualidade de vida: configurações de tela, pular portas, cursor escondido" width="420"><br><sub>Qualidade de vida: configurações de tela, pular portas, cursor escondido</sub></td>
<td align="center"><img src="../images/appli_archipelago_en.png" alt="Archipelago: barra de status, conexão e lembrete do baú à distância" width="420"><br><sub>Archipelago: barra de status, conexão e lembrete do baú à distância</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_portes_en.png" alt="Portas aleatórias: três níveis e cada opção explicada" width="420"><br><sub>Portas aleatórias: três níveis e cada opção explicada</sub></td>
<td align="center"><img src="../images/appli_archipelago_jeu_en.png" alt="Archipelago, No jogo: como o baú à distância funciona e suas teclas" width="420"><br><sub>Archipelago, No jogo: como o baú à distância funciona e suas teclas</sub></td>
</tr>
</table>

## Situação

| Disponível | Em breve |
|---|---|
| **Chris, Muito fácil, Fácil e Normal** (jogo inteiro levantado, laboratório incluído; Muito fácil por Arver, Normal por Nefer); **Chris, Especialista** (só *Mais uma vez*, jogo inteiro levantado por Nico); **Jill, Muito fácil e Normal** (jogo inteiro levantado por Nefer; lógica das chaves adaptada: gazua, isqueiro, lança-granadas; opção garrafas vazias do V-JOLT, aleatórias ou sempre antes da Planta 42); **Jill, Fácil** (jogo inteiro levantado por Arver); **Jill, Especialista** (só *Mais uma vez*, jogo inteiro levantado por Nico). Novo jogo e *Mais uma vez* | — |
| Cerca de 260 locais por dificuldade: munição (pistola, espingarda e magnum), ervas verdes, vermelhas e azuis, fitas, adagas, granadas de luz, pistola de autodefesa, sprays e kits de primeiros socorros | — |
| Opções **Chaves aleatórias** e **Itens de enigma aleatórios**, **com lógica**: o jogo sempre pode ser terminado (uma chave nunca fica atrás da porta que abre). Cada item pode ser marcado ou desmarcado; os 3 discos MO um por um. Mansão, pátio, residência e laboratório, enigmas incluídos | O espécime de abelha e a isca sem anzol (o enigma do aquário trava se forem movidos) |
| **Itens visíveis no chão**: o novo item aparece na sala e na prévia, inclusive itens largados ou revelados durante o jogo (coleira do cão, emblemas do túmulo), itens obtidos ao examinar algo (emblema da lareira, anzol) e itens pegos durante uma cena curta; opção **Baú inicial aleatório** (também em *Mais uma vez*); opção **Chave do armário desde o início** | — |
| Opção **Armas aleatórias**, escolhendo quais armas misturar (pistola, espingarda, espingarda de assalto, magnum; lança-granadas com Jill) e **Arma garantida no início** (no inventário ao começar, com munição; com Jill, substitui a pistola inicial); opção **Faca inicial aleatória** (você pode começar sem arma!); modelos reais no chão para a faca (a própria faca com Jill), a Samurai Edge e o lança-foguetes ilimitados | — |
| **Inimigos aleatórios** (alfa, aplicativo de PC no Windows e no Linux): em cerca de vinte salas, os inimigos comuns são substituídos. Escolha das famílias, um controle de frequência para cada inimigo, número de Tyrants e de Lisa Trevor; os chefes e os inimigos das cenas ficam no lugar. Os arquivos dos inimigos são extraídos do seu próprio jogo com um clique | Aplicativo do Steam Deck, Archipelago |
| **Portas aleatórias** (alfa, aplicativo de PC no Windows e no Linux, por enquanto versão de teste): cada porta leva a outra sala, no jogo inteiro, e uma porta sempre leva de volta ao lugar de onde você veio. Três níveis (Fácil, Normal, Difícil) e opções: **fechaduras aleatórias**, **sala inicial aleatória**, **porta da sala de trajes**, **teclado da sala médica já aberto** e, com Chris, **salvar Rebecca sem contagem regressiva**. A lógica mantém o jogo possível de terminar; verificado por cálculo, ainda não terminado no jogo | Aplicativo do Steam Deck, Archipelago |
| **Remover itens**: cura, munição, fitas ou itens de defesa podem ser removidos; outros itens comuns tomam o lugar. **Pistolas de autodefesa por toda parte** (Caos): as famílias escolhidas viram pistolas de uma bala só. As duas também funcionam no Archipelago | — |
| **Cantil**: cantil aleatório (sempre encontrável) e cantil já cheio (2 cargas) | — |
| Aba **Caos**, em duas partes. **Diversão**: **armas bônus** (Samurai Edge e lança-foguetes com munição ilimitada, cada uma no lugar de um item aleatório). **Perigoso**: **cápsula de combustível já cheia** (explode se você correr, for atingido ou atirar!), itens importantes na estufa, **sinalizadores em qualquer lugar**, **emblema dourado embaralhado**, **lança-chamas embaralhado** (Chris: tenha-o consigo antes de pegar o item do corredor da rocha, a porta se fecha atrás de você), **pistola de autodefesa possível no início** (com a arma garantida, a pistola de autodefesa, de uma só bala, conta como arma inicial: pode sair como qualquer arma, mas nunca no lugar da faca; se não sair, pode estar em qualquer outro lugar, baú inicial incluído), **só o final garantido** e **sem lógica** (caos puro, o jogo quase sempre trava); **zumbi muito perigoso (Forest)** (o zumbi bônus coberto de granadas: atirar nele = game over imediato; senão é removido, mesmo com o bônus desbloqueado) | — |
| Aba **Dicas**: onde está cada item importante (área, depois sala exata) e se cada sala esconde algo, cada dica oculta até o clique, com barra de busca. **Spoiler** com um código de cores por tipo de item (chaves, itens de enigma, armas, cura, munição, fitas, itens de defesa), munição das armas escrita por extenso e inventário inicial | — |
| Aba **Qualidade de vida**: **pular portas** (sem animação de abertura), **janela sem bordas**, **90 / 120 FPS** (sem bordas ou em janela), **cursor do mouse escondido** e as configurações de tela do jogo (resolução, taxa de atualização, sincronização vertical); botões **Iniciar o jogo** e **Adicionar à Steam** (atalho não Steam com imagens próprias e, no Steam Deck, controles próprios: trackpad direito = mouse, trackpad esquerdo = rolagem); **pular os logotipos e o vídeo de abertura** (direto para a tela de título), **pular a introdução do início do jogo** (Chris e Jill: sem vídeo de chegada, sem cenas no saguão, sem a cena de Barry; você começa na sala de jantar, pronto para jogar) | — |
| **Sons e músicas** (por enquanto versão de teste): músicas, ambientes e efeitos do jogo misturados, ou trocados pelos seus arquivos; pacotes de sons para compartilhar | — |
| **Interface no jogo** (por enquanto versão de teste): tracker no mapa do jogo, grade dos itens importantes, planta da sala, mensagens e menu de configurações | — |
| Windows e **Steam Deck** (testado no jogo com Proton, inclusive no cartão SD); Linux | — |
| **[Archipelago](#archipelago-beta)** (beta): Chris (Muito fácil, Fácil, Normal, Especialista em *Mais uma vez*) e Jill (Muito fácil, Fácil, Normal, Especialista em *Mais uma vez*); o mundo é instalado pelo app, o `.yaml` usa as opções do modo solo, o cliente inicia com o jogo; os itens de outros jogadores mostram o logo do Archipelago e o nome real, os itens recebidos vão para um baú à distância; **DeathLink** | Itens dados por uma cena (como o lança-granadas de Barry) |

**Versão do jogo necessária**: o `bhd.exe` atual da Steam (9.640.360 bytes). O app verifica isso; com qualquer
outra versão, o randomizer fica inativo e o jogo não é alterado.

## O que ainda falta fazer

O randomizer já pode ser jogado, mas ainda há muito previsto, mais ou menos nesta ordem:

1. **[Archipelago](#archipelago-beta)** (beta): os itens dados por uma cena.
2. **O lança-chamas** (só Chris): testar no jogo a opção da aba *Caos*.
3. **Inimigos aleatórios** (alfa): terminar o levantamento dos inimigos e levá-los ao aplicativo do Steam Deck e ao Archipelago.
4. **Portas aleatórias** (alfa): terminar partidas inteiras com elas e levá-las ao aplicativo do Steam Deck e ao Archipelago.

## Archipelago (beta)

O [Archipelago](https://archipelago.gg) é um randomizer multijogo: os itens do seu jogo podem ir parar nos jogos de
outros jogadores (e vice-versa), cada um no próprio jogo, ao mesmo tempo.

<p align="center"><img src="../images/messages_archipelago.gif" alt="Mensagens no jogo: itens recebidos e enviados a outros jogadores, com os ícones de itens do jogo" width="720"><br><sub>Os itens recebidos de outros jogadores e os que você envia aparecem no canto superior esquerdo, com o ícone do item do jogo — sem precisar olhar o app enquanto joga</sub></p>

**O que é preciso**: [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 ou mais recente, e
o app do randomizer.

### Preparação

1. **Instalar o mundo** (`re_hd_remaster.apworld`): aba *Archipelago* (*Preparar apworld / yaml*) do app, **Instalar o mundo no Archipelago**.
   À mão: o arquivo está na página de versões; vai na pasta `custom_worlds` do Archipelago. Só
   quem gera a partida precisa dele (normalmente o anfitrião).
2. **Criar seu `.yaml`**: escolha as opções nas abas do modo solo (personagem, dificuldade, armas, chaves e itens
   de enigma, faca e baú iniciais…), informe seu nome de jogador na aba *Archipelago* (*Preparar apworld / yaml*) e clique em **Criar meu
   arquivo .yaml**. Envie-o ao anfitrião, que gera a partida como para qualquer outro jogo.
3. **Conectar**: na aba *Archipelago* (*Jogar*), informe o servidor (endereço:porta), seu nome de jogador e a senha, se
   houver, e clique em **Ativar**. O cliente então inicia sozinho **com o jogo**: nenhuma janela para deixar
   aberta. No Linux / Steam Deck, a aba dá uma opção de inicialização para copiar na Steam (ainda não testada).
4. **Jogar**: comece um **novo jogo** com o personagem e a dificuldade do seu `.yaml`.

### No jogo

<p align="center"><img src="../images/logo_archipelago_tourne.gif" alt="Um item do Archipelago no jogo: o logo do Archipelago girando no chão da sala do gerador" width="480"><br><sub>Um item que pertence a outro jogador: o logo do Archipelago gira sobre si mesmo para ser bem visto</sub></p>

- **Itens do Archipelago** (os de outros jogadores): um pequeno logo do Archipelago. Ao pegá-lo, o jogo mostra o
  nome real do item e o dono (por exemplo *Map Bombs (Nefer)*); ele vai para o dono e nunca ocupa espaço no
  inventário, mesmo cheio.
- **Itens recebidos**: chegam ao **baú**. Como no começo nenhum baú é acessível sem chave, um **baú à distância**
  abre em qualquer lugar com a tecla **B** (teclado) ou **L3 + R3** (os dois analógicos pressionados, controle), a
  partir do primeiro item recebido. Ele é desativado para toda a partida assim que você entra numa sala com um baú
  de verdade (uma mensagem avisa).
- **Teclas do baú à distância**: mude-as na aba *Archipelago* do app, subaba *No jogo* (valem a partir do próximo início do jogo).
- **Itens de defesa** recebidos (adaga, granada de luz, bateria de lítio da Jill): direto para o **arsenal
  tático**, como ao pegá-los.
- **Objetivo**: chegar ao final avisa o servidor de que sua partida terminou.
- **Chaves e itens de enigma**: mesma lógica do modo solo, a partida sempre pode ser concluída.
- A **munição e as fitas de tinta** recebidas se somam ao espaço do baú que já as contém (até 255 por espaço, como no jogo), em vez de formar vários montinhos.
- **DeathLink** (caixa na aba *Archipelago* do app): quando você morre, os outros jogadores morrem; quando um deles morre, seu personagem morre assim que você tiver o controle (nunca durante uma porta ou uma cena). As mensagens de morte aparecem em vermelho.

### Limites da beta

- **Chris**: Muito fácil, Fácil, Normal e Especialista (*Mais uma vez*); **Jill**: Muito fácil, Fácil, Normal e
  Especialista (*Mais uma vez*).
- A opção **Sem lógica** não faz parte do Archipelago.

## Instalação

### Windows

1. Baixe `ResidentEvilHDRemasterRandomizer-v…-windows.zip` nas
   **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** e extraia onde quiser.
2. Abra `Resident Evil HD Remaster Randomizer.exe`. A pasta do jogo é encontrada sozinha (senão: **Procurar…**).
3. Página **Início**: clique em **Instalar a DLL** (uma vez). A página **Gerar uma semente** é liberada.
4. Escolha as opções e clique em **Gerar a seed** (deixe marcada “Instalar a seed no jogo”).
5. Inicie o jogo pela Steam com o **personagem e a dificuldade escolhidos no app** (Chris, Fácil por padrão).
   Para o Fácil, na pergunta sobre o seu estilo de jogo, escolha a 2ª resposta, **“II. Gamer”** (Normal: **“I. Old school”**). A partir de um
   save zerado (“Mais uma vez”), escolha a dificuldade pelo nome. Com outro personagem ou outra dificuldade, a
   seed não é aplicada.

Para trocar de seed: gere uma nova e reinicie o jogo. O app **se atualiza sozinho**: ele verifica ao abrir e a
cada 10 minutos enquanto fica aberto (ou na hora com o botão ⟳).

> **SmartScreen / antivírus**: o exe não é assinado (projeto amador). O Windows pode mostrar “O Windows
> protegeu o computador” → *Mais informações* → *Executar assim mesmo*. Alguns antivírus podem acusar a DLL por
> engano: ela usa um ponto de interrupção de hardware (como o Cheat Engine). Todo o código-fonte está neste
> repositório.

### Steam Deck / Linux

O app tem uma **versão Linux nativa** (sem Proton); o jogo continua rodando com Proton.

1. No **modo área de trabalho**, baixe `ResidentEvilHDRemasterRandomizer-v…-linux.tar.gz` e extraia.
2. Clique duas vezes em `Resident Evil HD Remaster Randomizer` (se precisar: botão direito → *Propriedades* →
   *Permissões* → “É executável”). O jogo é encontrado na sua biblioteca Steam, inclusive no cartão SD.
3. Página **Início**: **Instalar a DLL**, depois **Copiar** a opção de inicialização e colar uma vez na Steam
   (*Propriedades do jogo → Opções de inicialização*):
   ```
   WINEDLLOVERRIDES="xinput1_4=n,b" %command%
   ```
   Se você usa o **BhdTool** (ou outro mod em `dinput8.dll`), marque *Carregar também dinput8.dll*.
4. **Gerar a seed** e iniciar o jogo.

Opcional: execute `sh install.sh` na pasta extraída para adicionar o aplicativo ao menu de aplicativos (sem `sudo`; `uninstall.sh` o remove).

Para usar o app no **modo jogo**, clique em **Adicionar à Steam** na parte de baixo do app (com a Steam fechada):
ele é adicionado como jogo não Steam, com imagens e controles próprios (os botões controlam o app, trackpad
direito = mouse, trackpad esquerdo = rolagem). O botão **Sair**, no canto superior direito, fecha o app
corretamente.

**Voltar ao jogo original**: no app, **Desinstalar a DLL** (no Steam Deck, remova também a opção de inicialização).

## Uso

O app tem uma **barra lateral** à esquerda com oito páginas. Embaixo da barra: **Adicionar à Steam**, as
atualizações (canal **Estável** ou **Teste**) e o idioma («Automático» = idioma do sistema, senão inglês). O botão
☰ reduz a barra aos ícones. No topo de cada página: o estado do jogo (randomizer instalado, seed instalada) e o
botão **Iniciar o jogo**.

- **Início** — três etapas, cada uma com um ✓ quando concluída: a **pasta do jogo**, a **DLL do randomizer**
  (instalar, atualizar, desinstalar; no Linux / Steam Deck, a opção de inicialização para copiar na Steam) e a
  **seed instalada**.
- **Gerar uma semente** — liberada com a DLL instalada. Uma fileira de abas no topo: *Personagem e dificuldade*,
  *Arma/Item/Baú*, *Chaves e itens de enigma*, *Caos*, *Inimigos* e *Portas*.
  Cada opção é uma linha com seu interruptor e uma explicação, colorida conforme o risco (cinza: info, âmbar:
  cuidado, vermelho: pode tornar o jogo impossível); as listas (armas, chaves, itens de enigma…) se abrem sob sua
  opção. Chris e Jill são dois grandes cartões. Embaixo, o
  quadro **Sua seed** fica visível: personagem e dificuldade, número de opções ativas, **predefinições**
  (Descoberta, Clássico, Caos, ou as suas, salvas com um nome), a semente (o dado sorteia uma) e **Gerar a seed** —
  mesma semente + mesmas opções = mesmo resultado. Deixe marcada *Instalar a seed no jogo* para instalá-la direto
  (jogo fechado).
- **Minha seed** — **Dicas** (onde está cada item importante, zona e depois sala exata, e o que cada sala esconde;
  cada dica fica escondida até o clique) e três visões de spoiler, cada uma escondida atrás de um véu até clicar em
  *Mostrar o spoiler*: **Itens** (inventário inicial e todas as mudanças, em cores por tipo de item, com busca e
  ordenação), **Inimigos** e **Salas e portas** (aonde leva cada porta, qual chave ela pede e uma **busca de caminho**
  entre duas salas).
- **Qualidade de vida** — as configurações de imagem do jogo (resolução, frequência, tela cheia / janela / sem
  bordas, 30 / 60 / 90 / 120 FPS, sincronização vertical), pular portas e cursor oculto. Valem no próximo início do
  jogo.
- **Sons e músicas** — à parte das seeds; nada muda até você instalar a sua escolha. Embaralha as músicas, os ambientes e os efeitos do jogo
  (inimigos, armas, portas e cenários), ou coloca os seus arquivos no lugar (MP3, OGG, WAV, FLAC), ao acaso ou um por um com *Eu escolho*.
  Um botão restaura os sons originais. Os seus arquivos e os lugares deles podem ser compartilhados em um **pacote de sons**, sem nenhum som do jogo.
- **Archipelago** (beta) — quatro subpáginas: *Jogar* (conexão, DeathLink), *Preparar apworld / yaml*, *No jogo* (o
  baú à distância e suas teclas) e *Registro* (veja [Archipelago](#archipelago-beta)).
- **Ajudar o projeto** — o modo de levantamento (veja abaixo).
- **Créditos** — autor, testadores, agradecimentos.

As mensagens (seed gerada, DLL instalada…) aparecem numa faixa embaixo da janela que some sozinha. O app não escreve
na pasta do jogo enquanto o jogo está aberto.

**Controle**: o app não é mais usado com controle (mouse e teclado). Um app à parte, feito para o Steam Deck, está
disponível (arquivo `…-steamdeck.tar.gz`).

### Interface no jogo e tracker

Ativada por padrão e muito recomendada, principalmente com o Archipelago (aba **Qualidade de vida** para desligar: nada mais aparece, nem as mensagens
do Archipelago). **F1**, ou **LB + RB + Start** no controle, abre um menu de configurações sobre o jogo. O jogo não é pausado.

- **Tracker**, no mapa do jogo, nas salas já visitadas (exceto documentos e mapas): oculto, só pontos (padrão), pontos com importância, ou ícone do item
  com uma lista de nomes (com o Archipelago, também os itens dos outros jogadores). A tecla **T** o oculta ou mostra.
- **Durante o jogo**: uma grade levemente transparente de chaves, itens de enigma e armas (em cores: já obtido; escuro: ainda não) e, abaixo, uma pequena
  planta da sala onde você está, com você e os itens restantes. Tudo pode ser ajustado (a grade e a planta podem ser colocadas livremente, juntas ou separadas, e depois bloqueadas) ou desligado; **T** oculta ou mostra ambos.
- **Mensagens**: quais, frase completa ou curta, local, ícones, duração, tamanho, posição.
- **Nome da sala**, no canto superior direito (desligado por padrão).

A ideia foi inspirada no [PopTracker](https://github.com/black-sliver/PopTracker) e no [mod de mapa anotado](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/270).
O código, as imagens e os dados deles não foram reutilizados: tudo foi escrito para este projeto.

### Compatibilidade

- **BhdTool**: compatível (usa `dinput8.dll`, o randomizer usa `xinput1_4.dll`).
- **Outro mod que instale um `xinput1_4.dll`**: incompatível. O app o detecta e nunca mexe nele.

## Mods recomendados

### RESCALE 2.0

[RESCALE 2.0](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/102) (Arcturium) restaura os
2.500 cenários do jogo, os fundos pré-renderizados por onde o personagem anda: muito mais detalhes e uma imagem
mais limpa, na resolução original do jogo. Instalação: copie a pasta `nativePC` dele para a pasta do jogo,
substituindo os arquivos.

## Ajudar o projeto

Os itens já foram levantados em todas as dificuldades; em algumas ainda faltam os **inimigos** (os inimigos
aleatórios são provisórios nelas). Qualquer um pode ajudar jogando:

1. Atualize a DLL e remova a seed instalada (página **Início**), depois marque o **modo levantamento** (página **Ajudar o
   projeto**). Itens, inimigos e portas são levantados ao mesmo tempo.
2. Comece um jogo NOVO: em uma partida já iniciada, faltariam os itens pegos e os inimigos mortos.
3. Passe por todas as salas. Ao entrar, espere cerca de 2 segundos antes de pegar algo ou atirar, depois jogue
   normalmente.
4. Volte mais tarde às salas já vistas: os inimigos mudam ao longo da história (por exemplo, os Hunters chegam
   depois da Planta 42).
5. Abra o registro (botão **Abrir o registro**) e anexe a um
   [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues), informando personagem e dificuldade.

**Dica: o [BhdTool](https://github.com/eleval/BhdTool) economiza muito tempo** (ir para qualquer sala; menu
com **F5**).

## Relatar um problema

Abra um [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) e anexe
`randomizer_journal.txt` (botão **Abrir o registro**), com a seed, as opções, a plataforma e o que aconteceu.

## Para desenvolvedores

Veja a [versão em inglês](README.en.md#for-developers) (funcionamento, conteúdo do repositório, compilação).

## Créditos

- **Autor**: **Jojo / Michiyo** (Delage Jordan) — [perfil no GitHub](https://github.com/Michiy0).
- 🏅 **Grande beta tester**: **Nefer** (Quentin B) — “FAIBLE” · testes beta e boa parte do levantamento dos itens · levantamentos completos de Jill no Muito fácil e Normal, e de Chris no Normal · ajuda no levantamento dos inimigos · muitas ideias de funções e conselhos sobre o design do aplicativo
- 🏅 **Grande beta tester**: **Nico** (De Oliveira Gomes Nicolas) — “Number One Chris Fan” 👊 · levantamentos completos de Chris e Jill no Especialista · ajuda no levantamento dos inimigos · muitas ideias de funções e conselhos sobre o design do aplicativo · ideia do Chris disparando o lança-foguetes no trenó de Natal
- **Testes e levantamento dos itens**: **Arver** (Arnaud L.) — “J'ai pas la Ref” - StanX25 · levantamentos completos de Chris no Muito fácil e Jill no Fácil
- **Logotipo**: **Bana Tarbiflette** · ideia do dançarino do tema Halloween
- **[BhdTool](https://github.com/eleval/BhdTool)** (eleval, GPLv3): nomes e conexões das salas, o pular portas da aba *Qualidade de vida*, uma grande ajuda nos levantamentos. A correção do som do elevador do laboratório vem do mod Door Skip de FluffyQuack.
- **[Archipelago](https://archipelago.gg)**: o randomizer multijogos que permite jogar em multimundo. O **ARCtool** (FluffyQuack) serviu para explorar os arquivos do jogo.
- Inspirado em randomizers da comunidade (BioRand, o antigo randomizer de Benn Powell). Os dados de itens de Benn Powell foram comparados com nossos levantamentos. Obrigado a ele: conheça o jogo dele, [DeadOS](https://store.steampowered.com/app/1590850/DeadOS/), na Steam.

## Licença

GPLv3 — veja [LICENSE](../LICENSE).
