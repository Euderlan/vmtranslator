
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


def test_code_writer_label_and_goto(tmp_path):
    asm_file = tmp_path / "Flow.asm"
    cw = CodeWriter(asm_file)

    cw.set_file_name("Flow")
    cw.write_label("LOOP")
    cw.write_goto("LOOP")
    cw.close()

    output = asm_file.read_text(encoding="utf-8")

    assert "(Flow$LOOP)" in output
    assert "@Flow$LOOP" in output
    assert "0;JMP" in output


def test_code_writer_if_goto(tmp_path):
    asm_file = tmp_path / "Conditional.asm"
    cw = CodeWriter(asm_file)

    cw.set_file_name("Conditional")
    cw.write_if("END")
    cw.close()

    output = asm_file.read_text(encoding="utf-8")

    assert "@SP" in output
    assert "AM=M-1" in output
    assert "D=M" in output
    assert "@Conditional$END" in output
    assert "D;JNE" in output


def test_code_writer_labels_are_scoped_by_function(tmp_path):
    asm_file = tmp_path / "Scopes.asm"
    cw = CodeWriter(asm_file)

    cw.set_file_name("Scopes")

    cw.write_label("LOOP")

    cw.current_function = "Main.first"
    cw.write_label("LOOP")

    cw.current_function = "Main.second"
    cw.write_label("LOOP")

    cw.close()

    output = asm_file.read_text(encoding="utf-8")

    assert "(Scopes$LOOP)" in output
    assert "(Main.first$LOOP)" in output
    assert "(Main.second$LOOP)" in output


def test_code_writer_function_without_locals(tmp_path):
    asm_file = tmp_path / "Function.asm"
    cw = CodeWriter(asm_file)

    cw.write_function("Main.main", 0)
    cw.close()

    output = asm_file.read_text(encoding="utf-8")

    assert "(Main.main)" in output
    assert cw.current_function == "Main.main"
    assert "@SP" not in output


def test_code_writer_function_initializes_local_variables(tmp_path):
    asm_file = tmp_path / "Function.asm"
    cw = CodeWriter(asm_file)

    cw.write_function("SimpleFunction.test", 2)
    cw.close()

    output = asm_file.read_text(encoding="utf-8")

    assert "(SimpleFunction.test)" in output
    assert output.count("@0") == 2
    assert output.count("M=M+1") == 2
    assert output.count("M=D") == 2
    assert cw.current_function == "SimpleFunction.test"


def test_code_writer_function_rejects_negative_locals(tmp_path):
    asm_file = tmp_path / "Function.asm"
    cw = CodeWriter(asm_file)

    try:
        cw.write_function("Main.main", -1)
        assert False, "Deveria rejeitar quantidade negativa de variáveis locais."
    except ValueError:
        pass
    finally:
        cw.close()


def test_code_writer_call_generates_function_call(tmp_path):
    asm_file = tmp_path / "Call.asm"
    cw = CodeWriter(asm_file)

    cw.write_call("SimpleFunction.test", 2)
    cw.close()

    output = asm_file.read_text(encoding="utf-8")

    assert "@RETURN_0" in output
    assert "(RETURN_0)" in output
    assert "@LCL" in output
    assert "@ARG" in output
    assert "@THIS" in output
    assert "@THAT" in output
    assert "@5" in output
    assert "@2" in output
    assert "@SimpleFunction.test" in output
    assert "0;JMP" in output


def test_code_writer_call_generates_unique_return_labels(tmp_path):
    asm_file = tmp_path / "Call.asm"
    cw = CodeWriter(asm_file)

    cw.write_call("Main.first", 0)
    cw.write_call("Main.second", 1)
    cw.close()

    output = asm_file.read_text(encoding="utf-8")

    assert "(RETURN_0)" in output
    assert "(RETURN_1)" in output


def test_code_writer_call_rejects_negative_arguments(tmp_path):
    asm_file = tmp_path / "Call.asm"
    cw = CodeWriter(asm_file)

    try:
        cw.write_call("Main.main", -1)
        assert False, "Deveria rejeitar quantidade negativa de argumentos."
    except ValueError:
        pass
    finally:
        cw.close()


def test_code_writer_return_restores_caller_context(tmp_path):
    asm_file = tmp_path / "Return.asm"
    cw = CodeWriter(asm_file)

    cw.write_return()
    cw.close()

    output = asm_file.read_text(encoding="utf-8")

    assert "// return" in output
    assert "@LCL" in output
    assert "@R13" in output
    assert "@R14" in output
    assert "@ARG" in output
    assert "@SP" in output
    assert "@THAT" in output
    assert "@THIS" in output
    assert "0;JMP" in output


def test_code_writer_return_restores_segments_in_correct_order(tmp_path):
    asm_file = tmp_path / "Return.asm"
    cw = CodeWriter(asm_file)

    cw.write_return()
    cw.close()

    output = asm_file.read_text(encoding="utf-8")

    that_position = output.rfind("@THAT")
    this_position = output.rfind("@THIS")
    arg_position = output.rfind("@ARG")
    lcl_position = output.rfind("@LCL")

    assert that_position < this_position < arg_position < lcl_position
    assert output.endswith("@R14\nA=M\n0;JMP\n")


def test_code_writer_init_sets_stack_pointer_and_calls_sys_init(tmp_path):
    asm_file = tmp_path / "Bootstrap.asm"
    cw = CodeWriter(asm_file)

    cw.write_init()
    cw.close()

    output = asm_file.read_text(encoding="utf-8")

    assert "// bootstrap" in output
    assert "@256\nD=A\n@SP\nM=D\n" in output
    assert "// call Sys.init 0" in output
    assert "@Sys.init" in output
    assert "(RETURN_0)" in output
