# world.search(you); · Pixel Edition

[Python e Pygame](https://github.com/BrunoLimaGiacomi/WorldSearch-You/tree/python-pygame) · [C# no CMD](https://github.com/BrunoLimaGiacomi/WorldSearch-You/tree/csharp)

Duas carpas se procuram entre fotos, telhados, flores e túneis. Quando o sinal volta, o radar vira uma onda, a flor se multiplica e duas silhuetas de partículas se reencontram. A animação tem comandos digitados em tempo real, sem legendas da música.

![Prévia de 21 trechos da edição gráfica](preview.gif)

## Abrir no Windows

1. Coloque sua cópia de **world.search(you);**, de Mili, na pasta do projeto com o nome `worldsearch.mp3`. Sem o arquivo, o programa abre uma prévia silenciosa.
2. Para rodar o código, instale Python 3.11 a 3.13 de 64 bits e abra **Run.cmd**. A primeira execução usa a internet para instalar pygame-ce e NumPy em um ambiente virtual.
3. Para gerar **WorldSearch.exe**, abra **package.cmd**. Depois de compilado, o executável roda sem Python instalado. Mantenha o MP3 ao lado dele ou arraste o arquivo de áudio sobre o executável.
4. Clique em **Iniciar** ou aperte **Enter**. O botão **Final** pula para 4:21.

A tela de 1280 × 720 se ajusta à janela. O programa analisa o volume e 24 faixas de frequência do MP3 ao abrir. O carregamento pode levar alguns segundos.

| Controle | Ação |
|---|---|
| Espaço ou clique na cena | Pausar ou continuar |
| Clique na barra inferior | Escolher um ponto da faixa |
| ← e → | Voltar ou avançar 5 segundos |
| ↓ e ↑ | Ir para o início do trecho atual ou para o próximo |
| Home / J | Voltar ao início / pular para 4:21 |
| F / C | Alternar tela cheia / efeitos de tela |
| Esc | Sair |

## Testar ou capturar um quadro

No CMD, dentro da pasta do projeto, rode os comandos abaixo. A captura exige um nome de arquivo novo.

```bat
Run.cmd --preview --from 261.24
Run.cmd --from 85 --frame kitten.png
Run.cmd --no-fx
.venv\Scripts\python.exe -m unittest -v
```

Os testes verificam o roteiro, a renderização, os controles e, quando há um MP3 local, a reprodução com saída de áudio simulada.

O arquivo `score.tsv` marca 76 comandos em 22 trechos. A ordem das colunas é tempo em segundos, cena e comando. Os comandos são apenas texto da animação. O programa não os executa. Usei as [marcações de tempo da música](https://www.lyricdown.com/lrc/mili-world-search-you-11565042) como referência e ajustei as cenas à gravação de 4min55s. Uma versão com introdução diferente pode deslocar os cortes.

A música é de Mili. O repositório contém o código e a prévia visual, sem o MP3.
