# Resident Evil HD Remaster Randomizer (PC / Steam)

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
- **Qualidade de vida**: pular portas, janela sem bordas, 120 FPS, cursor do mouse escondido e as configurações
  de tela do jogo, integrados; além dos botões **Iniciar o jogo** e **Adicionar à Steam** (com imagens próprias
  da Steam).
- **Chris e Jill**: Chris no Fácil (Normal e Difícil provisórias), Jill no Muito fácil, em novo jogo e em
  *Mais uma vez*.
- **Windows e Steam Deck**: um app para Windows e um app Linux nativo para o Steam Deck. O app também pode ser
  usado com **controle** (e com os trackpads no Steam Deck).
- **9 idiomas**: inglês, francês, alemão, italiano, japonês, espanhol, português, russo e chinês (por padrão,
  o idioma do sistema).
- **Projeto comunitário**: qualquer jogador pode ajudar a levantar os itens do jogo com o modo levantamento
  integrado.
- **Suporte ao Archipelago em preparação**: veja [Archipelago](#archipelago-em-breve).

## Imagens

<p align="center"><img src="../images/avant_apres.gif" alt="A mesma sala no jogo original e com o randomizer" width="640"><br><sub>A mesma sala, jogo original e depois randomizer: a adaga sobre a mesa agora é uma erva verde, e a espingarda pendurada na parede foi trocada por um pente de pistola — visíveis na hora, sem pegar nada</sub></p>

<table>
<tr>
<td align="center"><img src="../images/appli_generer_en.png" alt="Gerar uma semente" width="420"><br><sub>Gerar uma semente: chaves e itens de enigma</sub></td>
<td align="center"><img src="../images/appli_installation_en.png" alt="Instalação" width="420"><br><sub>Instalação: a DLL em um clique</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_difficulte_en.png" alt="Personagem e dificuldade: qual resposta escolher no jogo" width="420"><br><sub>Personagem e dificuldade: qual resposta escolher no jogo</sub></td>
<td align="center"><img src="../images/appli_spoiler_en.png" alt="Spoiler" width="420"><br><sub>Spoiler: a lista completa de mudanças, colorida por tipo de item</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_options_en.png" alt="Para os loucos: só o final garantido, sem lógica, estufa, sinalizadores, emblema dourado" width="420"><br><sub>Para os loucos: só o final garantido, sem lógica, estufa, sinalizadores, emblema dourado</sub></td>
<td align="center"><img src="../images/appli_armes_en.png" alt="Armas: armas aleatórias, arma e faca iniciais, cantil" width="420"><br><sub>Armas: armas aleatórias, arma e faca iniciais, cantil</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_indices_en.png" alt="Dicas: uma de cada vez" width="420"><br><sub>Dicas: uma de cada vez</sub></td>
<td align="center"><img src="../images/appli_qualite_en.png" alt="Qualidade de vida: configurações de tela, pular portas, cursor escondido" width="420"><br><sub>Qualidade de vida: configurações de tela, pular portas, cursor escondido</sub></td>
</tr>
</table>

## Situação

| Disponível | Em breve |
|---|---|
| Chris, dificuldade Fácil (jogo inteiro levantado, laboratório incluído); **Chris, Normal e Difícil: provisórias** (nosso levantamento no Fácil mais os dados de Benn Powell, conferidos com levantamentos curtos; chaves e itens importantes só vão para locais seguros); **Jill, Muito fácil** (jogo inteiro levantado por Nefer, novo jogo e *Mais uma vez*; lógica das chaves adaptada: gazua, isqueiro, lança-granadas; opção garrafas vazias do V-JOLT, aleatórias ou sempre antes da Planta 42; a testar no jogo) | Outras dificuldades |
| 164 locais: munição (pistola, espingarda e magnum), ervas verdes, vermelhas e azuis, fitas, adagas, granadas de luz, pistola de autodefesa, sprays e kits de primeiros socorros | — |
| Opções **Chaves aleatórias** e **Itens de enigma aleatórios**, **com lógica**: o jogo sempre pode ser terminado (uma chave nunca fica atrás da porta que abre). Cada item pode ser marcado ou desmarcado; os 3 discos MO um por um. Mansão, pátio, residência e laboratório, enigmas incluídos | O espécime de abelha e a isca sem anzol (o enigma do aquário trava se forem movidos) |
| **Itens visíveis no chão**: o novo item aparece na sala e na prévia, inclusive itens largados ou revelados durante o jogo (coleira do cão, emblemas do túmulo), itens obtidos ao examinar algo (emblema da lareira, anzol) e itens pegos durante uma cena curta; opção **Baú inicial aleatório** (também em *Mais uma vez*); opção **Chave do armário desde o início** | — |
| Opção **Armas aleatórias**, escolhendo quais armas misturar (pistola, espingarda, espingarda de assalto, magnum; lança-granadas com Jill) e **Arma garantida no início** (no inventário ao começar, com munição; com Jill, substitui a pistola inicial); opção **Faca inicial aleatória** (você pode começar sem arma!); modelos reais no chão para a faca (a própria faca com Jill), a Samurai Edge e o lança-foguetes ilimitados | O lança-chamas como arma comum, inimigos aleatórios, portas aleatórias |
| **Cantil**: cantil aleatório (sempre encontrável) e cantil já cheio (2 cargas) | — |
| Seção **Diversão**: **armas bônus** (Samurai Edge e lança-foguetes com munição ilimitada, cada uma no lugar de um item aleatório) e **cápsula de combustível já cheia** (explode se você correr, for atingido ou atirar!). **Para os loucos**: itens importantes na estufa, **sinalizadores em qualquer lugar**, **emblema dourado embaralhado**, **lança-chamas embaralhado** (Chris: tenha-o consigo antes de pegar o item do corredor da rocha, a porta se fecha atrás de você), **pistola de autodefesa possível no início** (com a arma garantida, a pistola de autodefesa, de uma só bala, pode sair como qualquer arma), **só o final garantido** e **sem lógica** (caos puro, o jogo quase sempre trava) | — |
| Aba **Dicas**: onde está cada item importante (área, depois sala exata) e se cada sala esconde algo, cada dica oculta até o clique, com barra de busca. **Spoiler** com um código de cores por tipo de item (chaves, itens de enigma, armas, cura, munição, fitas, itens de defesa), munição das armas escrita por extenso e inventário inicial | — |
| Aba **Qualidade de vida**: **pular portas** (sem animação de abertura), **janela sem bordas**, **120 FPS** (sem bordas ou em janela), **cursor do mouse escondido** e as configurações de tela do jogo (resolução, taxa de atualização, sincronização vertical); botões **Iniciar o jogo** e **Adicionar à Steam** (atalho não Steam com imagens próprias e, no Steam Deck, controles próprios: trackpad direito = mouse, trackpad esquerdo = rolagem) | — |
| Windows e **Steam Deck** (testado no jogo com Proton, inclusive no cartão SD); Linux. **Suporte a controle** no app: direcional para se mover, A para confirmar, B para cancelar, LT / RT para trocar de aba, LB / RB para as subabas, analógico direito para rolar | **[Archipelago](#archipelago-em-breve)** |

**Versão do jogo necessária**: o `bhd.exe` atual da Steam (9.640.360 bytes). O app verifica isso; com qualquer
outra versão, o randomizer fica inativo e o jogo não é alterado.

## O que ainda falta fazer

O randomizer já pode ser jogado, mas ainda há muito previsto, mais ou menos nesta ordem:

1. **Jill**: testar no jogo (lógica das chaves, modelo da faca no chão, garrafas do V-JOLT).
2. **Outras dificuldades**: Chris Normal e Difícil já podem ser jogadas (provisórias); depois, Jill no Normal e
   no Difícil (a partir dos dados de Benn Powell, conferidos no jogo), e então Chris Muito fácil e Jill Fácil, que
   ainda precisam ser levantadas.
3. **O lança-chamas** (só Chris): testar no jogo a opção *Para os loucos*.
4. **Inimigos aleatórios**: misturar os inimigos de cada sala.
5. **Portas aleatórias**: cada porta leva a outra sala.
6. **[Archipelago](#archipelago-em-breve)**: multimundo com outros jogos. Os itens recebidos de outros jogadores
   serão mostrados **no jogo**.

## Archipelago (em breve)

<p align="center"><img src="../images/messages_archipelago.gif" alt="Mensagens no jogo: itens recebidos e enviados a outros jogadores, com os ícones de itens do jogo" width="720"><br><sub>Já funciona no jogo (demonstração com mensagens de exemplo): os itens recebidos de outros jogadores e os que você envia aparecem no canto superior esquerdo, com o ícone do item do jogo — sem precisar olhar o app enquanto joga</sub></p>

O [Archipelago](https://archipelago.gg) é um randomizer multijogo: os itens do seu jogo podem acabar nos jogos
de outros jogadores (e vice-versa), cada um no seu próprio jogo, ao mesmo tempo. O suporte a Resident Evil HD
Remaster está em preparação: a aba *Archipelago* do app já mostra o formulário de conexão (desativado) e o que
ainda falta fazer. As chaves com lógica estão prontas desde a v0.9.8.

## Progresso do levantamento

Porcentagem de salas levantadas em um **novo jogo**, por personagem e dificuldade (veja
[Ajudar o projeto](#ajudar-o-projeto)). Detalhes na [versão em inglês](README.en.md#survey-progress).

<img src="../images/progression_en.svg" alt="Progresso do levantamento" width="800">

## Instalação

### Windows

1. Baixe `ResidentEvilHDRemasterRandomizer-v…-windows.zip` nas
   **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** e extraia onde quiser.
2. Abra `Resident Evil HD Remaster Randomizer.exe`. A pasta do jogo é encontrada sozinha (senão: **Procurar…**).
3. Aba **Instalação**: clique em **Instalar a DLL** (uma vez). A aba **Gerar uma semente** é liberada.
4. Escolha as opções e clique em **Gerar a seed** (deixe marcada “Instalar a seed no jogo”).
5. Inicie o jogo pela Steam com o **personagem e a dificuldade escolhidos no app** (Chris, Fácil por padrão).
   Para o Fácil, na pergunta sobre o seu estilo de jogo, escolha a 2ª resposta, **“II. Gamer”**. A partir de um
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
3. Aba **Instalação**: **Instalar a DLL**, depois **Copiar** a opção de inicialização e colar uma vez na Steam
   (*Propriedades do jogo → Opções de inicialização*):
   ```
   WINEDLLOVERRIDES="xinput1_4=n,b" %command%
   ```
   Se você usa o **BhdTool** (ou outro mod em `dinput8.dll`), marque *Carregar também dinput8.dll*.
4. **Gerar a seed** e iniciar o jogo.

Para usar o app no **modo jogo**, clique em **Adicionar à Steam** na parte de baixo do app (com a Steam fechada):
ele é adicionado como jogo não Steam, com imagens e controles próprios (os botões controlam o app, trackpad
direito = mouse, trackpad esquerdo = rolagem). O botão **Sair**, no canto superior direito, fecha o app
corretamente.

**Voltar ao jogo original**: no app, **Desinstalar a DLL** (no Steam Deck, remova também a opção de inicialização).

## Uso

O app tem oito abas e um seletor de idioma no canto superior direito (“Automático” = idioma do sistema).

- **Instalação** — pasta do jogo, estado do randomizer e da seed instalada, instalar / atualizar /
  desinstalar a DLL (e a opção de inicialização no Steam Deck).
- **Gerar uma semente** — com oito subabas:
  - *Personagem e dificuldade*: Chris (Fácil; Normal e Difícil provisórias) ou Jill (Muito fácil); o que só
    existe para um personagem só aparece com ele;
  - *Opções*: itens visíveis no chão, baú inicial aleatório;
  - *Armas*: armas aleatórias (com a lista de armas), arma garantida no início, faca inicial aleatória; abaixo, o
    *Cantil* (aleatório, já cheio);
  - *Chaves e itens de enigma*: chaves e itens de enigma aleatórios, cada um com sua lista (*Disco MO* abre os
    3 discos, *Chave velha* as 5 chaves velhas); com Jill, um terceiro cartão: *Garrafas vazias (V-JOLT)*;
  - *Para os loucos*: só o final garantido; sem lógica; itens importantes na estufa; sinalizadores em qualquer
    lugar; emblema dourado embaralhado; lança-chamas embaralhado (Chris: pegue o item do corredor da rocha só com
    o lança-chamas, a porta se fecha atrás de você); pistola de autodefesa possível no início;
  - *Inimigos*: inimigos aleatórios (em breve);
  - *Portas*: portas aleatórias, cada porta leva a outra sala (em breve);
  - *Diversão*: armas bônus (Samurai Edge, lança-foguetes ou os dois) e cápsula de combustível já cheia;
  - **Gerar a seed**, com a seed (ou “Aleatória”) ao lado — mesma seed + mesmas opções = mesmo resultado.
- **Spoiler** — o inventário inicial e a lista completa de mudanças em uma tabela, colorida por tipo de item,
  com busca e ordenação, escondida até você marcar *Mostrar o spoiler*.
- **Dicas** — onde está cada item importante e se cada sala esconde algo; cada célula fica oculta até o clique,
  com barra de busca. Os itens têm as mesmas cores do spoiler.
- **Qualidade de vida** — as configurações de tela do jogo (resolução, taxa de atualização, tela cheia / janela /
  janela sem bordas, 30 / 60 / 120 FPS, sincronização vertical; o que não vale para o modo escolhido fica cinza),
  depois pular portas e cursor escondido. Aplicado na próxima vez que o jogo for iniciado.
- **Archipelago** — em breve.
- **Ajudar o projeto** — modo levantamento e barras de progresso.
- **Info** — os créditos e um link para esta página.

Na parte de baixo da janela, **Iniciar o jogo** abre o jogo pela Steam, e **Adicionar à Steam** adiciona o app à
sua biblioteca da Steam com as imagens (feche a Steam antes).

**Controle**: assim que você toca em um controle, uma moldura vermelha mostra o elemento escolhido. Direcional ou
analógico esquerdo para se mover, **A** para confirmar (abrir uma lista suspensa e depois A para escolher), **B**
para cancelar, **LT / RT** para trocar de aba, **LB / RB** para as subabas, analógico direito para rolar; LT / RT
e LB / RB aparecem dos dois lados das abas. Mexer o mouse volta ao modo mouse.

### Compatibilidade

- **BhdTool**: compatível (usa `dinput8.dll`, o randomizer usa `xinput1_4.dll`).
- **Outro mod que instale um `xinput1_4.dll`**: incompatível. O app o detecta e nunca mexe nele.

## Mods recomendados

Pular portas, janela sem bordas, 120 FPS e cursor escondido agora estão integrados ao randomizer (aba
**Qualidade de vida**): não é mais preciso um mod de conforto à parte.

### RESCALE 2.0

[RESCALE 2.0](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/102) (Arcturium) restaura os
2.500 cenários do jogo, os fundos pré-renderizados por onde o personagem anda: muito mais detalhes e uma imagem
mais limpa, na resolução original do jogo. Instalação: copie a pasta `nativePC` dele para a pasta do jogo,
substituindo os arquivos.

## Ajudar o projeto

O randomizer só mistura itens já **levantados**. Qualquer um pode ajudar jogando:

1. Aba **Ajudar o projeto** → marque o **modo levantamento** (DLL instalada).
2. Comece um **novo jogo**.
3. Visite as salas sem pegar nada; fique cerca de 2 segundos em cada uma.
4. Abra o registro (botão **Registro do jogo**) e anexe a um
   [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues), informando personagem e dificuldade.

**Dica: o [BhdTool](https://github.com/eleval/BhdTool) economiza muito tempo** (ir para qualquer sala; menu
com **F5**).

## Relatar um problema

Abra um [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) e anexe
`randomizer_journal.txt` (botão **Registro do jogo**), com a seed, as opções, a plataforma e o que aconteceu.

## Para desenvolvedores

Veja a [versão em inglês](README.en.md#for-developers) (funcionamento, conteúdo do repositório, compilação).

## Créditos

- **Autor**: **Jojo / Michiyo** (Delage Jordan) — [perfil no GitHub](https://github.com/Michiy0).
- 🏅 **Grande beta tester**: **Nefer** (Quentin B) — testes beta e boa parte do levantamento dos itens
- **Testes e levantamento dos itens**: **Nico** (De Oliveira Gomes Nicolas) — “Number One Chris Fan” 👊
- **[BhdTool](https://github.com/eleval/BhdTool)** (eleval, GPLv3): nomes e conexões das salas, o pular portas da aba *Qualidade de vida*, uma grande ajuda nos levantamentos. A correção do som do elevador do laboratório vem do mod Door Skip de FluffyQuack.
- Inspirado em randomizers da comunidade (BioRand, o antigo randomizer de Benn Powell). As dificuldades provisórias usam os dados de itens do randomizer de Benn Powell.

## Licença

GPLv3 — veja [LICENSE](../LICENSE).
