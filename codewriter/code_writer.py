
from pathlib import Path

SEGMENT_POINTERS = {
    "local": "LCL",
    "argument": "ARG",
    "this": "THIS",
    "that": "THAT",
}


class CodeWriter:
    """Traduz comandos da VM para Assembly Hack e grava no arquivo .asm."""

    def __init__(self, output_path: str | Path) -> None:
        self.output_path = Path(output_path)
        self.file = self.output_path.open("w", encoding="utf-8")
        self.file_name = self.output_path.stem
        self.label_counter = 0
        self.current_function: str | None = None

    def set_file_name(self, file_name: str) -> None:
        """Define o nome base do arquivo .vm atual para símbolos static."""
        self.file_name = Path(file_name).stem

    def write_comment(self, text: str) -> None:
        self.file.write(f"// {text}\n")

    def _scoped_label(self, label: str) -> str:
        """Gera um label com escopo da função ou do arquivo atual."""
        scope = self.current_function or self.file_name
        return f"{scope}${label}"

    def write_label(self, label: str) -> None:
        """Declara um label no Assembly Hack."""
        scoped_label = self._scoped_label(label)

        self.write_comment(f"label {label}")
        self._write_lines([f"({scoped_label})"])

    def write_goto(self, label: str) -> None:
        """Realiza um salto incondicional para um label."""
        scoped_label = self._scoped_label(label)

        self.write_comment(f"goto {label}")
        self._write_lines([
            f"@{scoped_label}",
            "0;JMP",
        ])

    def write_if(self, label: str) -> None:
        """Salta para um label se o topo da pilha for diferente de zero."""
        scoped_label = self._scoped_label(label)

        self.write_comment(f"if-goto {label}")
        self._write_lines([
            *self._pop_stack_to_d(),
            f"@{scoped_label}",
            "D;JNE",
        ])

    def write_function(self, name: str, num_locals: int) -> None:
        """Declara uma função e inicializa suas variáveis locais com zero."""
        if num_locals < 0:
            raise ValueError(
                "A quantidade de variáveis locais não pode ser negativa."
            )

        self.current_function = name

        self.write_comment(f"function {name} {num_locals}")
        self._write_lines([f"({name})"])

        for _ in range(num_locals):
            self._write_lines([
                "@0",
                "D=A",
                *self._push_d_to_stack(),
            ])

    def write_init(self) -> None:
        """Inicializa a pilha e chama a função Sys.init."""
        self.write_comment("bootstrap")

        # SP = 256
        self._write_lines([
            "@256",
            "D=A",
            "@SP",
            "M=D",
        ])

        # Inicia a execução do programa.
        self.write_call("Sys.init", 0)

    def write_call(self, function_name: str, num_args: int) -> None:
        """Gera o código Assembly para chamar uma função."""
        if num_args < 0:
            raise ValueError(
                "A quantidade de argumentos não pode ser negativa."
            )

        uid = self.label_counter
        self.label_counter += 1
        return_label = f"RETURN_{uid}"

        self.write_comment(f"call {function_name} {num_args}")

        # Empilha o endereço de retorno.
        self._write_lines([
            f"@{return_label}",
            "D=A",
            *self._push_d_to_stack(),
        ])

        # Salva o contexto da função atual.
        for segment in ["LCL", "ARG", "THIS", "THAT"]:
            self._write_lines([
                f"@{segment}",
                "D=M",
                *self._push_d_to_stack(),
            ])

        # ARG = SP - 5 - num_args
        self._write_lines([
            "@SP",
            "D=M",
            "@5",
            "D=D-A",
            f"@{num_args}",
            "D=D-A",
            "@ARG",
            "M=D",
        ])

        # LCL = SP
        self._write_lines([
            "@SP",
            "D=M",
            "@LCL",
            "M=D",
        ])

        # Transfere a execução para a função chamada.
        self._write_lines([
            f"@{function_name}",
            "0;JMP",
            f"({return_label})",
        ])

    def write_return(self) -> None:
        """Gera o código Assembly para retornar de uma função."""
        self.write_comment("return")

        # FRAME = LCL (guarda o quadro atual em R13).
        self._write_lines([
            "@LCL",
            "D=M",
            "@R13",
            "M=D",
        ])

        # RET = *(FRAME - 5) (guarda o endereço de retorno em R14).
        self._write_lines([
            "@5",
            "A=D-A",
            "D=M",
            "@R14",
            "M=D",
        ])

        # *ARG = pop() (coloca o resultado no lugar do argumento 0).
        self._write_lines([
            *self._pop_stack_to_d(),
            "@ARG",
            "A=M",
            "M=D",
        ])

        # SP = ARG + 1.
        self._write_lines([
            "@ARG",
            "D=M+1",
            "@SP",
            "M=D",
        ])

        # Restaura THAT, THIS, ARG e LCL.
        for segment in ["THAT", "THIS", "ARG", "LCL"]:
            self._write_lines([
                "@R13",
                "AM=M-1",
                "D=M",
                f"@{segment}",
                "M=D",
            ])

        # Vai para o endereço de retorno.
        self._write_lines([
            "@R14",
            "A=M",
            "0;JMP",
        ])

    def _write_lines(self, lines: list[str]) -> None:
        self.file.write("\n".join(lines) + "\n")

    def _push_d_to_stack(self) -> list[str]:
        return [
            "@SP",
            "A=M",
            "M=D",
            "@SP",
            "M=M+1",
        ]

    def _pop_stack_to_d(self) -> list[str]:
        return [
            "@SP",
            "AM=M-1",
            "D=M",
        ]

    def write_arithmetic(self, command: str) -> None:
        self.write_comment(command)

        if command == "add":
            self._write_lines(["@SP", "AM=M-1", "D=M", "A=A-1", "M=D+M"])
        elif command == "sub":
            # Topo é y, abaixo é x -> calcula x - y
            self._write_lines(["@SP", "AM=M-1", "D=M", "A=A-1", "M=M-D"])
        elif command == "neg":
            self._write_lines(["@SP", "A=M-1", "M=-M"])
        elif command in {"eq", "gt", "lt"}:
            jump_map = {"eq": "JEQ", "gt": "JGT", "lt": "JLT"}
            jump = jump_map[command]
            uid = self.label_counter
            self.label_counter += 1

            true_label = f"TRUE_{command.upper()}_{uid}"
            end_label = f"END_{command.upper()}_{uid}"

            self._write_lines([
                "@SP",
                "AM=M-1",
                "D=M",
                "A=A-1",
                "D=M-D",
                f"@{true_label}",
                f"D;{jump}",
                "@SP",
                "A=M-1",
                "M=0",
                f"@{end_label}",
                "0;JMP",
                f"({true_label})",
                "@SP",
                "A=M-1",
                "M=-1",
                f"({end_label})",
            ])
        elif command == "and":
            self._write_lines(["@SP", "AM=M-1", "D=M", "A=A-1", "M=D&M"])
        elif command == "or":
            self._write_lines(["@SP", "AM=M-1", "D=M", "A=A-1", "M=D|M"])
        elif command == "not":
            self._write_lines(["@SP", "A=M-1", "M=!M"])
        else:
            raise ValueError(f"Comando aritmético/lógico inválido: '{command}'.")

    def write_push(self, segment: str, index: int) -> None:
        if index < 0:
            raise ValueError(f"Índice negativo não permitido: {index}")

        self.write_comment(f"push {segment} {index}")

        if segment == "constant":
            self._write_lines([f"@{index}", "D=A", *self._push_d_to_stack()])
        elif segment in SEGMENT_POINTERS:
            base = SEGMENT_POINTERS[segment]
            self._write_lines([
                f"@{base}",
                "D=M",
                f"@{index}",
                "A=D+A",
                "D=M",
                *self._push_d_to_stack(),
            ])
        elif segment == "temp":
            if index > 7:
                raise ValueError(f"Índice inválido para temp (esperado 0..7): {index}")
            self._write_lines([
                f"@{5 + index}",
                "D=M",
                *self._push_d_to_stack(),
            ])
        elif segment == "pointer":
            if index not in {0, 1}:
                raise ValueError(f"Índice inválido para pointer (esperado 0 ou 1): {index}")
            target = "THIS" if index == 0 else "THAT"
            self._write_lines([
                f"@{target}",
                "D=M",
                *self._push_d_to_stack(),
            ])
        elif segment == "static":
            self._write_lines([
                f"@{self.file_name}.{index}",
                "D=M",
                *self._push_d_to_stack(),
            ])
        else:
            raise ValueError(f"Segmento de memória inválido: '{segment}'.")

    def write_pop(self, segment: str, index: int) -> None:
        if index < 0:
            raise ValueError(f"Índice negativo não permitido: {index}")
        if segment == "constant":
            raise ValueError("Não é permitido executar 'pop constant'.")

        self.write_comment(f"pop {segment} {index}")

        if segment in SEGMENT_POINTERS:
            base = SEGMENT_POINTERS[segment]
            self._write_lines([
                f"@{base}",
                "D=M",
                f"@{index}",
                "D=D+A",
                "@R13",
                "M=D",
                *self._pop_stack_to_d(),
                "@R13",
                "A=M",
                "M=D",
            ])
        elif segment == "temp":
            if index > 7:
                raise ValueError(f"Índice inválido para temp (esperado 0..7): {index}")
            self._write_lines([
                *self._pop_stack_to_d(),
                f"@{5 + index}",
                "M=D",
            ])
        elif segment == "pointer":
            if index not in {0, 1}:
                raise ValueError(f"Índice inválido para pointer (esperado 0 ou 1): {index}")
            target = "THIS" if index == 0 else "THAT"
            self._write_lines([
                *self._pop_stack_to_d(),
                f"@{target}",
                "M=D",
            ])
        elif segment == "static":
            self._write_lines([
                *self._pop_stack_to_d(),
                f"@{self.file_name}.{index}",
                "M=D",
            ])
        else:
            raise ValueError(f"Segmento de memória inválido: '{segment}'.")

    def close(self) -> None:
        if self.file and not self.file.closed:
            self.file.close()
