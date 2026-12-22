import importlib.util
from pathlib import Path

import pytest

_path = Path(__file__).resolve().parents[1] / "openrlhf/utils/math_utils.py"
_spec = importlib.util.spec_from_file_location("_math_utils_test", _path)
math_utils = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(math_utils)


@pytest.mark.parametrize("response", [r"so the answer is $\boxed{7}$.", r"so the answer is $\fbox{7}$."])
def test_extract_boxed_answer_accepts_boxed_and_fbox(response):
    answer = math_utils.extract_boxed_answer(response)
    assert answer == "7"
    assert math_utils.grade_answer(answer, "7")


def test_grade_answer_blocks_unicode_identifier_and_attr_bypasses():
    # Roman numeral NFKC homoglyphs (U+217E='d', U+2170='i', U+217D='c')
    assert not math_utils.should_allow_eval("(1).\u217e\u2170ff(1)")
    assert not math_utils.should_allow_eval("''.__\u217eo\u217d__")
    assert not math_utils.grade_answer("0.5", "(1).\u217e\u2170ff(1)")
    assert not math_utils.grade_answer("(1).__class__", "0.5")
    # Restricted globals prevent builtin invocation even for <= 2 distinct letters
    assert not math_utils.grade_answer("id(1)", "1")
    # Legitimate expressions still grade properly
    assert math_utils.grade_answer(r"\frac{1}{2}", "0.5")
    assert math_utils.grade_answer("sqrt(2)/2", "1/sqrt(2)")
