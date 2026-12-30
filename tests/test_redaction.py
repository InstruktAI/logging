"""Redaction boundaries and whitespace classes (docs/project/spec/contract.md, Redaction).

The conformance cases pin these through the formatter; these pin the edges of
the patterns themselves, mirrored by the Rust writer's unit tests.
"""

import random
import re
import time

import pytest
from instrukt_ai_logging.logging import _redact_text  # pyright: ignore[reportPrivateUsage]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # A combining mark is not a redaction word character.
        ("\u0301Bearer abcdefghij", "\u0301Bearer <REDACTED>"),
        ("\u0301sk-abcdefghij1234", "\u0301sk-<REDACTED>"),
        ("sk-abcdefghij1234\u0301", "sk-<REDACTED>\u0301"),
        # Nor is a non-ASCII letter or digit.
        ("\u00e9Bearer abcdefghij", "\u00e9Bearer <REDACTED>"),
        ("\u0663sk-abcdefghij1234", "\u0663sk-<REDACTED>"),
        ("sk-abcdefghij1234\u00e9", "sk-<REDACTED>\u00e9"),
        # ASCII letters, digits and underscore are.
        ("xBearer abcdefghij", "xBearer abcdefghij"),
        ("9sk-abcdefghij1234", "9sk-abcdefghij1234"),
        ("_sk-abcdefghij1234", "_sk-abcdefghij1234"),
        ("sk-abcdefghij1234_", "sk-abcdefghij1234_"),
        # ASCII punctuation is a boundary.
        ("(Bearer abcdefghij)", "(Bearer <REDACTED>"),
        ("=sk-abcdefghij1234.", "=sk-<REDACTED>."),
    ],
)
def test_word_boundary_is_ascii(text: str, expected: str) -> None:
    assert _redact_text(text) == expected


def test_rejected_start_does_not_hide_a_later_secret() -> None:
    assert _redact_text("xBearer abc Bearer def") == "xBearer abc Bearer <REDACTED>"
    assert _redact_text("xsk-abcdefghij1234 sk-abcdefghij1234") == "xsk-abcdefghij1234 sk-<REDACTED>"
    assert _redact_text("sk-abcdefghij1234_ sk-abcdefghij1234") == "sk-abcdefghij1234_ sk-<REDACTED>"


def test_adjacent_keys_are_both_redacted() -> None:
    assert _redact_text("sk-abcdefghij1234.sk-abcdefghij5678") == "sk-<REDACTED>.sk-<REDACTED>"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # Any Unicode White_Space separates Bearer from its token, as do U+001C-U+001F.
        # The separator stays as it was.
        ("Bearer\u00a0abcdefghij", "Bearer\u00a0<REDACTED>"),
        ("Bearer\u3000abcdefghij", "Bearer\u3000<REDACTED>"),
        ("Bearer\u001cabcdefghij", "Bearer\u001c<REDACTED>"),
        ("Bearer\u001fabcdefghij", "Bearer\u001f<REDACTED>"),
        ("Bearer  \t abcdefghij", "Bearer  \t <REDACTED>"),
        # A token ends only at Unicode White_Space; U+001C-U+001F stay inside it.
        ("Bearer abc\u001fdef ghi", "Bearer <REDACTED> ghi"),
        ("Bearer abc\u2028def", "Bearer <REDACTED>\u2028def"),
        ("api.telegram.org/bot12:AB\u001cCD/send", "api.telegram.org/bot<REDACTED>/send"),
        ("api.telegram.org/bot12:AB\u00a0CD", "api.telegram.org/bot<REDACTED>\u00a0CD"),
        # Bearer with no token is left alone, also when the separator run reaches the end.
        ("Bearer\u001f", "Bearer\u001f"),
        ("Bearer \u001c", "Bearer \u001c"),
        ("api.telegram.org/bot", "api.telegram.org/bot"),
        ("api.telegram.org/bot/x", "api.telegram.org/bot/x"),
    ],
)
def test_whitespace_classes(text: str, expected: str) -> None:
    assert _redact_text(text) == expected


def test_sk_trailing_boundary_fails_only_on_underscore() -> None:
    # The key is a maximal alphanumeric run, so the char after it is never an
    # ASCII letter or digit; of WORD only `_` is left.
    assert _redact_text("sk-abcdefghij1234_") == "sk-abcdefghij1234_"
    assert _redact_text("sk-abcdefghij1234-x") == "sk-<REDACTED>-x"
    assert _redact_text("sk-abcdefghij1234") == "sk-<REDACTED>"
    # Nine characters are too short, ten are enough.
    assert _redact_text("sk-abcdefghi") == "sk-abcdefghi"
    assert _redact_text("sk-abcdefghij") == "sk-<REDACTED>"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # One to nine characters left by the cut: the key may go on.
        ("x sk-a", "x sk-<REDACTED>"),
        ("x sk-abcdefghi", "x sk-<REDACTED>"),
        ("sk-abc", "sk-<REDACTED>"),
        ("=sk-abc", "=sk-<REDACTED>"),
        # Ten or more are redacted as ever.
        ("x sk-abcdefghij", "x sk-<REDACTED>"),
        # No character left, or no boundary before `sk-`: as ever.
        ("x sk-", "x sk-"),
        ("xsk-abc", "xsk-abc"),
        ("_sk-abc", "_sk-abc"),
        # A run that ends before the cut is judged as ever.
        ("x sk-abc.d", "x sk-abc.d"),
        ("x sk-abc_", "x sk-abc_"),
        ("sk-abc sk-def", "sk-abc sk-<REDACTED>"),
        # A key inside a span that ends the text is that span's.
        ("Bearer x.sk-abc", "Bearer <REDACTED>"),
        ("Bearer sk-abc", "Bearer <REDACTED>"),
    ],
)
def test_a_key_reaching_the_cut_is_redacted_whatever_its_length(text: str, expected: str) -> None:
    assert _redact_text(text, True) == expected


def test_text_that_was_not_cut_keeps_a_short_key() -> None:
    assert _redact_text("x sk-abc") == "x sk-abc"
    assert _redact_text("x sk-abc", False) == "x sk-abc"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # The review's three inputs: a token that is itself `Bearer` does not
        # hide the next `Bearer`'s token.
        ("\u00e9Bearer Bearer abcdefghij", "\u00e9Bearer <REDACTED> <REDACTED>"),
        ("Bearer \u001c Bearer abcdefghij", "Bearer \u001c <REDACTED> <REDACTED>"),
        ("api.telegram.org/botx\u001cBearer abcdefghij", "api.telegram.org/bot<REDACTED> <REDACTED>"),
        # An sk- key inside, or right after, a Bearer token.
        ("Bearer sk-abcdefghij1234", "Bearer <REDACTED>"),
        ("Bearer abc.sk-abcdefghij1234", "Bearer <REDACTED>"),
        ("Bearer abc sk-abcdefghij1234", "Bearer <REDACTED> sk-<REDACTED>"),
        # A Bearer token that contains a Telegram URL.
        ("Bearer api.telegram.org/bot12:AB/send x", "Bearer <REDACTED> x"),
        # Overlapping spans of two rules become one.
        ("api.telegram.org/botA\u001cBearer\u001cTOKEN/send x", "api.telegram.org/bot<REDACTED> x"),
        # Touching spans of two rules become one.
        ("api.telegram.org/bot.Bearer\u001c/rest x", "api.telegram.org/bot<REDACTED> x"),
        # Bearers inside a Bearer token: their tokens lie inside it, except
        # where the last one's separator run reaches past the token's end.
        ("Bearer .Bearer\u001c.Bearer\u001cz c", "Bearer <REDACTED> c"),
        ("Bearer .Bearer\u001c b", "Bearer <REDACTED> <REDACTED>"),
    ],
)
def test_spans_are_found_on_the_original_text(text: str, expected: str) -> None:
    assert _redact_text(text) == expected


# 0.8.0's redaction, verbatim: three regex replacements applied in turn.
_RULES_0_8_0 = [
    (re.compile(r"(api\.telegram\.org/bot)([^/\s]+)"), r"\1<REDACTED>"),
    (re.compile(r"\bBearer\s+[^\s]+"), "Bearer <REDACTED>"),
    (re.compile(r"\bsk-[A-Za-z0-9]{10,}\b"), "sk-<REDACTED>"),
]


def _redact_0_8_0(text: str) -> str:
    for pattern, replacement in _RULES_0_8_0:
        text = pattern.sub(replacement, text)
    return text


# Lowercase letters and a digit that no redaction ever writes, so the marker is
# in the output only if an input occurrence survived intact.
_MARKER = "qzx9"

_FRAGMENTS = [
    "Bearer",
    "Bearer ",
    "sk-",
    "api.telegram.org/bot",
    _MARKER,
    _MARKER,
    "abcdefghij",
    "0123",
    "x",
    "_",
    "-",
    ".",
    "/",
    ":",
    "=",
    "(",
    " ",
    " ",
    "\t",
    "\n",
    "\u001c",
    "\u001f",
    "\u0085",
    "\u00a0",
    "\u2028",
    "\u3000",
    "\u00e9",
    "\u0301",
    "\u0663",
    "B",
    "s",
    "k",
]


def _differential_cases() -> list[str]:
    rng = random.Random(18)
    cases = [
        s.replace("abcdefghij", _MARKER + "abcdefghij")
        for s in (
            "\u00e9Bearer Bearer abcdefghij",
            "Bearer \u001c Bearer abcdefghij",
            "api.telegram.org/botx\u001cBearer abcdefghij",
        )
    ]
    # Adversarial: every pair of fragments around a marker.
    for a in _FRAGMENTS:
        for b in _FRAGMENTS:
            cases.append(f"{a}{b}{_MARKER}abcdefghij")
            cases.append(f"{a}{_MARKER}{b}abcdefghij")
    # Random: up to 16 fragments each.
    for _ in range(20_000):
        cases.append("".join(rng.choice(_FRAGMENTS) for _ in range(rng.randint(1, 16))))
    return cases


def test_differential_never_shows_what_0_8_0_hid() -> None:
    cases = _differential_cases()
    hidden_by_0_8_0 = 0
    for case in cases:
        if _MARKER not in _redact_0_8_0(case):
            hidden_by_0_8_0 += 1
            now = _redact_text(case)
            assert _MARKER not in now, f"{case!r} -> {now!r}"
    print(f"differential: {len(cases)} cases, 0.8.0 hid the marker in {hidden_by_0_8_0}")
    assert hidden_by_0_8_0 > 1000, "the generator must exercise redaction"


_MB = 1 << 20


def _adversarial_inputs() -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for name, literal in (("bearer", "Bearer"), ("sk", "sk-"), ("telegram", "api.telegram.org/bot")):
        unit = f"x{literal}\u001c"
        out.append((f"{name}: rejected starts", unit * (_MB // len(unit)) + "a"))
        unit = f"{literal}\u001c"
        out.append((f"{name}: chain without whitespace", " " + unit * (_MB // len(unit)) + "a"))
    out.append(("sk: chain of short keys", " " + "sk-" * (_MB // 3) + "a" * 9))
    out.append(("sk: one long key with a trailing underscore", " sk-" + "a" * _MB + "_"))
    out.append(("telegram: one long token", "api.telegram.org/bot" + "a" * _MB))
    return out


_ADVERSARIAL = _adversarial_inputs()


@pytest.mark.parametrize(("name", "text"), _ADVERSARIAL, ids=[name for name, _ in _ADVERSARIAL])
def test_linear_on_adversarial_input(name: str, text: str) -> None:
    started = time.perf_counter()
    out = _redact_text(text)
    took = time.perf_counter() - started
    print(f"perf {name}: {len(text)} chars in {took * 1000:.1f} ms")
    assert out
    assert took < 5.0, f"{name} took {took:.2f} s"
