# Star Relay

Star Relay é um jogo **roguelike top-down** desenvolvido com **PGZero**, onde o jogador controla um astronauta em uma estação espacial hostil. O objetivo é ativar uma estação de relay coletando e entregando células de energia, enquanto gerencia o oxigênio e evita inimigos alienígenas.

---

## Visão geral do jogo

O mundo do jogo é organizado em um **grid**, com movimento suave entre as células.  
Todos os personagens e objetos são animados por **sprites em loop**, tanto em estado parado quanto em movimento.

O jogador precisa tomar decisões rápidas: explorar o mapa, coletar energia e retornar ao relay antes que o oxigênio acabe ou que os inimigos causem dano excessivo.

---

## Objetivo

Ativar a estação de relay acumulando **100% de carga de energia**.

- Cada célula de energia entregue adiciona **10%** de carga.
- Ao atingir 100%, o jogo é vencido.
- Se o oxigênio chegar a 0%, o jogo termina em derrota.

---

## Controles

- **Setas direcionais**: mover o astronauta
- **Mouse**:
  - Navegar pelo menu
  - Clicar para retornar ao menu após vitória ou derrota

---

## Mecânicas principais

### Movimento
- O jogo utiliza movimento baseado em grid.
- A transição entre células é **suave e animada**, não instantânea.
- Movimentos podem ser enfileirados para manter fluidez.

### Oxigênio
- O astronauta começa com **100% de oxigênio**.
- O oxigênio diminui continuamente com o tempo.
- Contato com inimigos causa dano adicional ao oxigênio.

### Células de energia
- Uma célula aparece em uma posição aleatória do mapa.
- Ao tocar a célula, o astronauta a coleta automaticamente.
- Enquanto carrega uma célula, o jogador deve retornar ao relay para entregá-la.
- Após a entrega, uma nova célula é gerada (até a vitória).

### Inimigos
- Existem múltiplos inimigos espalhados pelo mapa.
- Cada inimigo se movimenta aleatoriamente dentro de sua própria área.
- O contato com um inimigo causa dano ao oxigênio, com um pequeno tempo de recarga para evitar dano contínuo imediato.

---

## Estados do jogo

O jogo possui quatro estados principais:

- **Menu**  
  Tela inicial com opções para iniciar o jogo, ativar/desativar som e sair.

- **Jogo ativo**  
  Estado principal de gameplay.

- **Vitória**  
  Ocorre quando a carga do relay atinge 100%.

- **Derrota**  
  Ocorre quando o oxigênio do jogador se esgota.

Após vitória ou derrota, o jogador pode clicar para retornar ao menu principal.

---

## Animação de sprites

Todos os personagens e objetos animados utilizam **animação por frames**, alternando sprites em ciclos contínuos:

- Astronauta: animação de movimento e de estado parado.
- Inimigos: animação de movimento e idle.
- Células de energia: animação contínua.
- Relay: animação visual enquanto ativo.

A simples troca de sprites direcionais não é utilizada; todas as animações são baseadas em múltiplos frames.

---

## Execução

O jogo deve ser executado utilizando o PGZero.

Dentro da pasta do projeto, execute:

`pgzrun main.py`

Caso o comando `pgzrun` não esteja disponível diretamente:

`python -m pgzrun main.py`


---

## Tecnologias utilizadas

- Python 3
- PGZero
- Bibliotecas padrão:
  - `random`
  - `math`
- `Rect` do pygame (apenas para áreas e colisões)

---

## Observações finais

Star Relay foi projetado para ser simples, claro e coeso, priorizando:
- Lógica de jogo consistente
- Código organizado e legível
- Animações suaves
- Mecânicas compreensíveis e equilibradas

O projeto pode ser facilmente expandido com novos inimigos, mapas maiores ou mecânicas adicionais, mantendo a mesma base estrutural.
