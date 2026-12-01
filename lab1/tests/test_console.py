import pytest

from lab1.console import ExitRequested, read_line, read_nonempty


def feed(text):
    chars = iter(text)
    out = []
    return dict(getch=lambda: next(chars), kbhit=lambda: True, write=out.append), out


def test_reads_until_enter():
    kwargs, _ = feed("Popa\rлишнее")
    assert read_line("> ", **kwargs) == "Popa"


def test_backspace():
    kwargs, _ = feed("\x08Pob\x08pa\r")
    assert read_line("> ", **kwargs) == "Popa"


@pytest.mark.parametrize("keys", ["\x1b", "Po\x1b"])
def test_esc_exits_even_mid_word(keys):
    kwargs, _ = feed(keys)
    with pytest.raises(ExitRequested):
        read_line("> ", **kwargs)


def test_arrow_keys_ignored():
    kwargs, _ = feed("P\xe0Ho\x00;pa\r")
    assert read_line("> ", **kwargs) == "Popa"


def test_letter_a_grave_is_text_when_alone():
    kwargs, _ = feed("\xe0\r")
    kwargs["kbhit"] = lambda: False
    assert read_line("> ", **kwargs) == "à"


def test_empty_input_repeats_prompt_and_strips():
    kwargs, out = feed("\r   \r  Popa \r")
    assert read_nonempty("Last name: ", **kwargs) == "Popa"
    assert out.count("Last name: ") == 3
