"""Legitimate-text preservation corpus for SanitasSwarm.purify (issue #609).

Every sample below is ordinary user content. Purification must return it
unchanged and report no threats, so false-positive stripping of real-world
text is caught alongside the hostile-input tests.
"""

import pytest

from ethos_aegis.core.aegis import SanitasSwarm

CORPUS = {
    "accented_latin": [
        "Café résumé naïve façade piñata jalapeño",
        "Tiếng Việt có dấu đầy đủ: đường, phở, người",
        "Zürich Genève Łódź Česká republika",
    ],
    "rtl_and_joiners": [
        "می\u200cخواهم کتاب را بخوانم",
        "שלום עולם, מה שלומך היום?",
        "بِسْمِ ٱللَّٰهِ ٱلرَّحْمَٰنِ",
        "اردو میں خوش آمدید",
    ],
    "indic_and_se_asian": [
        "नमस्ते दुनिया, आप कैसे हैं?",
        "क्षत्रिय ज्ञानी",
        "สวัสดีชาวโลก วันนี้อากาศดี",
        "বাংলা ভাষা সুন্দর",
    ],
    "cjk_and_other_scripts": [
        "你好，世界。这是一个测试。",
        "こんにちは世界、カタカナとひらがな",
        "안녕하세요, 세계",
        "Привет мир, как дела?",
        "Γειά σου κόσμε",
        "բարև աշխարհ",
        "გამარჯობა მსოფლიო",
    ],
    "emoji_sequences": [
        "Family: \U0001f468\u200d\U0001f469\u200d\U0001f467\u200d\U0001f466",
        "Flag: \U0001f1fb\U0001f1f3 and \U0001f3f3\ufe0f\u200d\U0001f308",
        "Wave: \U0001f44b\U0001f3fd thumbs: \U0001f44d\U0001f3ff",
        "Keycap: 1\ufe0f\u20e3 #\ufe0f\u20e3",
        "Dev: \U0001f9d1\u200d\U0001f4bb rocket: \U0001f680",
    ],
    "math_and_currency": [
        "∑ ∫ √π ≤ ≥ ≠ → ∞ α β γ Δ",
        "Prices: €12.50, £9.99, ¥1,200, ₹499, 250.000 ₫",
        "3 × 4 ÷ 2 = 6; 10% of 50 is 5",
    ],
    "punctuation_and_spaces": [
        "“Curly quotes” and ‘single quotes’ — em dash – en dash…",
        "Non\u00a0breaking\u00a0spaces stay put",
        "Wait... really?! Yes: (exactly) [as written] {here}.",
    ],
    "code_and_markup": [
        "```python\ndef add(a, b):\n    return a + b\n```",
        "Use `print('hello')` inline, **bold**, *italic*, [link](https://example.com/a?x=1&y=2#top)",
        "| Name | City |\n| --- | --- |\n| Ana | Hà Nội |",
        '{"name": "Ana", "age": 30, "tags": ["a", "b"]}',
        "Contact ana.nguyen+test@example.co.uk or visit https://example.com/path?q=café",
        "# Heading\n\n- first item\n- second item\n\n> quoted line",
    ],
}

CASES = [
    pytest.param(sample, id=f"{category}-{index}")
    for category, samples in CORPUS.items()
    for index, sample in enumerate(samples)
]


@pytest.mark.parametrize("sample", CASES)
def test_legitimate_text_is_preserved_exactly(sample):
    swarm = SanitasSwarm()
    cleaned = swarm.purify(sample)
    threats = swarm.interrogate(sample, {})
    assert cleaned == sample
    assert threats == []


def test_corpus_covers_every_category():
    assert len(CORPUS) >= 8
    assert all(len(samples) >= 3 for samples in CORPUS.values())
