# world.search(you); · CMD Edition

[C# no CMD](https://github.com/BrunoLimaGiacomi/WorldSearch-You/tree/csharp) · [Python e Pygame](https://github.com/BrunoLimaGiacomi/WorldSearch-You/tree/python-pygame)

Uma borboleta abre as asas no terminal. A busca passa por fotos, um gato, um radar, um coração pulsante, um jardim e um túnel de polígonos. Cada quadro é escrito direto no console do Windows com caracteres ASCII e 16 cores. As duas linhas abaixo dos desenhos mostram o comando anterior e o atual, sem legendas da música.

![Prévia de 21 trechos do console em 96 por 28 caracteres](preview.gif)

## Abrir no Windows

1. Coloque a sua cópia de **world.search(you);**, de Mili, na pasta do projeto como `worldsearch.mp3`. Sem ela, o programa abre uma prévia silenciosa.
2. Abra **Run.cmd** e pressione **Enter**. Na primeira vez, o script baixa [NAudio 1.10.0](https://www.nuget.org/packages/NAudio/1.10.0) do NuGet, confere o SHA-256 e compila com o C# do .NET Framework 4.x. Use Windows com Windows PowerShell 5.1 e .NET Framework instalado.
3. Experimente uma janela de **96 colunas por 28 linhas** ou maior. O mínimo é 40 × 14. As cores dependem do tema do terminal.

| Tecla | Ação |
|---|---|
| Espaço | Pausar ou continuar |
| ← e → | Voltar ou avançar 5 segundos |
| Home | Voltar ao início |
| J | Pular para 4:21 |
| Esc | Sair |

O programa calcula o volume em blocos de cerca de 25 milissegundos e usa a posição do dispositivo de áudio para marcar o tempo. A prévia silenciosa usa pulsos simulados.

## Compilar e testar

Use o primeiro comando para recompilar depois de editar o código ou o roteiro. A pasta `bin` recebe o programa, a biblioteca, o roteiro e uma cópia local do MP3, se houver. O áudio da raiz do projeto tem preferência.

```bat
powershell -NoProfile -ExecutionPolicy Bypass -File build.ps1
Run.cmd --from 261.24
Run.cmd --preview --from 85
Run.cmd --frame 85 > kitten.txt
powershell -NoProfile -ExecutionPolicy Bypass -File test.ps1
```

O teste percorre três tamanhos de terminal a cada 100 ms da música. Acrescente `-Device` ao final da linha de teste para também tocar pequenos trechos entre 4:52 e 4:54 e verificar o relógio de áudio, a pausa e os saltos.

O arquivo `score.tsv` marca 76 comandos em 22 trechos. A ordem das colunas é tempo em segundos, cena e comando. Os comandos são apenas texto da animação. O programa não os executa. Usei as [marcações de tempo da música](https://www.lyricdown.com/lrc/mili-world-search-you-11565042) como referência e ajustei as cenas à gravação de 4min55s. Uma versão com introdução diferente pode deslocar os cortes.

A música é de Mili. O repositório contém o código e a prévia visual, sem o MP3.
