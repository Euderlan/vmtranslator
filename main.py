
import sys
from pathlib import Path

from codewriter import CodeWriter
from parser import CommandType, Parser


def translate_file(vm_path: Path, writer: CodeWriter) -> None:
    """Traduz um único arquivo .vm usando a instância de CodeWriter fornecida."""
    writer.set_file_name(vm_path.stem)

    # Cada arquivo começa fora de qualquer função.
    writer.current_function = None

    parser = Parser(vm_path)

    while parser.has_more_commands():
        parser.advance()
        cmd_type = parser.command_type()

        if cmd_type == CommandType.C_ARITHMETIC:
            writer.write_arithmetic(parser.arg1())

        elif cmd_type == CommandType.C_PUSH:
            writer.write_push(parser.arg1(), parser.arg2())

        elif cmd_type == CommandType.C_POP:
            writer.write_pop(parser.arg1(), parser.arg2())

        elif cmd_type == CommandType.C_LABEL:
            writer.write_label(parser.arg1())

        elif cmd_type == CommandType.C_GOTO:
            writer.write_goto(parser.arg1())

        elif cmd_type == CommandType.C_IF:
            writer.write_if(parser.arg1())

        elif cmd_type == CommandType.C_FUNCTION:
            writer.write_function(parser.arg1(), parser.arg2())

        elif cmd_type == CommandType.C_CALL:
            writer.write_call(parser.arg1(), parser.arg2())

        elif cmd_type == CommandType.C_RETURN:
            writer.write_return()


def translate_directory(directory_path: Path) -> Path:
    """Traduz todos os arquivos .vm de uma pasta em um único arquivo .asm."""
    vm_files = sorted(directory_path.glob("*.vm"))

    if not vm_files:
        raise ValueError(
            f"Nenhum arquivo .vm encontrado no diretório: {directory_path}"
        )

    output_path = directory_path / f"{directory_path.name}.asm"
    writer = CodeWriter(output_path)

    try:
        # O bootstrap deve ser executado apenas uma vez.
        writer.write_init()

        # Todos os arquivos compartilham o mesmo CodeWriter.
        for vm_file in vm_files:
            translate_file(vm_file, writer)

    finally:
        writer.close()

    return output_path


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv

    if len(args) != 1:
        print(
            "Uso: python main.py <arquivo.vm ou diretório>",
            file=sys.stderr,
        )
        return 1

    input_path = Path(args[0])

    if not input_path.exists():
        print(
            f"Erro: caminho não encontrado: {input_path}",
            file=sys.stderr,
        )
        return 1

    if input_path.is_file():
        if input_path.suffix != ".vm":
            print(
                "Erro: o arquivo de entrada deve ter extensão .vm",
                file=sys.stderr,
            )
            return 1

        output_path = input_path.with_suffix(".asm")
        writer = CodeWriter(output_path)

        try:
            translate_file(input_path, writer)
        finally:
            writer.close()

        print(f"Arquivo gerado com sucesso: {output_path}")
        return 0

    if input_path.is_dir():
        try:
            output_path = translate_directory(input_path)
        except ValueError as error:
            print(f"Erro: {error}", file=sys.stderr)
            return 1

        print(f"Arquivo gerado com sucesso: {output_path}")
        return 0

    print("Erro: caminho de entrada inválido.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
