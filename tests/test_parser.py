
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


def test_parser_recognizes_flow_commands(tmp_path):
    vm_file = tmp_path / "Flow.vm"
    vm_file.write_text(
        """
        label LOOP_START
        goto LOOP_START
        if-goto LOOP_END
        """,
        encoding="utf-8",
    )

    p = Parser(vm_file)

    expected = [
        (CommandType.C_LABEL, "LOOP_START"),
        (CommandType.C_GOTO, "LOOP_START"),
        (CommandType.C_IF, "LOOP_END"),
    ]

    for command_type, argument in expected:
        p.advance()
        assert p.command_type() == command_type
        assert p.arg1() == argument


def test_parser_recognizes_function_commands(tmp_path):
    vm_file = tmp_path / "Function.vm"
    vm_file.write_text(
        """
        function Main.main 2
        call Math.multiply 2
        return
        """,
        encoding="utf-8",
    )

    p = Parser(vm_file)

    p.advance()
    assert p.command_type() == CommandType.C_FUNCTION
    assert p.arg1() == "Main.main"
    assert p.arg2() == 2

    p.advance()
    assert p.command_type() == CommandType.C_CALL
    assert p.arg1() == "Math.multiply"
    assert p.arg2() == 2

    p.advance()
    assert p.command_type() == CommandType.C_RETURN

    with pytest.raises(ValueError):
        p.arg1()


@pytest.mark.parametrize(
    "command",
    [
        "label",
        "label LOOP extra",
        "goto",
        "if-goto",
        "function Main.main",
        "function Main.main -1",
        "call Math.multiply",
        "call Math.multiply abc",
        "return 10",
        "function 123invalid 2",
    ],
)
def test_parser_rejects_invalid_part2_commands(tmp_path, command):
    vm_file = tmp_path / "Invalid.vm"
    vm_file.write_text(command + "\n", encoding="utf-8")

    with pytest.raises(ValueError):
        Parser(vm_file)
