from pathlib import Path


class CodeWriter:
    """Traduz comandos da VM para Assembly Hack e grava no arquivo .asm."""

    def __init__(self, output_path: str | Path) -> None:
        self.output_path = Path(output_path)
        self.file = self.output_path.open("w", encoding="utf-8")
        self.file_name = self.output_path.stem
        self.label_counter = 0

    def set_file_name(self, file_name: str) -> None:
        """Define o nome base do arquivo .vm atual (sem extensão) para símbolos static."""
        self.file_name = Path(file_name).stem

    def write_comment(self, text: str) -> None:
        self.file.write(f"// {text}\n")

    def _write_lines(self, lines: list[str]) -> None:
        self.file.write("\n".join(lines) + "\n")

    def write_arithmetic(self, command: str) -> None:
        self.write_comment(command)

        if command == "add":
            self._write_lines([
                "@SP",
                "AM=M-1",
                "D=M",
                "A=A-1",
                "M=D+M",
            ])
        elif command == "sub":
            # Topo é y, abaixo é x -> calcula x - y
            self._write_lines([
                "@SP",
                "AM=M-1",
                "D=M",
                "A=A-1",
                "M=M-D",
            ])
        elif command == "neg":
            self._write_lines([
                "@SP",
                "A=M-1",
                "M=-M",
            ])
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
            self._write_lines([
                "@SP",
                "AM=M-1",
                "D=M",
                "A=A-1",
                "M=D&M",
            ])
        elif command == "or":
            self._write_lines([
                "@SP",
                "AM=M-1",
                "D=M",
                "A=A-1",
                "M=D|M",
            ])
        elif command == "not":
            self._write_lines([
                "@SP",
                "A=M-1",
                "M=!M",
            ])
        else:
            raise ValueError(f"Comando aritmético/lógico inválido: '{command}'.")

    def write_push(self, segment: str, index: int) -> None:
        if index < 0:
            raise ValueError(f"Índice negativo não permitido: {index}")

        self.write_comment(f"push {segment} {index}")

        if segment == "constant":
            self._write_lines([
                f"@{index}",
                "D=A",
                "@SP",
                "A=M",
                "M=D",
                "@SP",
                "M=M+1",
            ])
        else:
            raise NotImplementedError(f"Segmento '{segment}' ainda não implementado.")

    def write_pop(self, segment: str, index: int) -> None:
        raise NotImplementedError(f"Pop para '{segment}' ainda não implementado.")

    def close(self) -> None:
        if self.file and not self.file.closed:
            self.file.close()