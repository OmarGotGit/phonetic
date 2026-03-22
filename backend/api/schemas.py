from pydantic import BaseModel


class WordResponse(BaseModel):
    german: str
    ipa: str
    difficulty: int
    target_phonemes: list[str]
    translation: str


class ErrorDetail(BaseModel):
    position: int
    error_type: str
    reference: str | None
    predicted: str | None
    description: str
    is_expected: bool
    articulation_tip: str | None
    example_words: list[str]


class FormantDetail(BaseModel):
    phoneme: str
    f1_measured: float
    f2_measured: float
    diagnosis: str
    diagnosis_text: str


class ConsonantDetail(BaseModel):
    phoneme: str
    feature: str
    measurement: float
    diagnosis: str
    diagnosis_text: str


class PracticeResponse(BaseModel):
    word: str
    recognised_word: str
    score: float
    score_color: str
    reference_ipa: str
    predicted_ipa: str
    errors: list[ErrorDetail]
    formant_analyses: list[FormantDetail]
    consonant_analyses: list[ConsonantDetail] = []
    encouragement: str
