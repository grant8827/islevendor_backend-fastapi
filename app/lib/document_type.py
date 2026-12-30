"""Whether a page looks like the kind of document it was uploaded as.

A name and a date alone don't make a page a driver's licence — a gym card has
both. Each document type here has wording that the real thing carries, and a
page with none of it is reported so an admin looks at it. This is a check on
wording only: it can't tell a genuine document from a forged one.
"""

import difflib
import re
from typing import Optional

LICENCE_PHRASES = ["DRIVERS LICENCE", "DRIVERS LICENSE", "DRIVER LICENCE", "DRIVER LICENSE", "DRIVING LICENCE", "DRIVERS PERMIT"]

TYPE_PHRASES: dict[str, list[str]] = {
    "license": LICENCE_PHRASES,
    "insurance": ["INSURANCE", "ASSURANCE", "INSURED", "INSURER", "COVER NOTE"],
    # Not a bare "REGISTRATION": insurance certificates print the vehicle's
    # "registration number" too.
    "registration": ["CERTIFICATE OF REGISTRATION", "REGISTRATION CERTIFICATE", "VEHICLE REGISTRATION"],
    "photo_id": LICENCE_PHRASES
    + ["PASSPORT", "VOTER", "ELECTORAL", "ELECTOR", "NATIONAL IDENTIFICATION", "NATIONAL ID", "IDENTIFICATION CARD", "IDENTITY CARD"],
    # Not a bare "TRN": a driver's licence prints one as well.
    "trn_card": ["TAXPAYER REGISTRATION", "TAX PAYER REGISTRATION", "TAX ADMINISTRATION", "INLAND REVENUE"],
    "business_registration": ["COMPANIES OFFICE", "CERTIFICATE OF INCORPORATION", "COMPANIES ACT", "REGISTRAR OF COMPANIES", "BUSINESS NAMES"],
    "proof_of_address": [
        "BILL", "BILLING", "INVOICE", "STATEMENT", "ACCOUNT", "AMOUNT DUE", "PUBLIC SERVICE", "WATER COMMISSION",
        "BANK", "CREDIT UNION", "TENANCY", "LEASE", "PROPERTY TAX",
    ],
}  # fmt: skip

TYPE_NAMES = {
    "license": "a driver's licence",
    "insurance": "an insurance certificate",
    "registration": "a vehicle registration certificate",
    "photo_id": "a photo ID",
    "trn_card": "a TRN card",
    "business_registration": "a Companies Office registration",
    "proof_of_address": "a proof of address (a bill or statement)",
}

# Fewer readable words than this and the page is too poorly read to judge.
MIN_WORDS_TO_JUDGE = 4


def _words(text: str) -> list[str]:
    # "DRIVER'S" -> "DRIVERS", whichever apostrophe the OCR came back with.
    return re.findall(r"[A-Z]+", re.sub(r"['’‘`]", "", text.upper()))


def _same_word(expected: str, read: str) -> bool:
    # Short words must match exactly: one letter off is another word (BILL/HILL).
    if expected == read:
        return True
    return len(expected) > 4 and difflib.SequenceMatcher(None, expected, read).ratio() >= 0.8


def looks_like(document_type: str, text: str) -> Optional[bool]:
    """True if the page has wording this type of document carries, False if
    it's readable but has none, None if too little could be read to say."""
    words = _words(text)
    for phrase in TYPE_PHRASES[document_type]:
        expected = phrase.split()
        for i in range(len(words) - len(expected) + 1):
            if all(_same_word(e, w) for e, w in zip(expected, words[i:])):
                return True
    return False if sum(len(w) >= 3 for w in words) >= MIN_WORDS_TO_JUDGE else None
