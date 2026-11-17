from codewriter import CodeWriter


def test_code_writer_static_and_segments(tmp_path):
    asm_file = tmp_path / "Foo.asm"
    cw = CodeWriter(asm_file)
    cw.set_file_name("Foo")
    cw.write_push("constant", 7)
    cw.write_pop("static", 3)
    cw.write_pop("local", 2)
    cw.write_arithmetic("sub")
    cw.close()

    output = asm_file.read_text(encoding="utf-8")
    assert "@Foo.3" in output
    assert "@LCL" in output
    assert "@R13" in output
    assert "M=M-D" in output


def test_code_writer_unique_comparison_labels(tmp_path):
    asm_file = tmp_path / "Comp.asm"
    cw = CodeWriter(asm_file)
    cw.write_arithmetic("eq")
    cw.write_arithmetic("eq")
    cw.close()

    output = asm_file.read_text(encoding="utf-8")
    assert "(TRUE_EQ_0)" in output
    assert "(TRUE_EQ_1)" in output