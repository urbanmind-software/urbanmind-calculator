# UrbanMind Calculator 0.3.0

Aplicativo desktop offline em Python e Tkinter, com calculadora científica
e estação de análise estatística. Não exige bibliotecas Python externas.

## Instalação / atualização (Ubuntu e Debian)

Abra o pacote .deb no instalador gráfico ou use na pasta de download:
```bash
sudo apt install ./urbanmind-calculator_0.3.0_all.deb
```
O nome do pacote é o mesmo da versão 0.1.0, portanto a instalação atualiza a
versão anterior. Feche a calculadora antes de atualizar. Abra pelo menu de
aplicativos (UrbanMind) ou com urbanmind-calculator.
Desinstalação: sudo apt remove urbanmind-calculator.
Dependências do sistema: python3 e python3-tk.

## Calculadora

Use teclado ou botões. Ponto decimal, Enter para calcular, Esc para limpar.
Operações: sin(30)+sqrt(144) (DEG), log(1000), ln(e), fact(5), (2+3)^2,
200*10%. Multiplicação explícita: 2*pi, não 2pi. Em somas e subtrações, uma porcentagem
à direita usa o subtotal como base. Exemplos: `100−10%=90`, `100−10%−10%=81`,
`100+10%=110`. Em outros contextos, `10%=0,1`, `200×10%=20` e `200÷10%=2000`.
Para subtrair uma fração literal, use `100−10/100=99,9`. Por padrão, o histórico dura uma sessão.
Use a abertura de função para inserir argumento e fechar parêntese.
Resultados em ponto flutuante, não precisão arbitrária.

## Estação de análise estatística

Use o seletor superior para alternar entre Estatística e Gráficos. As duas áreas compartilham dados.

- Dados e estatística: digite X e, opcionalmente, Y. Use espaços, linhas,
  ponto-e-vírgula ou vírgulas como separadores de números com ponto decimal.
  Para vírgula decimal, marque a opção e separe valores com ; ou linhas.
  Clique em Exemplo para carregar dados artificiais e testar.
- Calcular estatísticas: média, mediana, moda, mínimo, máximo, soma, amplitude,
  quartis, IQR, P10, P90 e percentil personalizado, variância e desvio padrão
  amostral (n-1) e populacional (n).
- Quartis e percentis: interpolação linear do índice (n-1)*p/100.
  Se todos os valores distintos, a moda é apresentada como inexistente.
- X/Y: descritivas independentes; covariância, Pearson, regressão simples
  y=a+b*x e R² quando houver pares de mesmo tamanho, n>=2 e variância
  adequada. Valores indefinidos aparecem explicitamente.
- CSV: UTF-8/UTF-8 com BOM, máximo 5 MB, 10.000 linhas, 100 colunas.
  Escolha separador (;, vírgula ou TAB), cabeçalho, vírgula decimal e colunas
  X/Y. Valores ausentes, não numéricos e não finitos não são descartados
  automaticamente: o programa alerta e interrompe a importação.
- Exportação: grava o último cálculo em CSV UTF-8 BOM, delimitador ;,
  decimal ponto. Recalcule após modificar os dados.
- Gráficos: histograma de X, boxplot de X com regra 1,5 IQR e outliers,
  dispersão X/Y com reta de regressão (se definida), e f(x) em radianos.
  Escolha o tipo e clique em Gerar gráfico. Funções usam 501 amostras,
  domínios inválidos geram lacunas; descontinuidades aproximadas, sem
  garantia de capturar todas. O desktop exporta o gráfico em SVG pelo menu Arquivo.

Limite de 10.000 números por variável e magnitude máxima de 1e100 na análise.
A versão é um protótipo de cálculo exploratório, não aplicação certificada.



## Acesso e distribuição

Linux e HTML foram testados manualmente na RC1. Windows passou nos testes automatizados e aguarda teste manual. O APK fornecido é o de teste da RC1, validado em aparelho Android. Ele usa assinatura temporária e não é um instalador estável para distribuição em loja.


- [Abrir no navegador](https://urbanmind-software.github.io/urbanmind-calculator/mobile/)
- [Downloads publicados](https://github.com/urbanmind-software/urbanmind-calculator/releases)
- [Compilações de teste](https://github.com/urbanmind-software/urbanmind-calculator/actions)

A versão online muda quando a branch main é publicada no Pages. O envio da branch development/v0.3.0 gera artefatos de teste no Actions, sem criar uma release.

## Uso

Alterne pelo seletor ou pelos atalhos Ctrl+1 a Ctrl+5. Os modos são Padrão, Científica, Financeira, Estatística e Gráficos. O menu Ferramentas inclui unidades, câmbio manual, datas, porcentagens, proporções, equações, matrizes e números aleatórios.

Price e SAC mostram simulações de pagamentos mensais sem impostos, seguros ou tarifas. A última parcela zera o saldo e os valores podem variar em centavos por arredondamento. Os aportes ocorrem no fim de cada mês.

A interface usa português. Os títulos de menu têm opções em inglês e espanhol. No desktop, Ctrl+S grava arquivos .umcalc e Ctrl+P abre a prévia de impressão. As sessões contêm dados sem criptografia. No HTML e no Android, o menu Arquivo guarda uma sessão local por navegador ou aplicativo, quando houver armazenamento disponível. Dados de navegação apagados também removem a sessão. Evite guardar informações sensíveis em dispositivos compartilhados. Use CSV para transferir dados. No Android, cole e copie o texto CSV.

## Compilação e testes

- Linux com Python 3 e Tk. Execute `python3 app.py`, depois `bash packaging/build-deb.sh` para gerar o pacote.
- Windows com Python 3.12, Tcl/Tk e Inno Setup 6. Use `packaging/build-windows.ps1`.
- HTML offline. Abra `mobile/index.html` em navegador atualizado com BigInt. O site usa a mesma página no endereço principal e em /mobile/ e conserva a apresentação em /sobre.html.
- Android 8 ou superior com WebView atualizado. Use JDK 17, SDK 35 e Gradle 8.9 com `gradle -p android :app:assembleDebug`. O APK de teste usa o identificador com sufixo .test e assinatura temporária do runner. Preserve uma chave permanente fora do repositório para versões estáveis. Não distribua a compilação debug como versão de loja.
- Testes locais com `python3 -m unittest discover -s tests -v` e `node mobile/test.js`. A interface desktop requer vídeo ou Xvfb. O teste de navegador usa Playwright e Chromium.

## English

UrbanMind Calculator is an offline desktop and web calculator with standard, scientific, financial, statistics and plotting modes. Use the mode picker or Ctrl+1 through Ctrl+5. Linux and Windows share a Python/Tk desktop application. Android loads the standalone web interface locally. The Android RC is a separate debug build for testing. Release downloads and test builds are listed above.
