# Auto Screenshot Dataset Creator

Aplicação desktop em Python para gerar datasets de imagens automaticamente capturando uma área específica da tela em intervalos configuráveis.

O que o app faz
- Captura screenshots automaticamente com FPS configurável.
- Permite definir a área exata da captura com `X`, `Y`, `W` e `H`.
- Permite redimensionar a imagem final para um tamanho fixo, como `224 x 224`.
- Salva as imagens com nome automático, como `gato1.png`, `gato2.png`, `gato3.png`.
- Para sozinho ao atingir o limite de imagens.
- Mostra contador em tempo real e status de execução.
- Permite visualizar a área selecionada com destaque em vermelho.
- Permite selecionar a área com o mouse, arrastando sobre uma captura da tela.
- Possui botão `Reset` para parar a captura, zerar a contagem e reler os dados informados.

Requisitos
- Python 3.8+
- Windows
- Dependências instaladas com:

```bash
python -m pip install -r requirements.txt
```

Como usar
1. Execute o aplicativo:

```bash
python app.py
```

2. Escolha a pasta de saída em `Output folder`.
3. Defina o nome base em `Base name`.
4. Configure `FPS` com a taxa de captura desejada.
5. Defina `Limit` com a quantidade máxima de imagens.
6. Defina a área da captura:
- Manualmente, preenchendo `X`, `Y`, `W` e `H`.
- Ou usando `Select Area`, que abre uma tela de seleção por arraste.
7. Se quiser, informe `Final size` para redimensionar a imagem salva.
8. Clique em `Start` para iniciar.
9. Use `Pause` para pausar e continuar.
10. Use `Reset` para parar, zerar a contagem e voltar ao estado inicial com os campos já preenchidos.

Botões e atalhos
- `Start`: inicia a captura.
- `Pause`: pausa ou retoma a captura.
- `Reset`: interrompe a captura atual, zera o contador, limpa o preview e relê as configurações informadas.
- `Show Area`: mostra no preview a área configurada com borda vermelha.
- `Select Area`: abre uma seleção por arraste para preencher automaticamente `X`, `Y`, `W` e `H`.
- `F8`: alterna entre iniciar e pausar, se a biblioteca `keyboard` estiver funcionando no seu Windows.

Nomeação dos arquivos
- As imagens são salvas como `nomeBase1.png`, `nomeBase2.png`, `nomeBase3.png` e assim por diante.
- Exemplo: se o nome base for `gato`, os arquivos serão `gato1.png`, `gato2.png`, `gato3.png`.

Exemplo prático
Se você quer capturar uma área central da tela e salvar 500 imagens redimensionadas para `224 x 224`:
1. Use `Select Area` para marcar a região.
2. Coloque `224` e `224` em `Final size`.
3. Defina `Limit` como `500`.
4. Escolha a pasta de saída.
5. Clique em `Start`.

Observações
- No Windows, o módulo `keyboard` pode exigir executar o terminal como administrador para hotkeys globais funcionarem.
- Se a seleção por arraste cobrir monitores diferentes, o preview usa a tela virtual para manter a referência visual.
- O app foi feito para ser simples de expandir depois, mantendo captura, controle e interface separados no mesmo arquivo.
