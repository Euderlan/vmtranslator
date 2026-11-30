
from pathlib import Path

from main import main


def test_main_translates_single_vm_file_without_bootstrap(tmp_path):
    vm_file = tmp_path / "Main.vm"
    vm_file.write_text(
        "function Main.main 0\n"
        "push constant 10\n"
        "return\n",
        encoding="utf-8",
    )

    result = main([str(vm_file)])

    asm_file = tmp_path / "Main.asm"
    output = asm_file.read_text(encoding="utf-8")

    assert result == 0
    assert asm_file.exists()
    assert "(Main.main)" in output
    assert "// bootstrap" not in output


def test_main_translates_directory_with_bootstrap(tmp_path):
    directory = tmp_path / "Program"
    directory.mkdir()

    (directory / "Main.vm").write_text(
        "function Main.main 0\n"
        "push constant 10\n"
        "return\n",
        encoding="utf-8",
    )

    (directory / "Sys.vm").write_text(
        "function Sys.init 0\n"
        "call Main.main 0\n"
        "return\n",
        encoding="utf-8",
    )

    result = main([str(directory)])

    asm_file = directory / "Program.asm"
    output = asm_file.read_text(encoding="utf-8")

    assert result == 0
    assert asm_file.exists()
    assert output.count("// bootstrap") == 1
    assert "// call Sys.init 0" in output
    assert "(Main.main)" in output
    assert "(Sys.init)" in output


def test_main_directory_keeps_static_symbols_separate(tmp_path):
    directory = tmp_path / "Statics"
    directory.mkdir()

    (directory / "Class1.vm").write_text(
        "push constant 10\n"
        "pop static 0\n",
        encoding="utf-8",
    )

    (directory / "Class2.vm").write_text(
        "push constant 20\n"
        "pop static 0\n",
        encoding="utf-8",
    )

    (directory / "Sys.vm").write_text(
        "function Sys.init 0\n"
        "push constant 0\n"
        "return\n",
        encoding="utf-8",
    )

    result = main([str(directory)])

    asm_file = directory / "Statics.asm"
    output = asm_file.read_text(encoding="utf-8")

    assert result == 0
    assert "@Class1.0" in output
    assert "@Class2.0" in output


def test_main_rejects_directory_without_vm_files(tmp_path, capsys):
    directory = tmp_path / "Empty"
    directory.mkdir()

    result = main([str(directory)])

    captured = capsys.readouterr()

    assert result == 1
    assert "Nenhum arquivo .vm encontrado" in captured.err


def test_main_rejects_missing_path(tmp_path, capsys):
    missing_path = tmp_path / "DoesNotExist"

    result = main([str(missing_path)])

    captured = capsys.readouterr()

    assert result == 1
    assert "caminho não encontrado" in captured.err


def test_main_rejects_file_with_invalid_extension(tmp_path, capsys):
    invalid_file = tmp_path / "Main.txt"
    invalid_file.write_text("arquivo inválido", encoding="utf-8")

    result = main([str(invalid_file)])

    captured = capsys.readouterr()

    assert result == 1
    assert "extensão .vm" in captured.err


def test_main_rejects_multiple_arguments(capsys):
    result = main(["Main.vm", "Sys.vm"])

    captured = capsys.readouterr()

    assert result == 1
    assert "Uso:" in captured.err
