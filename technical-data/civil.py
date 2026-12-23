"""Restrict open-data discovery to selected civil construction model families."""
import re

FAMILIES = {
    "wirtgen": r"(?:wirtgen )?w *\d{2,3} *[a-z]{0,3}",
    "kleemann": r"(?:kleemann )?(?:mc|mco|mr|msc|mss) *\d{2,3}(?:i|\(i\))? *(?:pro|evo2?|neoe?)?",
    "dynapac": r"(?:dynapac )?pl *\d{2,4} *[a-z]{0,3}",
    "bomag": r"(?:bomag )?bm *\d{2,4}/\d{2}(?:-\d)?",
    "yanmar": r"yanmar (?:vio|sv|v|c)\d{1,3}(?:[- ]?[a-z0-9]{1,4}){0,2}",
    "bobcat": r"bobcat (?:e|s|t|l)\d{2,3}[a-z]?",
    "doosan": r"doosan (?:dx|dl)\d{2,3}(?:lc)?(?:-\d+)?",
    "develon": r"develon (?:dx|dl)\d{2,3}(?:lc)?(?:-\d+)?",
    "hyundai": r"hyundai (?:hx|hl|r)\d{2,3}[a-z]{0,2}",

    "caterpillar": r"(?:caterpillar|cat) *(?:3\d\d|9\d\d)[a-z]?\d?(?: lc)?",
    "liebherr": r"liebherr [arl] *\d{3,4}(?: [a-z])?(?: litronic)?",
    "komatsu": r"komatsu (?:pc|wa|pw) *\d{2,4}(?:lc)?(?:-\d+)?",
    "takeuchi": r"takeuchi tb *\d{2,4}[a-z]{0,2}(?:-\d+)?",
    "jcb": r"jcb (?:js *\d{2,3}(?:lc)?|[34]cx)",
    "kteg": r"(?:kteg )?kmc1600s",
    "volvo": r"volvo (?:ec|ew|l) *\d{2,4}[a-z]?",
    "sany": r"sany sy *\d{2,4}[a-z]?",
    "kubota": r"kubota (?:kx|u) *\d{2,3}(?:-\d+)?",
    "hitachi": r"hitachi zx *\d{2,4}(?:lc)?(?:-\d+)?",
}


def eligible(row):
    maker = row["manufacturer_candidate"].casefold().replace("j.c. bamford", "jcb")
    model = " ".join(row["model_candidate"].casefold().split())
    return any((maker == brand or maker.startswith(brand + " ")) and re.fullmatch(pattern, model)
               for brand, pattern in FAMILIES.items())
