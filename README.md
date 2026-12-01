# VMTranslator — Tradutor VM → Assembly Hack

Tradutor completo da linguagem intermediária da Máquina Virtual (VM) para Assembly Hack, desenvolvido como parte da disciplina de Compiladores com base nos **Projects 07 e 08** do ecossistema *Nand2Tetris*.

---

##  Integrantes
- **Euderlan Freire da Silva Abreu** — Matrícula: `20250071198`
- **Yuram Almeida Santos** — Matrícula: `20260060213`

---

##  Linguagem e Versão
- **Linguagem:** Python 3.10+ (testado em Python 3.13)
- **Dependências:** Apenas biblioteca padrão (`sys`, `pathlib`) para a tradução; `pytest` para execução da suíte de testes unitários e de integração.
- **Justificativa da escolha:** Python oferece manipulação direta de arquivos, caminhos (`pathlib`) e estruturas de dados nativas, permitindo uma separação limpa entre análise léxica/sintática (`Parser`) e geração de código (`CodeWriter`).

---

##  Estrutura do Repositório

```text
vmtranslator/
├── parser/
│   ├── __init__.py
│   └── parser.py           # Leitura de arquivos .vm, remoção de comentários e decomposição de comandos
├── codewriter/
│   ├── __init__.py
│   └── code_writer.py      # Emissão de código Assembly Hack (memória, aritmética, fluxo, funções e bootstrap)
├── tests/
│   ├── fixtures/           # Arquivos oficiais dos Projects 07 e 08 (.vm, .tst, .cmp)
│   ├── test_parser.py      # Testes unitários do módulo Parser
│   ├── test_code_writer.py # Testes unitários do módulo CodeWriter
│   └── test_main.py        # Testes de integração da CLI (arquivos e diretórios)
├── main.py                 # Ponto de entrada (CLI) para tradução de arquivos individuais ou diretórios
├── requirements.txt        # Dependências de desenvolvimento/testes
├── .gitignore              # Arquivos e artefatos ignorados pelo Git (*.asm, *.out, __pycache__)
└── README.md               # Documentação do projeto
```

---

##  Funcionalidades Implementadas

### Parte 1 — Acesso à Memória e Aritmética (Project 07)
- **Análise (`Parser`):** Remoção de linhas em branco e comentários (`//`, inclusive inline) e decomposição de comandos (`C_ARITHMETIC`, `C_PUSH`, `C_POP`).
- **Comandos Aritméticos e Lógicos:** Tradução de `add`, `sub`, `neg`, `eq`, `gt`, `lt`, `and`, `or` e `not`, com geração de rótulos únicos para saltos condicionais e preservação da ordem dos operandos (`x - y`, `x > y`, `x < y`).
- **Segmentos de Memória:** Suporte completo a `constant`, `local`, `argument`, `this`, `that`, `temp` (`RAM[5..12]`), `pointer` (`THIS`/`THAT`) e `static` (`Arquivo.i`).

### Parte 2 — Controle de Fluxo, Funções e Bootstrap (Project 08)
- **Controle de Fluxo:** Implementação de `label`, `goto` e `if-goto` com escopo por função (`funcao$rotulo`).
- **Protocolo de Chamada de Subrotinas:** Implementação de `function f nVars` (alocação e inicialização de variáveis locais com `0`), `call f nArgs` (salvamento do frame do chamador e endereço de retorno único `chamador$ret.i`) e `return` (restauração do frame e retorno do resultado).
- **Bootstrap e Múltiplos Arquivos:** Inicialização automática (`SP = 256` e `call Sys.init 0`) ativada exclusivamente na tradução de diretórios que contenham `Sys.vm`, concatenando todos os arquivos `.vm` da pasta em um único arquivo `NomeDiretorio.asm`.

---

##  Como Executar

### 1. Instalação das dependências (opcional, apenas para testes unitários)
```bash
pip install -r requirements.txt
```

### 2. Traduzir um arquivo `.vm` individual
```bash
python main.py caminho/para/Arquivo.vm
```
Gera `caminho/para/Arquivo.asm` no mesmo diretório do arquivo de entrada.

### 3. Traduzir um diretório contendo múltiplos arquivos `.vm`
```bash
python main.py caminho/para/Diretorio/
```
Gera `caminho/para/Diretorio/Diretorio.asm` com a tradução sequencial de todos os arquivos `.vm` da pasta (incluindo o código de bootstrap caso `Sys.vm` esteja presente).

### 4. Executar a suíte de testes automatizados
```bash
python -m pytest
```

---

##  Resultados dos Testes (Projects 07 e 08)

Todos os **11 testes oficiais** do *Nand2Tetris* foram traduzidos com o `vmtranslator` e validados no **CPU Emulator** por meio de seus respectivos scripts `.tst`:

| Etapa | Categoria | Teste | Entrada | Bootstrap | Status |
| :---: | :--- | :--- | :--- | :---: | :---: |
| **Parte 1** | StackArithmetic | `SimpleAdd` | `SimpleAdd.vm` | Não | ✅ Passou (`Comparison ended successfully`) |
| **Parte 1** | StackArithmetic | `StackTest` | `StackTest.vm` | Não | ✅ Passou (`Comparison ended successfully`) |
| **Parte 1** | MemoryAccess | `BasicTest` | `BasicTest.vm` | Não | ✅ Passou (`Comparison ended successfully`) |
| **Parte 1** | MemoryAccess | `PointerTest` | `PointerTest.vm` | Não | ✅ Passou (`Comparison ended successfully`) |
| **Parte 1** | MemoryAccess | `StaticTest` | `StaticTest.vm` | Não | ✅ Passou (`Comparison ended successfully`) |
| **Parte 2** | ProgramFlow | `BasicLoop` | `BasicLoop.vm` | Não | ✅ Passou (`Comparison ended successfully`) |
| **Parte 2** | ProgramFlow | `FibonacciSeries` | `FibonacciSeries.vm` | Não | ✅ Passou (`Comparison ended successfully`) |
| **Parte 2** | FunctionCalls | `SimpleFunction` | `SimpleFunction.vm` | Não | ✅ Passou (`Comparison ended successfully`) |
| **Parte 2** | FunctionCalls | `NestedCall` | `NestedCall/` (diretório) | Sim | ✅ Passou (`Comparison ended successfully`) |
| **Parte 2** | FunctionCalls | `FibonacciElement` | `FibonacciElement/` (diretório) | Sim | ✅ Passou (`Comparison ended successfully`) |
| **Parte 2** | FunctionCalls | `StaticsTest` | `StaticsTest/` (diretório) | Sim | ✅ Passou (`Comparison ended successfully`) |

---

## 🎥 Vídeo de Demonstração