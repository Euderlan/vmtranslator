import pytest

from parser import CommandType, Parser


def test_parser_ignores_comments_and_whitespace(tmp_path):
    vm_file = tmp_path / "Sample.vm"
    vm_file.write_text(
        """
        // Comentário de linha inteira
        push constant 10   // comentário inline

        pop local 0
        add
        """,
        encoding="utf-8",
    )

    p = Parser(vm_file)
    assert p.has_more_commands() is True

    p.advance()
    assert p.command_type() == CommandType.C_PUSH
    assert p.arg1() == "constant"
    assert p.arg2() == 10

    p.advance()
    assert p.command_type() == CommandType.C_POP
    assert p.arg1() == "local"
    assert p.arg2() == 0

    p.advance()
    assert p.command_type() == CommandType.C_ARITHMETIC
    assert p.arg1() == "add"

    assert p.has_more_commands() is False


def test_parser_invalid_command_raises_error(tmp_path):
    vm_file = tmp_path / "Invalid.vm"
    vm_file.write_text("push constant\n", encoding="utf-8")

    with pytest.raises(ValueError):
        Parser(vm_file)