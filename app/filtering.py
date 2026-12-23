import re
import unicodedata
from collections import Counter
from dataclasses import dataclass,field
from typing import Any
from lingua import Language,LanguageDetectorBuilder

MIN_LETTERS=8
MIN_ENGLISH_CONFIDENCE=0.45

INVISIBLE_RE=re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff]")
URL_RE=re.compile(r"(?:https?://|www\.)\S+",re.IGNORECASE)
MENTION_RE=re.compile(r"@[\w.]+")
HASHTAG_RE=re.compile(r"#[\w.]+")
SPACES_RE=re.compile(r"\s+")
CONTEST_REPLY_RE=re.compile(r"^(?:done|dn|\+1|me|tagged|participating|participated|participe|fait)\W*$",re.IGNORECASE)
PROMO_RE=re.compile(r"link in bio|lien en bio|dm me|check (?:out )?my page|follow me|follow back|\+?\d[\d\s().-]{7,}\d",re.IGNORECASE)
REPEATED_CHAR=re.compile(r"(.)\1{2,}")

_CANDIDATES=[Language.ENGLISH,Language.FRENCH, Language.ARABIC, Language.SPANISH,Language.ITALIAN, Language.GERMAN, Language.PORTUGUESE, Language.DUTCH,Language.RUSSIAN, Language.CHINESE, Language.TURKISH]

_DETECTOR=LanguageDetectorBuilder.from_languages(*_CANDIDATES).build()

@dataclass
class KeptComment:
    comment:Any
    clean_text:str
    english_confidence:float
@dataclass
class FilterResult:
    kept:list[KeptComment]=field(default_factory=list)
    dropped:Counter=field(default_factory=Counter)
    @property
    def received(self)->int:
        return len(self.kept)+sum(self.dropped.values)

def normalize(text:str)->str:
    clean=unicodedata.normalize("NFKC",text)
    clean=INVISIBLE_RE.sub("",clean)
    clean=SPACES_RE.sub(" ",clean)
    clean=clean.strip()
    return clean
def count_letters(text:str)->int:
    return sum(ch.isalpha() for ch in text)
def is_spam(text:str)->bool:
    if URL_RE.search(text):
        return True
    without_mentions=MENTION_RE.sub("",text)
    if CONTEST_REPLY_RE.match(without_mentions):
        return True
    return (PROMO_RE.search(text))
def clean(text:str)->str:
    for pattern in (URL_RE,MENTION_RE,HASHTAG_RE):
        text=pattern.sub("",text)
    return SPACES_RE.sub(" ",text).strip()

def dedup_key(text:str)->str:
    key=re.sub(r"\W_","",text.casefold())
    key=REPEATED_CHAR.sub(r"\1\1",key)
    return SPACES_RE.sub(" ",key).strip()
def english_confidence(text:str)->str:
    for item in (_DETECTOR.compute_language_confidence_values(text)):
        if item.language==Language.ENGLISH:
            return item.value
    return 0.0
def filter_comments(comments:list)->FilterResult:
    result=FilterResult()
    seen:set(FilterResult)=set()
    for comment in comments:
        text=comment.text
        if is_spam(text):
            result.dropped["spam"]+=1
            continue
        cleaned=clean(text)
        if not cleaned:
            result.dropped["only_mentions_links"]+=1
            continue
        if count_letters(cleaned)==0:
            result.dropped["no_letters"]+=1
            continue
        key=dedup_key(cleaned)
        if count_letters(cleaned)>=MIN_LETTERS:
            if key in seen:
                result.dropped["duplicate"]+=1
                continue
            seen.add(key)
        confidence=english_confidence(key)
        if confidence <MIN_ENGLISH_CONFIDENCE:
            result.dropped["not_english"]+=1
            continue
        result.kept.append(KeptComment(comment,cleaned,confidence))
    return(result)
