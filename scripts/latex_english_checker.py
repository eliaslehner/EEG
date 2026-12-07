#!/usr/bin/env python3
"""
latex_english_checker.py — Check British vs American English consistency in LaTeX files.

Usage:
    python latex_english_checker.py [--dialect british|american] [--csv report.csv]

Examples:
    python latex_english_checker.py
    python latex_english_checker.py --dialect american
    python latex_english_checker.py --dialect american --csv report.csv
"""

import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

# ─────────────────────────────────────────────────────────
# FILES TO SCAN (in order)
# ─────────────────────────────────────────────────────────
CHAPTER_FILES = [
    Path("text/chapter1.tex"),
    Path("text/chapter2.tex"),
    Path("text/chapter3.tex"),
    Path("text/chapter4.tex"),
    Path("text/chapter5.tex"),
    Path("text/chapter6.tex"),
    Path("text/appendix.tex"),
]

# ─────────────────────────────────────────────────────────
# WORD PAIR DICTIONARY: (british, american)
# ─────────────────────────────────────────────────────────
# Each tuple is (british_spelling, american_spelling).
# This list covers the most common differences. You can
# extend it easily by adding more tuples.

WORD_PAIRS = [
    # -ise / -ize  (and derived forms: -isation / -ization, -ised / -ized, -ising / -izing)
    ("visualise", "visualize"),
    ("visualisation", "visualization"),
    ("visualised", "visualized"),
    ("visualising", "visualizing"),
    ("organise", "organize"),
    ("organisation", "organization"),
    ("organised", "organized"),
    ("organising", "organizing"),
    ("optimise", "optimize"),
    ("optimisation", "optimization"),
    ("optimised", "optimized"),
    ("optimising", "optimizing"),
    ("recognise", "recognize"),
    ("recognised", "recognized"),
    ("recognising", "recognizing"),
    ("recognition", "recognition"),  # same in both — kept for completeness
    ("minimise", "minimize"),
    ("minimisation", "minimization"),
    ("minimised", "minimized"),
    ("minimising", "minimizing"),
    ("maximise", "maximize"),
    ("maximisation", "maximization"),
    ("maximised", "maximized"),
    ("maximising", "maximizing"),
    ("normalise", "normalize"),
    ("normalisation", "normalization"),
    ("normalised", "normalized"),
    ("normalising", "normalizing"),
    ("generalise", "generalize"),
    ("generalisation", "generalization"),
    ("generalised", "generalized"),
    ("generalising", "generalizing"),
    ("specialise", "specialize"),
    ("specialisation", "specialization"),
    ("specialised", "specialized"),
    ("specialising", "specializing"),
    ("characterise", "characterize"),
    ("characterisation", "characterization"),
    ("characterised", "characterized"),
    ("characterising", "characterizing"),
    ("summarise", "summarize"),
    ("summarised", "summarized"),
    ("summarising", "summarizing"),
    ("utilise", "utilize"),
    ("utilisation", "utilization"),
    ("utilised", "utilized"),
    ("utilising", "utilizing"),
    ("analyse", "analyze"),
    ("analysed", "analyzed"),
    ("analysing", "analyzing"),
    ("paralyse", "paralyze"),
    ("paralysed", "paralyzed"),
    ("paralysing", "paralyzing"),
    ("categorise", "categorize"),
    ("categorisation", "categorization"),
    ("categorised", "categorized"),
    ("categorising", "categorizing"),
    ("realise", "realize"),
    ("realised", "realized"),
    ("realising", "realizing"),
    ("customise", "customize"),
    ("customisation", "customization"),
    ("customised", "customized"),
    ("customising", "customizing"),
    ("initialise", "initialize"),
    ("initialisation", "initialization"),
    ("initialised", "initialized"),
    ("initialising", "initializing"),
    ("finalise", "finalize"),
    ("finalised", "finalized"),
    ("finalising", "finalizing"),
    ("emphasise", "emphasize"),
    ("emphasised", "emphasized"),
    ("emphasising", "emphasizing"),
    ("apologise", "apologize"),
    ("apologised", "apologized"),
    ("apologising", "apologizing"),
    ("authorise", "authorize"),
    ("authorisation", "authorization"),
    ("authorised", "authorized"),
    ("authorising", "authorizing"),
    ("standardise", "standardize"),
    ("standardisation", "standardization"),
    ("standardised", "standardized"),
    ("standardising", "standardizing"),
    ("hypothesise", "hypothesize"),
    ("hypothesised", "hypothesized"),
    ("hypothesising", "hypothesizing"),
    ("prioritise", "prioritize"),
    ("prioritised", "prioritized"),
    ("prioritising", "prioritizing"),
    ("randomise", "randomize"),
    ("randomisation", "randomization"),
    ("randomised", "randomized"),
    ("randomising", "randomizing"),
    ("harmonise", "harmonize"),
    ("harmonisation", "harmonization"),
    ("harmonised", "harmonized"),
    ("harmonising", "harmonizing"),
    ("synchronise", "synchronize"),
    ("synchronisation", "synchronization"),
    ("synchronised", "synchronized"),
    ("synchronising", "synchronizing"),
    ("digitise", "digitize"),
    ("digitisation", "digitization"),
    ("digitised", "digitized"),
    ("digitising", "digitizing"),
    ("localise", "localize"),
    ("localisation", "localization"),
    ("localised", "localized"),
    ("localising", "localizing"),
    ("globalise", "globalize"),
    ("globalisation", "globalization"),
    ("globalised", "globalized"),
    ("globalising", "globalizing"),
    ("materialise", "materialize"),
    ("materialised", "materialized"),
    ("materialising", "materializing"),
    ("equalise", "equalize"),
    ("equalisation", "equalization"),
    ("equalised", "equalized"),
    ("equalising", "equalizing"),
    ("symbolise", "symbolize"),
    ("symbolised", "symbolized"),
    ("symbolising", "symbolizing"),
    ("patronise", "patronize"),
    ("patronised", "patronized"),
    ("patronising", "patronizing"),
    ("memorise", "memorize"),
    ("memorised", "memorized"),
    ("memorising", "memorizing"),
    ("legalise", "legalize"),
    ("legalisation", "legalization"),
    ("legalised", "legalized"),
    ("legalising", "legalizing"),
    ("privatise", "privatize"),
    ("privatisation", "privatization"),
    ("privatised", "privatized"),
    ("privatising", "privatizing"),
    ("socialise", "socialize"),
    ("socialised", "socialized"),
    ("socialising", "socializing"),
    ("popularise", "popularize"),
    ("popularised", "popularized"),
    ("popularising", "popularizing"),
    ("formalise", "formalize"),
    ("formalisation", "formalization"),
    ("formalised", "formalized"),
    ("formalising", "formalizing"),
    ("itemise", "itemize"),
    ("itemised", "itemized"),
    ("itemising", "itemizing"),
    ("neutralise", "neutralize"),
    ("neutralised", "neutralized"),
    ("neutralising", "neutralizing"),
    ("stabilise", "stabilize"),
    ("stabilisation", "stabilization"),
    ("stabilised", "stabilized"),
    ("stabilising", "stabilizing"),
    ("mobilise", "mobilize"),
    ("mobilisation", "mobilization"),
    ("mobilised", "mobilized"),
    ("mobilising", "mobilizing"),
    ("revitalise", "revitalize"),
    ("revitalised", "revitalized"),
    ("revitalising", "revitalizing"),
    ("crystallise", "crystallize"),
    ("crystallised", "crystallized"),
    ("crystallising", "crystallizing"),
    ("plagiarise", "plagiarize"),
    ("plagiarised", "plagiarized"),
    ("plagiarising", "plagiarizing"),
    ("trivialise", "trivialize"),
    ("trivialised", "trivialized"),
    ("trivialising", "trivializing"),
    ("penalise", "penalize"),
    ("penalised", "penalized"),
    ("penalising", "penalizing"),
    ("subsidise", "subsidize"),
    ("subsidised", "subsidized"),
    ("subsidising", "subsidizing"),
    ("mechanise", "mechanize"),
    ("mechanisation", "mechanization"),
    ("mechanised", "mechanized"),
    ("mechanising", "mechanizing"),
    ("polarise", "polarize"),
    ("polarisation", "polarization"),
    ("polarised", "polarized"),
    ("polarising", "polarizing"),
    ("ionise", "ionize"),
    ("ionisation", "ionization"),
    ("ionised", "ionized"),
    ("ionising", "ionizing"),
    ("vaporise", "vaporize"),
    ("vaporised", "vaporized"),
    ("vaporising", "vaporizing"),
    ("pressurize", "pressurize"),  # both use -ize, but kept for pattern

    # -our / -or
    ("colour", "color"),
    ("colours", "colors"),
    ("coloured", "colored"),
    ("colouring", "coloring"),
    ("colourful", "colorful"),
    ("behaviour", "behavior"),
    ("behaviours", "behaviors"),
    ("behavioural", "behavioral"),
    ("favour", "favor"),
    ("favours", "favors"),
    ("favoured", "favored"),
    ("favouring", "favoring"),
    ("favourite", "favorite"),
    ("favourites", "favorites"),
    ("flavour", "flavor"),
    ("flavours", "flavors"),
    ("flavoured", "flavored"),
    ("honour", "honor"),
    ("honours", "honors"),
    ("honoured", "honored"),
    ("honouring", "honoring"),
    ("honourable", "honorable"),
    ("humour", "humor"),
    ("humours", "humors"),
    ("humoured", "humored"),
    ("humorous", "humorous"),  # same in both
    ("labour", "labor"),
    ("labours", "labors"),
    ("laboured", "labored"),
    ("labouring", "laboring"),
    ("neighbour", "neighbor"),
    ("neighbours", "neighbors"),
    ("neighbouring", "neighboring"),
    ("neighbourhood", "neighborhood"),
    ("neighbourhoods", "neighborhoods"),
    ("odour", "odor"),
    ("odours", "odors"),
    ("rumour", "rumor"),
    ("rumours", "rumors"),
    ("rumoured", "rumored"),
    ("savour", "savor"),
    ("savours", "savors"),
    ("savoured", "savored"),
    ("savouring", "savoring"),
    ("vapour", "vapor"),
    ("vapours", "vapors"),
    ("vigour", "vigor"),
    ("rigour", "rigor"),
    ("rigorous", "rigorous"),  # same in both
    ("glamour", "glamor"),
    ("tumour", "tumor"),
    ("tumours", "tumors"),
    ("armour", "armor"),
    ("armoured", "armored"),
    ("armouring", "armoring"),
    ("harbour", "harbor"),
    ("harbours", "harbors"),
    ("harboured", "harbored"),
    ("harbouring", "harboring"),
    ("endeavour", "endeavor"),
    ("endeavours", "endeavors"),
    ("endeavoured", "endeavored"),
    ("endeavouring", "endeavoring"),
    ("parlour", "parlor"),
    ("parlours", "parlors"),
    ("rancour", "rancor"),
    ("splendour", "splendor"),
    ("clamour", "clamor"),
    ("clamoured", "clamored"),
    ("clamouring", "clamoring"),
    ("demeanour", "demeanor"),
    ("fervour", "fervor"),
    ("valour", "valor"),
    ("candour", "candor"),
    ("enamour", "enamor"),
    ("enamoured", "enamored"),

    # -re / -er
    ("centre", "center"),
    ("centres", "centers"),
    ("centred", "centered"),
    ("centring", "centering"),
    ("metre", "meter"),
    ("metres", "meters"),
    ("litre", "liter"),
    ("litres", "liters"),
    ("fibre", "fiber"),
    ("fibres", "fibers"),
    ("theatre", "theater"),
    ("theatres", "theaters"),
    ("lustre", "luster"),
    ("sombre", "somber"),
    ("calibre", "caliber"),
    ("manoeuvre", "maneuver"),
    ("manoeuvres", "maneuvers"),
    ("manoeuvred", "maneuvered"),
    ("manoeuvring", "maneuvering"),
    ("sabre", "saber"),
    ("sabres", "sabers"),
    ("spectre", "specter"),
    ("spectres", "specters"),
    ("reconnoitre", "reconnoiter"),
    ("goitre", "goiter"),
    ("mitre", "miter"),
    ("nitre", "niter"),
    ("ochre", "ocher"),
    ("sepulchre", "sepulcher"),
    ("titre", "titer"),

    # -lled / -led, -lling / -ling, -ller / -ler
    ("modelled", "modeled"),
    ("modelling", "modeling"),
    ("modeller", "modeler"),
    ("labelled", "labeled"),
    ("labelling", "labeling"),
    ("travelled", "traveled"),
    ("travelling", "traveling"),
    ("traveller", "traveler"),
    ("travellers", "travelers"),
    ("cancelled", "canceled"),
    ("cancelling", "canceling"),
    ("cancellation", "cancelation"),
    ("counselled", "counseled"),
    ("counselling", "counseling"),
    ("counsellor", "counselor"),
    ("counsellors", "counselors"),
    ("channelled", "channeled"),
    ("channelling", "channeling"),
    ("fuelled", "fueled"),
    ("fuelling", "fueling"),
    ("levelled", "leveled"),
    ("levelling", "leveling"),
    ("marvelled", "marveled"),
    ("marvelling", "marveling"),
    ("marvellous", "marvelous"),
    ("panelled", "paneled"),
    ("panelling", "paneling"),
    ("quarrelled", "quarreled"),
    ("quarrelling", "quarreling"),
    ("rivalled", "rivaled"),
    ("rivalling", "rivaling"),
    ("signalled", "signaled"),
    ("signalling", "signaling"),
    ("totalled", "totaled"),
    ("totalling", "totaling"),
    ("dialled", "dialed"),
    ("dialling", "dialing"),
    ("equalled", "equaled"),
    ("equalling", "equaling"),
    ("jewelled", "jeweled"),
    ("jewellery", "jewelry"),
    ("chiselled", "chiseled"),
    ("chiselling", "chiseling"),
    ("grovelled", "groveled"),
    ("grovelling", "groveling"),
    ("tunnelled", "tunneled"),
    ("tunnelling", "tunneling"),
    ("funnelled", "funneled"),
    ("funnelling", "funneling"),
    ("shovelled", "shoveled"),
    ("shovelling", "shoveling"),

    # -ence / -ense
    ("defence", "defense"),
    ("defences", "defenses"),
    ("offence", "offense"),
    ("offences", "offenses"),
    ("licence", "license"),  # noun in BrE, verb is "license" in both
    ("licences", "licenses"),
    ("pretence", "pretense"),
    ("pretences", "pretenses"),

    # -ogue / -og
    ("analogue", "analog"),
    ("analogues", "analogs"),
    ("catalogue", "catalog"),
    ("catalogues", "catalogs"),
    ("catalogued", "cataloged"),
    ("cataloguing", "cataloging"),
    ("dialogue", "dialog"),
    ("dialogues", "dialogs"),
    ("monologue", "monolog"),
    ("monologues", "monologs"),
    ("prologue", "prolog"),
    ("prologues", "prologs"),
    ("epilogue", "epilog"),
    ("epilogues", "epilogs"),
    ("pedagogue", "pedagog"),
    ("demagogue", "demagog"),
    ("synagogue", "synagog"),
    ("travelogue", "travelog"),
    ("travelogues", "travelogs"),
    ("homologue", "homolog"),
    ("homologues", "homologs"),

    # -ae- / -e-  and  -oe- / -e-
    ("anaemia", "anemia"),
    ("anaemic", "anemic"),
    ("anaesthesia", "anesthesia"),
    ("anaesthetic", "anesthetic"),
    ("anaesthetist", "anesthetist"),
    ("archaeology", "archeology"),
    ("encyclopaedia", "encyclopedia"),
    ("foetus", "fetus"),
    ("gynaecology", "gynecology"),
    ("gynaecological", "gynecological"),
    ("haemoglobin", "hemoglobin"),
    ("haemorrhage", "hemorrhage"),
    ("leukaemia", "leukemia"),
    ("orthopaedic", "orthopedic"),
    ("paediatric", "pediatric"),
    ("paediatrician", "pediatrician"),
    ("oestrogen", "estrogen"),
    ("diarrhoea", "diarrhea"),
    ("gonorrhoea", "gonorrhea"),
    ("manoeuvre", "maneuver"),

    # Miscellaneous
    ("aluminium", "aluminum"),
    ("ageing", "aging"),
    ("annexe", "annex"),
    ("artefact", "artifact"),
    ("artefacts", "artifacts"),
    ("axe", "ax"),
    ("cheque", "check"),
    ("cheques", "checks"),
    ("chequered", "checkered"),
    ("cosy", "cozy"),
    ("draught", "draft"),
    ("draughts", "drafts"),
    ("draughty", "drafty"),
    ("enquiry", "inquiry"),
    ("enquiries", "inquiries"),
    ("fulfil", "fulfill"),
    ("fulfilled", "fulfilled"),  # same doubled-l in both
    ("fulfilment", "fulfillment"),
    ("grey", "gray"),
    ("greys", "grays"),
    ("greyed", "grayed"),
    ("greying", "graying"),
    ("greyish", "grayish"),
    ("instalment", "installment"),
    ("instalments", "installments"),
    ("judgement", "judgment"),
    ("judgements", "judgments"),
    ("kerb", "curb"),
    ("kerbs", "curbs"),
    ("learnt", "learned"),
    ("maths", "math"),
    ("mould", "mold"),
    ("moulds", "molds"),
    ("moulded", "molded"),
    ("moulding", "molding"),
    ("mouldy", "moldy"),
    ("moustache", "mustache"),
    ("moustaches", "mustaches"),
    ("nought", "naught"),
    ("plough", "plow"),
    ("ploughs", "plows"),
    ("ploughed", "plowed"),
    ("ploughing", "plowing"),
    ("practise", "practice"),   # verb in BrE
    ("practised", "practiced"),
    ("practising", "practicing"),
    ("programme", "program"),   # non-computing sense
    ("programmes", "programs"),
    ("pyjamas", "pajamas"),
    ("sceptic", "skeptic"),
    ("sceptics", "skeptics"),
    ("sceptical", "skeptical"),
    ("scepticism", "skepticism"),
    ("skilful", "skillful"),
    ("smelt", "smelted"),
    ("spelt", "spelled"),
    ("storey", "story"),        # building floor
    ("storeys", "stories"),
    ("sulphur", "sulfur"),
    ("sulphate", "sulfate"),
    ("sulphide", "sulfide"),
    ("tonne", "ton"),
    ("tonnes", "tons"),
    ("tyre", "tire"),
    ("tyres", "tires"),
    ("whilst", "while"),
    ("amongst", "among"),
    ("amidst", "amid"),
    ("towards", "toward"),
    ("forwards", "forward"),
    ("backwards", "backward"),
    ("afterwards", "afterward"),
    ("upwards", "upward"),
    ("downwards", "downward"),
    ("inwards", "inward"),
    ("outwards", "outward"),
    ("sideways", "sideways"),  # same
    ("anticlockwise", "counterclockwise"),
    ("aeroplane", "airplane"),
    ("aeroplanes", "airplanes"),
    ("aluminium", "aluminum"),
    ("apologise", "apologize"),
    ("connexion", "connection"),
    ("disc", "disk"),           # computing context often uses "disk" in both
    ("discs", "disks"),
    ("gaol", "jail"),
    ("gauge", "gage"),
    ("licence", "license"),
    ("liquorice", "licorice"),
    ("manoeuvrability", "maneuverability"),
    ("mediaeval", "medieval"),
    ("moult", "molt"),
    ("moulted", "molted"),
    ("moulting", "molting"),
    ("orientated", "oriented"),
    ("phial", "vial"),
    ("plait", "braid"),
    ("siphon", "syphon"),       # actually both used in both dialects
    ("smoulder", "smolder"),
    ("smouldered", "smoldered"),
    ("smouldering", "smoldering"),
    ("speciality", "specialty"),
    ("specialities", "specialties"),
    ("tsar", "czar"),
    ("tsars", "czars"),
    ("waggon", "wagon"),
    ("waggons", "wagons"),
    ("woollen", "woolen"),
    ("woollens", "woolens"),
]


# ─────────────────────────────────────────────────────────
# BUILD LOOKUP STRUCTURES
# ─────────────────────────────────────────────────────────

def build_lookups(pairs):
    """
    Build fast lookup dicts from the word pairs.
    Returns:
        word_to_dialect: { word_lower: "british" | "american" }
        word_to_counterpart: { word_lower: counterpart_lower }
        pair_key: { word_lower: canonical_pair_key }  (for grouping)
    """
    word_to_dialect = {}
    word_to_counterpart = {}
    pair_key_map = {}

    seen_same = set()

    for brit, amer in pairs:
        brit_l = brit.lower()
        amer_l = amer.lower()

        if brit_l == amer_l:
            seen_same.add(brit_l)
            continue  # skip pairs where both spellings are the same

        canonical = f"{brit_l}/{amer_l}"

        word_to_dialect[brit_l] = "british"
        word_to_dialect[amer_l] = "american"
        word_to_counterpart[brit_l] = amer_l
        word_to_counterpart[amer_l] = brit_l
        pair_key_map[brit_l] = canonical
        pair_key_map[amer_l] = canonical

    return word_to_dialect, word_to_counterpart, pair_key_map


# ─────────────────────────────────────────────────────────
# LATEX-AWARE TEXT EXTRACTION
# ─────────────────────────────────────────────────────────

# Patterns to strip from each line before word-checking
RE_COMMENT = re.compile(r'(?<!\\)%.*$')                     # strip comments
RE_COMMAND = re.compile(r'\\[a-zA-Z@]+\*?')                 # strip \command names (not their args)
RE_MATH_INLINE = re.compile(r'\$[^$]*?\$')                  # strip inline $...$
RE_LABEL_REF = re.compile(r'\\(?:label|ref|eqref|cref|Cref|autoref|nameref|cite|citep|citet|nocite|bibliography|bibliographystyle|input|include|usepackage|documentclass|begin|end)\{[^}]*\}')

# Environments whose content should be skipped entirely
SKIP_ENVS = {
    'equation', 'equation*', 'align', 'align*', 'gather', 'gather*',
    'multline', 'multline*', 'eqnarray', 'eqnarray*', 'math', 'displaymath',
    'lstlisting', 'verbatim', 'minted', 'tikzpicture', 'pgfpicture',
    'filecontents', 'filecontents*',
}


def strip_skip_environments(text):
    """Remove content inside math/code/tikz environments."""
    for env in SKIP_ENVS:
        # Non-greedy match for \begin{env}...\end{env}
        pattern = re.compile(
            r'\\begin\{' + re.escape(env) + r'\}.*?\\end\{' + re.escape(env) + r'\}',
            re.DOTALL
        )
        text = pattern.sub('', text)
    return text


def extract_words_from_line(line):
    """Extract prose words from a single LaTeX line, skipping commands/math/refs."""
    line = RE_COMMENT.sub('', line)
    line = RE_MATH_INLINE.sub(' ', line)
    line = RE_LABEL_REF.sub(' ', line)
    line = RE_COMMAND.sub(' ', line)
    # Remove braces, brackets, and other LaTeX syntax
    line = re.sub(r'[{}()\[\]~\\&$#^_]', ' ', line)
    # Split into words and return only alphabetic tokens
    return [w for w in re.findall(r"[a-zA-Z''-]+", line) if len(w) > 1]


# ─────────────────────────────────────────────────────────
# FILE SCANNING
# ─────────────────────────────────────────────────────────

def scan_file(filepath, word_to_dialect, pair_key_map):
    """
    Scan a single file and return a list of findings.
    Each finding: (filepath, line_number, word_found, dialect, pair_key, line_text)
    """
    findings = []
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            full_text = f.read()
    except Exception as e:
        print(f"  Warning: could not read {filepath}: {e}", file=sys.stderr)
        return findings

    # Strip skip-environments from the full text for accurate line mapping
    # We'll do per-line checking but skip lines inside those environments.
    # A simpler approach: track environment depth per line.
    in_skip_env = 0
    lines = full_text.split('\n')

    for line_no, line in enumerate(lines, start=1):
        # Track environment entry/exit
        for env in SKIP_ENVS:
            in_skip_env += len(re.findall(r'\\begin\{' + re.escape(env) + r'\}', line))
            in_skip_env -= len(re.findall(r'\\end\{' + re.escape(env) + r'\}', line))

        if in_skip_env > 0:
            continue

        words = extract_words_from_line(line)
        for word in words:
            word_lower = word.lower()
            if word_lower in word_to_dialect:
                findings.append((
                    str(filepath),
                    line_no,
                    word,
                    word_to_dialect[word_lower],
                    pair_key_map[word_lower],
                    line.strip(),
                ))
    return findings


def scan_files(file_list, word_to_dialect, pair_key_map):
    """Scan a list of files and return all findings."""
    all_findings = []
    files_scanned = 0

    for fpath in file_list:
        if not fpath.exists():
            print(f"  [SKIP] {fpath} not found")
            continue
        findings = scan_file(fpath, word_to_dialect, pair_key_map)
        all_findings.extend(findings)
        files_scanned += 1

    return all_findings, files_scanned


# ─────────────────────────────────────────────────────────
# REPORTING
# ─────────────────────────────────────────────────────────

RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
DIM = "\033[2m"


def report_results(findings, target_dialect, word_to_counterpart, csv_path=None):
    """Print a human-readable report and optionally write CSV."""

    if not findings:
        print(f"\n{GREEN}[OK] No British/American English variants found in scanned files.{RESET}")
        return

    # Count by dialect
    british_count = sum(1 for f in findings if f[3] == "british")
    american_count = sum(1 for f in findings if f[3] == "american")

    # Auto-detect if no target specified
    if target_dialect is None:
        if british_count > 0 and american_count > 0:
            dominant = "british" if british_count >= american_count else "american"
            print(f"\n{YELLOW}[!] No target dialect specified. Auto-detected dominant dialect: {BOLD}{dominant}{RESET}")
            print(f"   ({british_count} British words, {american_count} American words)")
            target_dialect = dominant
        elif british_count > 0:
            target_dialect = "british"
            print(f"\n{GREEN}[OK] All {british_count} matched words are British English.{RESET}")
            return
        else:
            target_dialect = "american"
            print(f"\n{GREEN}[OK] All {american_count} matched words are American English.{RESET}")
            return

    other_dialect = "american" if target_dialect == "british" else "british"

    # Filter to only violations (words NOT in the target dialect)
    violations = [f for f in findings if f[3] != target_dialect]

    if not violations:
        total = british_count + american_count
        print(f"\n{GREEN}[OK] All {total} matched words are consistent {target_dialect.title()} English.{RESET}")
        return

    # Group violations by file
    by_file = defaultdict(list)
    for v in violations:
        by_file[v[0]].append(v)

    # Summary
    print(f"\n{RED}{'=' * 70}{RESET}")
    print(f"{RED}{BOLD}  DIALECT INCONSISTENCIES FOUND{RESET}")
    print(f"{RED}{'=' * 70}{RESET}")
    print(f"  Target dialect : {BOLD}{target_dialect.title()} English{RESET}")
    print(f"  Total words    : {british_count} British + {american_count} American = {british_count + american_count}")
    print(f"  Violations     : {RED}{BOLD}{len(violations)}{RESET} words using {other_dialect.title()} spelling")
    print(f"  Files affected : {len(by_file)}")
    print(f"{RED}{'-' * 70}{RESET}")

    for filepath in sorted(by_file.keys()):
        file_violations = by_file[filepath]
        print(f"\n  {CYAN}{BOLD}{filepath}{RESET}  ({len(file_violations)} violation{'s' if len(file_violations) != 1 else ''})")

        for _, line_no, word, dialect, pair_key, line_text in sorted(file_violations, key=lambda x: x[1]):
            replacement = word_to_counterpart.get(word.lower(), "?")
            # Preserve original case
            if word[0].isupper():
                replacement = replacement[0].upper() + replacement[1:]
            if word.isupper():
                replacement = replacement.upper()

            print(f"    {DIM}L{line_no:>4}{RESET}  {RED}{word}{RESET} ->{GREEN}{replacement}{RESET}")

            # Show context (truncated)
            ctx = line_text
            if len(ctx) > 80:
                # Try to show the word in context
                idx = ctx.lower().find(word.lower())
                if idx > 30:
                    ctx = "..." + ctx[idx - 25:]
                if len(ctx) > 80:
                    ctx = ctx[:77] + "..."
            print(f"           {DIM}{ctx}{RESET}")

    print(f"\n{RED}{'-' * 70}{RESET}")

    # Show unique word pairs involved
    unique_pairs = sorted(set(v[4] for v in violations))
    print(f"\n  {BOLD}Word pairs involved ({len(unique_pairs)}):{RESET}")
    for pair in unique_pairs:
        brit, amer = pair.split('/')
        if target_dialect == "british":
            print(f"    {RED}{amer}{RESET} ->{GREEN}{brit}{RESET}")
        else:
            print(f"    {RED}{brit}{RESET} ->{GREEN}{amer}{RESET}")

    print()

    # CSV export
    if csv_path:
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['file', 'line', 'word', 'dialect', 'replacement', 'context'])
            for filepath, line_no, word, dialect, pair_key, line_text in violations:
                replacement = word_to_counterpart.get(word.lower(), "")
                writer.writerow([filepath, line_no, word, dialect, replacement, line_text])
        print(f"  {GREEN}CSV report written to: {csv_path}{RESET}\n")


# ─────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Check British vs American English consistency in LaTeX chapter files.",
    )
    parser.add_argument(
        '--dialect', '-d',
        choices=['british', 'american'],
        default=None,
        help='Target dialect to enforce. If omitted, auto-detects the dominant one.'
    )
    parser.add_argument(
        '--csv',
        default=None,
        help='Export violations to a CSV file'
    )
    parser.add_argument(
        '--no-color',
        action='store_true',
        help='Disable colored output'
    )

    args = parser.parse_args()

    if args.no_color or not sys.stdout.isatty():
        global RESET, BOLD, RED, GREEN, YELLOW, CYAN, DIM
        RESET = BOLD = RED = GREEN = YELLOW = CYAN = DIM = ""

    word_to_dialect, word_to_counterpart, pair_key_map = build_lookups(WORD_PAIRS)

    print(f"\n{BOLD}Scanning chapter files{RESET}")
    print(f"  Target     : {args.dialect or 'auto-detect'}")
    print(f"  Dictionary : {len(word_to_dialect)} words in {len(set(pair_key_map.values()))} pairs")

    findings, files_scanned = scan_files(CHAPTER_FILES, word_to_dialect, pair_key_map)

    print(f"  Files      : {files_scanned} scanned")

    report_results(findings, args.dialect, word_to_counterpart, args.csv)


if __name__ == '__main__':
    main()