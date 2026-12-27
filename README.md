# UrbanMind Scientific Calculator 0.2.0

Aplicativo desktop offline em Python e Tkinter, com calculadora científica
e estação de análise estatística. Não exige bibliotecas Python externas.

## Instalação / atualização (Ubuntu e Debian)

Abra o pacote .deb no instalador gráfico ou use na pasta de download:
```bash
sudo apt install ./urbanmind-calculator_0.2.0_all.deb
```
O nome do pacote é o mesmo da versão 0.1.0, portanto a instalação atualiza a
versão anterior. Feche a calculadora antes de atualizar. Abra pelo menu de
aplicativos (UrbanMind) ou com urbanmind-calculator.
Desinstalação: sudo apt remove urbanmind-calculator.
Dependências do sistema: python3 e python3-tk.

## Calculadora

Use teclado ou botões. Ponto decimal, Enter para calcular, Esc para limpar.
Operações: sin(30)+sqrt(144) (DEG), log(1000), ln(e), fact(5), (2+3)^2,
200*10%. Multiplicação explícita: 2*pi, não 2pi. O operador % converte o
operando anterior em sua centésima parte. Memória e histórico são da sessão.
Use a abertura de função para inserir argumento e fechar parêntese.
Resultados em ponto flutuante, não precisão arbitrária.

## Estação de análise estatística

Clique em **Estatística e gráficos**. A janela abre com duas abas.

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
  garantia de capturar todas. Gráficos são exibidos na janela, sem exportação
  de imagens na versão 0.2.

Limite de 10.000 números por variável e magnitude máxima de 1e100 na análise.
A versão é um protótipo de cálculo exploratório, não aplicação certificada.



## Usar e baixar

- **Usar online:** [UrbanMind Calculator no navegador](https://urbanmind-software.github.io/urbanmind-calculator/mobile/)
- **Android:** [baixar APK de teste](https://github.com/urbanmind-software/urbanmind-calculator/releases/tag/v0.2.0)
- **Ubuntu/Debian:** baixe o arquivo `.deb` na mesma release.
- **Código-fonte:** este repositório público.

A página inicial do projeto está em
[urbanmind-software.github.io/urbanmind-calculator](https://urbanmind-software.github.io/urbanmind-calculator/).

## Desenvolvimento

Linux: sudo apt install python3-tk; python3 app.py
Windows: Python 3.12 com Tcl/Tk; py -3 app.py

Testes: python3 -m unittest discover -s tests -v
Linux: bash packaging/build-deb.sh
Windows: execute packaging/build-windows.ps1 com Python 3.12 e Inno Setup 6.
Há workflow de compilação no GitHub Actions. O instalador Windows ainda não
foi compilado/testado. Pacote Linux construído e inspecionado; módulo gráfico
novo exige homologação em desktop real.

## English

Offline scientific calculator and statistical workbench using Python/Tkinter.
Features descriptive statistics, sample/population variance, percentiles
(linear interpolation), covariance, Pearson correlation, simple linear
regression, CSV import/export, histogram, boxplot, scatterplot and function
plotting. Run python app.py with Tcl/Tk installed. Build Debian packages
with packaging/build-deb.sh and Windows installers with
packaging/build-windows.ps1 on Windows with Python and Inno Setup 6.
The current interface is in Portuguese. Windows binaries are not yet built.

## Mobile / Android

A interface mobile de versão 0.2.0 está em mobile/index.html: arquivo único
que funciona offline em navegador compatível, sem servidor. A interface
adaptativa oferece calculadora, estatística, regressão, gráficos, CSV por
colagem de texto e cópia de resultados. Não é uma cópia pixel-a-pixel da
interface desktop; a importação/exportação mobile é por colagem/cópia, não
por seletor de arquivo. Histórico e memória duram a sessão.

O projeto Android usa uma WebView local, sem permissão de Internet, com
Android 8.0 (API 26) ou mais recente. Requer JDK 17, Android SDK 35 e Gradle
8.9. Compile com `gradle -p android :app:assembleDebug`. O workflow
"Android APK (personal testing)" compila, verifica assinatura e anexa o
APK de teste a uma pré-release existente (v0.2.0). Não é uma versão de loja.
A assinatura debug do runner pode variar entre builds; futuras atualizações
exigirão uma chave permanente ou reinstalação. Nenhuma chave privada
de assinatura pertence ao repositório.

Mobile: Node tests (`node mobile/test.js`) cover numeric operations,
descriptive statistics, regression and CSV parsing. The HTML version and
Android UI still require manual device validation. APK de teste compilado e publicado na release v0.2.0.
