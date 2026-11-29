"""Design profiles: each proportional Katagami member is Inter run through the same
transforms with its own parameters. Every number here is explained in SPEC.md."""

from __future__ import annotations

from dataclasses import replace, dataclass, field


@dataclass(frozen=True)
class Profile:
    key: str  # build/<key>, fonts/<key>
    family: str
    file_stem: str
    # Curve shape: share of the way each quarter-arc handle moves toward its
    # corner. Positive squares the curve, negative rounds it toward a circle.
    square_upper: float
    square_lower: float
    counter_boost: float = 1.25  # counters move further so corner strokes keep their weight
    join_ease: float = 0.3  # share of the change a handle gets where a curve meets a stem
    notch_fill: float = 0.45  # share of the way a bowl-to-stem notch corner moves toward the stem's end
    valley_fill: float = 0.5  # share of the way the dip between m's arches rises toward the x-height
    square_punctuation: bool = False  # Inter's ss07 becomes the default
    tails: bool = True  # g's tail mirrors its bowl into a level cut; y and t end in vertical cuts
    t_slant: float = 0.0  # stems the top-left corner of t's stem drops, cutting its top at a slant
    two_square: float = 0.0  # extra squaring for the 2's bowl and spine, on top of the lowercase squaring
    c_close: float = 0.0  # share of c's opening closed: each level terminal moves half of it toward the other
    g_rise: float = 0.0  # share of the curl above the g tail's cut that the cut moves up
    condense: float = 1.0  # horizontal ink scale for every letter and figure, stems kept, on top of `widths`
    serif_reach: float = 0.0  # serifs: how far the square end reaches past each side of a stroke, in stroke widths; 0 cuts none
    serif_depth: float = 0.0  # serifs: how thick, as a share of the master's H crossbar
    serif_head: float = 0.0  # stems the tip of a lowercase head serif drops below its line
    serif_beak: float = 0.0  # stems an arm's vertical serif reaches past the arm
    serif_contrast: tuple[tuple[str, float], ...] = ()  # per master, the share of the way each point's y moves toward the next lighter master's
    two_storey_g: bool = False  # a two-bowl g drawn from the member's own o, behind a stylistic set (ss09)
    xheight_scale: float = 1.0  # the lowercase from baseline to x-height scaled; ascenders move down with it
    promote: tuple[str, ...] = ()  # Inter feature files whose alternates become the default
    widths: dict[str, float] = field(default_factory=dict)  # horizontal ink scale per glyph
    spacing: int = 0  # units added to each sidebearing; negative tightens
    space_width: int | None = None  # advance of the space; None keeps Inter's
    terminal_angle: float | None = None  # degrees from horizontal for cut terminals; None keeps Inter's
    ascender_lift: int = 0  # units the lowercase ascenders rise above the cap height
    f_overhang: float = 0.0  # Regular stems the f crossbar reaches past the stem's left edge, the same at every weight
    corner_radius: float = 0.0  # stems; rounds every sharp vertex of the outline
    weight_map: tuple[tuple[int, int], ...] = ((100, 100), (200, 200), (300, 300), (400, 400), (500, 500),
                                               (600, 580), (700, 670), (800, 780), (900, 900))


DIGITS = ("cv01-one.fea", "cv02-four.fea", "cv03-six.fea", "cv04-nine.fea", "cv09-three.fea")
# a capital I with serifs and an l with a tail, so I, l, 1 and | read apart (SPEC.md, Letters that read apart)
DISAMBIGUATION = ("cv05-l-tail.fea", "cv08-i-serif.fea")

SANS = Profile(
    key="sans",
    family="Katagami Sans",
    file_stem="KatagamiSans",
    square_upper=0.36,
    square_lower=0.32,
    square_punctuation=True,
    # flat-top 3, open 4, straight-stem 6 and 9, long-flag 1, serif I, tailed l,
    # G with spur (it reads apart from C), compact f
    promote=DIGITS + DISAMBIGUATION + ("cv10-g-spur.fea", "cv12-compact-f.fea"),
    terminal_angle=0.0,  # Camber cuts c, e, s, a and g level
    f_overhang=0.8,
    two_square=0.35,  # Camber's 2 turns as square as its O
    widths={
        "O": 0.90, "Q": 0.90, "C": 0.92, "G": 0.92, "D": 0.96,
        "o": 0.92, "c": 0.94, "e": 0.94,
        "b": 0.96, "d": 0.96, "p": 0.96, "q": 0.96, "g": 0.96,
        "E": 1.04, "F": 1.04, "L": 1.03, "S": 1.02,
    },
    # heavier than Inter from SemiBold up (Camber Bold ~ Inter 780)
    weight_map=((100, 100), (200, 200), (300, 300), (400, 400), (500, 500),
                (600, 620), (700, 740), (800, 840), (900, 900)),
)

# Inter's proportions and spacing with geometric, squared bowls, and every
# sharp vertex rounded. Katagami's figures and f, a few Mori and Geist touches.
# SPEC.md, Katagami Round.
ROUND = Profile(
    key="round",
    family="Katagami Round",
    file_stem="KatagamiRound",
    # geometric bowls, softer than Katagami Sans (0.36 / 0.32)
    square_upper=0.24,
    square_lower=0.22,
    notch_fill=0.35,
    # Katagami's figures, serif I, tailed l and compact f, and G with spur (Mori, Geist, DM Sans, Nacelle)
    promote=DIGITS + DISAMBIGUATION + ("cv10-g-spur.fea", "cv12-compact-f.fea"),
    spacing=-3,
    space_width=552,  # 270 per 1000 (Inter 281)
    terminal_angle=0.0,  # c, e, s, a and g cut level, as in Katagami Sans
    f_overhang=0.8,
    two_square=0.25,
    corner_radius=0.22,  # round only at the vertices
)

# Inter moved toward PP Mori and away from Inter's own tells: a lower
# x-height, tighter, wider capitals and round letters, a
# compact f, a t cut at a slant, no squaring. SPEC.md, Katagami Text.
TEXT = Profile(
    key="text",
    family="Katagami Text",
    file_stem="KatagamiText",
    # superellipse about 2.13 (Mori 2.12) from Inter's 2.15
    square_upper=-0.02,
    square_lower=-0.02,
    counter_boost=1.0,
    notch_fill=0.35,
    # Katagami's figures (the 6 and 9 read apart from b, q and g, the 3 from 8),
    # serif I, tailed l, G with a spur, compact f
    promote=DIGITS + DISAMBIGUATION + ("cv10-g-spur.fea", "cv12-compact-f.fea"),
    t_slant=0.45,  # the top of t's stem cut at about 20 degrees, as Mori's is
    f_overhang=0.8,
    c_close=0.25,  # c's terminals closer together, a rounder c
    g_rise=0.35,  # the g's tail ends higher
    condense=0.97,  # every letter and figure a little narrower
    xheight_scale=0.95,  # x-height 0.71 of the cap height (Inter 0.75)
    # halfway from Inter to Mori's ink proportions (Mori O/H 1.19, H 0.768 em, a 0.581 em)
    widths={
        "O": 1.05, "Q": 1.05, "C": 1.04, "G": 1.04, "D": 1.02,
        "o": 1.03, "c": 1.02, "e": 1.025, "s": 1.025, "a": 1.03,
        "E": 1.06, "F": 1.05, "L": 1.03, "S": 1.03,
        "H": 1.04, "N": 1.03, "U": 1.03, "A": 1.03, "B": 1.03, "K": 1.03, "P": 1.03, "R": 1.03,
        "T": 1.03, "V": 1.03, "X": 1.03, "Y": 1.03, "Z": 1.03,
    },
    spacing=-14,  # o sidebearing about 44 per 1000 (Inter 51, Mori 41)
    space_width=512,  # 250 per 1000 (Inter 281, Mori 225)
    terminal_angle=0.0,  # level cuts, as Mori cuts them
    # a lighter bold than Inter's, as Mori's is
    weight_map=((100, 100), (200, 200), (300, 300), (400, 400), (500, 480),
                (600, 560), (700, 640), (800, 760), (900, 900)),
)

# Katagami Text with the details of Geist Serif (Vercel): Text's outlines with high
# contrast and thin rising strokes, wedge serifs that taper to a fine tip and climb
# the stroke in a curved bracket, sloped wedge heads on lowercase stems, pointed
# beaks on arms, beaked faces on the curved terminals the serifs leave bare, and a
# g with two bowls. SPEC.md, Katagami Serif.
SERIF = replace(
    TEXT,
    key="serif",
    family="Katagami Serif",
    file_stem="KatagamiSerif",
    serif_reach=0.95,  # the wedge's tip, past each side of a stroke, at Regular
    serif_depth=1.25,  # of the H crossbar, where the wedge meets its bracket
    serif_head=0.7,  # stems the head serif's tip drops
    serif_beak=1.2,  # stems an arm's pointed beak runs past the bar
    serif_contrast=(("Regular", 0.75), ("Black", 0.45)),  # of the way to the next lighter master's y
    two_storey_g=True,  # a two-bowl g, as Geist Serif's, behind ss09; the default g keeps one bowl
    # Text's, but Inter's I: the serifs are cut into it, as into every stem
    promote=DIGITS + ("cv05-l-tail.fea", "cv10-g-spur.fea", "cv12-compact-f.fea"),
)

PROFILES = {p.key: p for p in (SANS, ROUND, TEXT, SERIF)}
