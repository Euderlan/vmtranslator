from enum import Enum, auto
from pathlib import Path


class CommandType(Enum):
    C_ARITHMETIC = auto()
    C_PUSH = auto()
    C_POP = auto()


ARITHMETIC_COMMANDS = {
    "add",
    "sub",
    "neg",
    "eq",
    "gt",
    "lt",
    "and",
    "or",
    "not",
}


class Parser:
    """Lê um arquivo .vm, limpa comentários/espaços e expõe cada comando."""

    def __init__(self, file_path: str | Path) -> None:
        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(f"Arquivo VM não encontrado: {path}")

        self.commands: list[tuple[str, list[str]]] = []
        with path.open("r", encoding="utf-8") as f:
            for line_num, raw_line in enumerate(f, start=1):
                clean_line = raw_line.split("//")[0].strip()
                if not clean_line:
                    continue
                tokens = clean_line.split()
                self._validate_syntax(tokens, line_num, path.name)
                self.commands.append((clean_line, tokens))

        self.index = -1
        self._current_raw: str = ""
        self._current_tokens: list[str] = []

    def _validate_syntax(self, tokens: list[str], line_num: int, filename: str) -> None:
        op = tokens[0]
        if op in ARITHMETIC_COMMANDS:
            if len(tokens) != 1:
                raise ValueError(
                    f"[{filename}:{line_num}] Comando aritmético '{op}' não aceita argumentos."
                )
        elif op in {"push", "pop"}:
            if len(tokens) != 3:
                raise ValueError(
                    f"[{filename}:{line_num}] Comando '{op}' exige 2 argumentos (segmento e índice)."
                )
            try:
                int(tokens[2])
            except ValueError as exc:
                raise ValueError(
                    f"[{filename}:{line_num}] Índice inválido em '{op}': '{tokens[2]}'."
                ) from exc
        else:
            raise ValueError(f"[{filename}:{line_num}] Comando VM desconhecido: '{op}'.")

    def has_more_commands(self) -> bool:
        return self.index + 1 < len(self.commands)

    def advance(self) -> None:
        if not self.has_more_commands():
            raise IndexError("Não há mais comandos para avançar.")
        self.index += 1
        self._current_raw, self._current_tokens = self.commands[self.index]

    def current_command(self) -> str:
        """Retorna o comando VM limpo atual (usado para comentários no .asm)."""
        return self._current_raw

    def command_type(self) -> CommandType:
        op = self._current_tokens[0]
        if op in ARITHMETIC_COMMANDS:
            return CommandType.C_ARITHMETIC
        if op == "push":
            return CommandType.C_PUSH
        if op == "pop":
            return CommandType.C_POP
        raise ValueError(f"Tipo de comando desconhecido: {op}")

    def arg1(self) -> str:
        if self.command_type() == CommandType.C_ARITHMETIC:
            return self._current_tokens[0]
        return self._current_tokens[1]

    def arg2(self) -> int:
        if self.command_type() not in {CommandType.C_PUSH, CommandType.C_POP}:
            raise ValueError(f"Comando {self.command_type()} não possui arg2.")
        return int(self._current_tokens[2])