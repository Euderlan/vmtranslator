
from enum import Enum, auto
from pathlib import Path
import re


class CommandType(Enum):
    C_ARITHMETIC = auto()
    C_PUSH = auto()
    C_POP = auto()
    C_LABEL = auto()
    C_GOTO = auto()
    C_IF = auto()
    C_FUNCTION = auto()
    C_RETURN = auto()
    C_CALL = auto()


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

FLOW_COMMANDS = {
    "label",
    "goto",
    "if-goto",
}

FUNCTION_COMMANDS = {
    "function",
    "call",
}


class Parser:
    """Lê um arquivo .vm, valida e expõe seus comandos."""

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

    @staticmethod
    def _is_valid_symbol(symbol: str) -> bool:
        """Verifica se um nome de função ou label é válido."""
        return re.fullmatch(r"[A-Za-z_.$:][A-Za-z0-9_.$:]*", symbol) is not None

    def _validate_syntax(
        self,
        tokens: list[str],
        line_num: int,
        filename: str,
    ) -> None:
        op = tokens[0]

        if op in ARITHMETIC_COMMANDS:
            if len(tokens) != 1:
                raise ValueError(
                    f"[{filename}:{line_num}] "
                    f"Comando aritmético '{op}' não aceita argumentos."
                )

        elif op in {"push", "pop"}:
            if len(tokens) != 3:
                raise ValueError(
                    f"[{filename}:{line_num}] "
                    f"Comando '{op}' exige 2 argumentos (segmento e índice)."
                )

            try:
                int(tokens[2])
            except ValueError as exc:
                raise ValueError(
                    f"[{filename}:{line_num}] "
                    f"Índice inválido em '{op}': '{tokens[2]}'."
                ) from exc

        elif op in FLOW_COMMANDS:
            if len(tokens) != 2:
                raise ValueError(
                    f"[{filename}:{line_num}] "
                    f"Comando '{op}' exige exatamente 1 argumento (label)."
                )

            if not self._is_valid_symbol(tokens[1]):
                raise ValueError(
                    f"[{filename}:{line_num}] "
                    f"Nome de label inválido: '{tokens[1]}'."
                )

        elif op in FUNCTION_COMMANDS:
            if len(tokens) != 3:
                raise ValueError(
                    f"[{filename}:{line_num}] "
                    f"Comando '{op}' exige 2 argumentos (nome e quantidade de variáveis)."
                )

            if not self._is_valid_symbol(tokens[1]):
                raise ValueError(
                    f"[{filename}:{line_num}] "
                    f"Nome de função inválido: '{tokens[1]}'."
                )

            try:
                count = int(tokens[2])
                if count < 0:
                    raise ValueError
            except ValueError as exc:
                raise ValueError(
                    f"[{filename}:{line_num}] "
                    f"Quantidade inválida em '{op}': '{tokens[2]}'."
                ) from exc

        elif op == "return":
            if len(tokens) != 1:
                raise ValueError(
                    f"[{filename}:{line_num}] "
                    "Comando 'return' não aceita argumentos."
                )

        else:
            raise ValueError(
                f"[{filename}:{line_num}] Comando VM desconhecido: '{op}'."
            )

    def has_more_commands(self) -> bool:
        return self.index + 1 < len(self.commands)

    def advance(self) -> None:
        if not self.has_more_commands():
            raise IndexError("Não há mais comandos para avançar.")

        self.index += 1
        self._current_raw, self._current_tokens = self.commands[self.index]

    def current_command(self) -> str:
        """Retorna o comando VM limpo atual."""
        return self._current_raw

    def command_type(self) -> CommandType:
        op = self._current_tokens[0]

        if op in ARITHMETIC_COMMANDS:
            return CommandType.C_ARITHMETIC

        if op == "push":
            return CommandType.C_PUSH

        if op == "pop":
            return CommandType.C_POP

        if op == "label":
            return CommandType.C_LABEL

        if op == "goto":
            return CommandType.C_GOTO

        if op == "if-goto":
            return CommandType.C_IF

        if op == "function":
            return CommandType.C_FUNCTION

        if op == "return":
            return CommandType.C_RETURN

        if op == "call":
            return CommandType.C_CALL

        raise ValueError(f"Tipo de comando desconhecido: {op}")

    def arg1(self) -> str:
        command_type = self.command_type()

        if command_type == CommandType.C_ARITHMETIC:
            return self._current_tokens[0]

        if command_type == CommandType.C_RETURN:
            raise ValueError("Comando return não possui arg1.")

        return self._current_tokens[1]

    def arg2(self) -> int:
        command_type = self.command_type()

        valid_types = {
            CommandType.C_PUSH,
            CommandType.C_POP,
            CommandType.C_FUNCTION,
            CommandType.C_CALL,
        }

        if command_type not in valid_types:
            raise ValueError(f"Comando {command_type} não possui arg2.")

        return int(self._current_tokens[2])
