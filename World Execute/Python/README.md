# world.execute(me); em Python e Pygame

Um videoclipe interativo em ASCII para **world.execute(me);**, da Mili. O planeta gira em 3D, a tangente acompanha a senoide, e o coração se parte em 1.700 partículas. O nível do áudio controla o pulso das figuras e dos medidores.

![Trechos das animações renderizadas pelo player](preview.gif)

A prévia reúne 19 trechos curtos. Além das cenas matemáticas, ela atravessa as variações narrativas de união, isolamento, restauração, jaula final, eclipse reverso e encerramento. A reprodução completa usa uma tela de 1280 × 720 que se ajusta à janela. Há efeitos de brilho e distorção. Pressione **C** para desligar as linhas de varredura, o brilho e as falhas de imagem.

## Abrir no Windows

1. Instale Python 3.11, 3.12 ou 3.13 de 64 bits. A versão testada foi 3.13 no Windows 11.
2. Baixe e extraia o repositório. Coloque sua cópia da faixa na pasta do projeto com o nome `ghost.mp3`. A música não está incluída.
3. Abra **Run.cmd**. Na primeira vez, o script cria um ambiente virtual e instala Pygame Community Edition e NumPy. Essa etapa precisa de internet.
4. Escolha **Iniciar** ou **Ir para 01:53**. Sem o MP3, o player oferece uma prévia silenciosa com pulsos simulados.

Você também pode arrastar um MP3 para **Run.cmd**. Para gerar o executável independente, abra **package.cmd**. O arquivo **WorldExecute.exe** será criado ao lado do script. Mantenha `ghost.mp3` na mesma pasta do executável ou arraste o áudio sobre ele.

## Controles

| Tecla ou ação | Função |
| --- | --- |
| Espaço ou clique na imagem durante a música | Pausar e continuar |
| Clique na barra inferior | Saltar para o ponto escolhido |
| ← ou → | Voltar ou avançar cinco segundos |
| J | Ir para o coração partido em 1:53 |
| Home | Reiniciar a faixa |
| F | Alternar tela cheia |
| C | Alternar efeitos CRT |
| Esc | Sair |

## Exemplos no PowerShell

```powershell
.\Run.cmd --preview --from 19
.\Run.cmd --from 113
.\Run.cmd "C:\Musicas\faixa.mp3" --offset 0.2
.\Run.cmd --from 113 --frame coracao.png
.\Run.cmd --no-crt
```

Os tempos são em segundos. Um ajuste positivo atrasa a imagem para acomodar silêncio extra na abertura. A montagem usa a gravação de aproximadamente 3min32s. Arquivos de outras durações ou edições podem sair de sincronia. O player decodifica a faixa inteira em memória para saltar diretamente entre amostras.

## Desenvolvimento

- `score.json` contém as 89 marcações, legendas, comandos e nomes das cenas.
- `playback.py` controla a posição do áudio e calcula a intensidade a cada 20 ms.
- `player.py` controla a janela, os atalhos e a interface.
- `painter.py` desenha o céu, os caracteres e os efeitos CRT.
- `cosmos.py`, `geometry.py`, `portraits.py` e `scenes.py` compõem as animações.

Para testar sem alto-falantes, monitor ou MP3, rode os comandos a seguir na raiz do projeto.

```powershell
.\setup.cmd
.\.venv\Scripts\python.exe -m unittest -v
```

O programa usa o módulo `pygame` fornecido pelo pacote `pygame-ce`. Em outros sistemas com Python compatível, instale `requirements.txt` em um ambiente virtual e execute `python player.py`. O desenho das fontes pode variar.

## Créditos

Música de Mili. A sequência parte da [versão em C# de BrunoLimaGiacomi](https://github.com/BrunoLimaGiacomi/Execute.SingAlone-Me-), derivada do [projeto de Kritzkingvoid](https://github.com/Kritzkingvoid/Execute.SingAlone-Me-). As marcações de tempo da [versão de álbum](https://www.lyricdown.com/lrc/mili-world-execute-me-1039162) serviram de referência para a montagem em C#.
