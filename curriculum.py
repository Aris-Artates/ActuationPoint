"""
ACTUATION POINT — Curriculum data module.

100% DATA. No game logic, no rendering, no pygame imports. The engine
(input_handler.tokenize_payload) interprets the payload specs below.

PAYLOAD SPEC RULES (interpreted by the engine, documented here for authors):

  * A plain string is normally typed character-by-character, INCLUDING spaces
    ("hot tea" = h,o,t,<space>,t,e,a). Space lives on the left thumb of the
    Corne, so phrase drills train the thumb cluster too.
  * If EVERY space-separated part of a string matches an atomic pattern, the
    string is a sequence of atomic tokens instead ("C-c C-v" = two chords,
    "<up> <up>" = two arrow presses; the separating spaces are NOT typed).
  * Atomic patterns:  chords  "C-x" / "G-x" / "A-x"  (Ctrl / GUI / Alt + key)
                      specials "<up>" "<down>" "<left>" "<right>" "<home>"
                               "<end>" "<pgup>" "<pgdn>" "<enter>" "<f1>".."<f12>"
  * A dict {"stages": [spec, spec, ...]} is a multi-stage enemy (boss shield
    layers): each stage is a full payload that must be completed in order.

LEVEL FIELDS:
  name / phase / brief / skill      flavor + what the drill trains
  enemy_type   "drone" | "ice" | "sentry" | "sniper" | "boss"
  spawn_pool   list of payload specs (cycled, shuffled)
  spawn_count  total enemies for the level (ignored for survive_time)
  speed        descent-speed multiplier (1.0 = baseline)
  win_condition "clear_all" | "survive_time" | "accuracy_threshold"
  optional:    survive_seconds, accuracy_target, max_concurrent

KEYMAP GROUND TRUTH (Corne, Dvorak base — what each drill maps to):
  Row1: Tab  '  ,  .  P  Y  |  F  G  C  R  L  /
  Row2: Esc  A  O  E  U  I  |  D  H  T  N  S  -
  Row3: Sft  ;  Q  J  K  X  |  B  M  W  V  Z  Sft
  Thumbs: [NAV] [Space/Shift] [Bspc] | [Enter] [SYM] [FN]
  Home row mods (GACS): GUI/Alt/Ctrl/Shift on A,O,E,U and H,T,N,S.
"""

LEVELS = {

    # =====================================================================
    # PHASE 1 — ALPHA CORE (Dvorak stance)
    # =====================================================================

    # ---- 1.1 Home Row Anchors: one sub-level per finger pair.
    # Left home = A O E U I, right home = D H T N S. Spaces are typed
    # (left thumb), so even these drills exercise the thumb cluster.
    "1.1a": {
        "name": "Pinky Protocol",
        "phase": 1,
        "brief": "Outer perimeter breach. Calibrate pinky servos: A (left) and S (right).",
        "skill": "Home-row pinkies: A / S, alternating hands, plus space thumb.",
        "enemy_type": "drone",
        "spawn_pool": ["a s", "s a", "a s a s", "s a s a", "a a s s", "s s a a",
                       "a a a", "s s s", "as", "sa"],
        "spawn_count": 12, "speed": 0.7, "win_condition": "clear_all",
    },
    "1.1b": {
        "name": "Ring Resonance",
        "phase": 1,
        "brief": "Second ring of defenses. Ring fingers online: O (left) and N (right).",
        "skill": "Home-row ring fingers: O / N.",
        "enemy_type": "drone",
        "spawn_pool": ["o n", "n o", "o n o n", "n o n o", "o o n n", "n n o o",
                       "o o o", "n n n", "on", "no"],
        "spawn_count": 12, "speed": 0.7, "win_condition": "clear_all",
    },
    "1.1c": {
        "name": "Middle Management",
        "phase": 1,
        "brief": "Middle fingers carry the most traffic. Sync E (left) and T (right).",
        "skill": "Home-row middle fingers: E / T — the two most common letters.",
        "enemy_type": "drone",
        "spawn_pool": ["e t", "t e", "e t e t", "t e t e", "e e t t", "t t e e",
                       "e e e", "t t t", "et", "te"],
        "spawn_count": 12, "speed": 0.75, "win_condition": "clear_all",
    },
    "1.1d": {
        "name": "Index Homefire",
        "phase": 1,
        "brief": "Index fingers hold the line. Home positions: U (left) and H (right).",
        "skill": "Home-row index fingers: U / H.",
        "enemy_type": "drone",
        "spawn_pool": ["u h", "h u", "u h u h", "h u h u", "u u h h", "h h u u",
                       "u u u", "h h h", "uh", "hu"],
        "spawn_count": 12, "speed": 0.75, "win_condition": "clear_all",
    },
    "1.1e": {
        "name": "Inner Column Reach",
        "phase": 1,
        "brief": "The inner columns: a short lateral stretch. I (left index) and D (right index).",
        "skill": "Index-finger inner columns: I / D (lateral reach on home row).",
        "enemy_type": "drone",
        "spawn_pool": ["i d", "d i", "i d i d", "d i d i", "i i d d", "d d i i",
                       "i i i", "d d d", "id", "di"],
        "spawn_count": 12, "speed": 0.75, "win_condition": "clear_all",
    },
    "1.1f": {
        "name": "Vowel/Consonant Mesh",
        "phase": 1,
        "brief": "Cross-link the home row. Vowels left, consonants right — Dvorak's core idea.",
        "skill": "Mixed same-hand and cross-hand home-row transitions; aoeu/htns rolls.",
        "enemy_type": "drone",
        "spawn_pool": ["a e", "e a", "o u", "u o", "a u", "u a", "e i", "i e",
                       "o e", "e o", "aoeu", "ueoa", "htns", "snth"],
        "spawn_count": 14, "speed": 0.8, "win_condition": "clear_all",
    },

    # ---- 1.2 Home Row Fragments: cross-hand 2-3 letter bursts.
    "1.2a": {
        "name": "Packet Fragments",
        "phase": 1,
        "brief": "Intercept two-byte packets. No thinking — pure hand alternation.",
        "skill": "Two-letter cross-hand fragments, no spaces (hand alternation rhythm).",
        "enemy_type": "drone",
        "spawn_pool": ["ah", "ha", "th", "ht", "sh", "hs", "no", "on", "et", "te",
                       "ut", "tu", "id", "di", "an", "na", "es", "se", "ot", "to",
                       "us", "su"],
        "spawn_count": 16, "speed": 0.85, "win_condition": "clear_all",
    },
    "1.2b": {
        "name": "Burst Traffic",
        "phase": 1,
        "brief": "Three-byte bursts inbound. Keep the alternation rolling.",
        "skill": "Three-letter home-row chains — nonsense strings force letter-level reading.",
        "enemy_type": "drone",
        "spawn_pool": ["aht", "hth", "sne", "tou", "dit", "hns", "eto", "uah",
                       "tha", "ent", "ist", "nsh", "dun", "oth", "sut", "hea"],
        "spawn_count": 16, "speed": 0.85, "win_condition": "clear_all",
    },

    # ---- 1.3 Home Row Words: real words built only from a o e u i d h t n s.
    "1.3a": {
        "name": "Dictionary Attack I",
        "phase": 1,
        "brief": "Real words in the datastream now. Home row only — hands never leave anchor.",
        "skill": "3-letter real words using only home-row keys.",
        "enemy_type": "drone",
        "spawn_pool": ["hat", "sun", "ten", "she", "out", "not", "the", "hit",
                       "sit", "tan", "net", "ton", "and", "his", "has", "hot",
                       "sat", "set", "son", "nut"],
        "spawn_count": 18, "speed": 0.9, "win_condition": "clear_all",
    },
    "1.3b": {
        "name": "Dictionary Attack II",
        "phase": 1,
        "brief": "Four-byte signatures. The mainframe is learning your rhythm — stay smooth.",
        "skill": "4-letter home-row words; longer same-hand runs.",
        "enemy_type": "drone",
        "spawn_pool": ["node", "host", "tune", "dose", "this", "hint", "dust",
                       "tide", "dish", "note", "nose", "shut", "thus", "unit",
                       "said", "tone", "aunt", "hand"],
        "spawn_count": 18, "speed": 0.9, "win_condition": "clear_all",
    },
    "1.3c": {
        "name": "Phrase Injection",
        "phase": 1,
        "brief": "Multi-word payloads. The space bar is your left thumb — trust it.",
        "skill": "Short phrases: home-row words joined by thumb-cluster spaces.",
        "enemy_type": "drone",
        "spawn_pool": ["the sun", "hot tea", "she sat", "this is it", "not a hint",
                       "one shot", "shut the node", "audit the host"],
        "spawn_count": 14, "speed": 0.9, "win_condition": "clear_all",
    },

    # ---- 1.4 Top Row Anchors: upward reach per finger pair.
    # Top row: ' , . P Y (left) | F G C R L / (right).
    "1.4a": {
        "name": "High Reach: Pinkies",
        "phase": 1,
        "brief": "Climb the perimeter wall. Pinkies reach up: ' (left) and / (right).",
        "skill": "Pinky upward reach: apostrophe (left pinky top) and slash (right outer top).",
        "enemy_type": "drone",
        "spawn_pool": ["' /", "/ '", "' / ' /", "/ ' / '", "' ' / /"],
        "spawn_count": 12, "speed": 0.75, "win_condition": "clear_all",
    },
    "1.4b": {
        "name": "High Reach: Rings",
        "phase": 1,
        "brief": "Ring fingers up the wall: , (left) and L (right).",
        "skill": "Ring-finger upward reach: comma and L.",
        "enemy_type": "drone",
        "spawn_pool": [", l", "l ,", ", l , l", "l , l ,", ", , l l"],
        "spawn_count": 12, "speed": 0.75, "win_condition": "clear_all",
    },
    "1.4c": {
        "name": "High Reach: Middles",
        "phase": 1,
        "brief": "Middle fingers stretch: . (left) and R (right).",
        "skill": "Middle-finger upward reach: period and R.",
        "enemy_type": "drone",
        "spawn_pool": [". r", "r .", ". r . r", "r . r .", ". . r r"],
        "spawn_count": 12, "speed": 0.75, "win_condition": "clear_all",
    },
    "1.4d": {
        "name": "High Reach: Indexes",
        "phase": 1,
        "brief": "Index fingers take the top corners: P/Y left, C/F right.",
        "skill": "Index-finger upward reaches: P, Y (left) and C, F (right).",
        "enemy_type": "drone",
        "spawn_pool": ["p c", "c p", "y f", "f y", "p y", "y p",
                       "p c p c", "y f y f", "f p", "c y"],
        "spawn_count": 14, "speed": 0.8, "win_condition": "clear_all",
    },
    "1.4e": {
        "name": "Inner Column: Top",
        "phase": 1,
        "brief": "Deep lateral stretch, top row: Y (left inner) and G (right inner).",
        "skill": "Index inner-column top reach: Y / G.",
        "enemy_type": "drone",
        "spawn_pool": ["y g", "g y", "y g y g", "g y g y", "g g y y"],
        "spawn_count": 12, "speed": 0.8, "win_condition": "clear_all",
    },

    # ---- 1.5 Top + Home Words: vertical combos.
    "1.5a": {
        "name": "Vertical Integration I",
        "phase": 1,
        "brief": "Two-row words. Fingers commute between home and top floors.",
        "skill": "3-letter words mixing top-row and home-row reaches.",
        "enemy_type": "drone",
        "spawn_pool": ["pat", "cat", "dog", "the", "run", "cut", "fun", "top",
                       "lot", "try", "fry", "cop"],
        "spawn_count": 16, "speed": 0.9, "win_condition": "clear_all",
    },
    "1.5b": {
        "name": "Vertical Integration II",
        "phase": 1,
        "brief": "Four-byte vertical payloads. Same-finger jumps ahead — watch for them.",
        "skill": "4-letter top+home words including same-finger vertical sequences.",
        "enemy_type": "drone",
        "spawn_pool": ["that", "port", "cart", "play", "clay", "fort", "dart",
                       "part", "copy", "curl", "chart", "torch"],
        "spawn_count": 16, "speed": 0.95, "win_condition": "clear_all",
    },
    "1.5c": {
        "name": "Shell Commands",
        "phase": 1,
        "brief": "You know these words. Your terminal muscle memory transfers here.",
        "skill": "Programmer vocabulary on top+home rows.",
        "enemy_type": "ice",
        "spawn_pool": ["loop", "grep", "find", "path", "ping", "port", "curl",
                       "echo", "cron", "sudo", "chip", "proc"],
        "spawn_count": 16, "speed": 0.9, "win_condition": "clear_all",
    },

    # ---- 1.6 Bottom Row Anchors: downward reach per finger pair.
    # Bottom row: ; Q J K X (left) | B M W V Z (right).
    "1.6a": {
        "name": "Low Reach: ; and B",
        "phase": 1,
        "brief": "Into the maintenance tunnels. Curl down: ; (left pinky) and B (right inner).",
        "skill": "Downward reach: semicolon (left pinky bottom) and B (right index inner bottom).",
        "enemy_type": "drone",
        "spawn_pool": ["; b", "b ;", "; b ; b", "b ; b ;", "; ; b b"],
        "spawn_count": 12, "speed": 0.75, "win_condition": "clear_all",
    },
    "1.6b": {
        "name": "Low Reach: Q and M",
        "phase": 1,
        "brief": "Rare keys, rusty hinges. Q (left ring) and M (right index).",
        "skill": "Downward reach: Q / M.",
        "enemy_type": "drone",
        "spawn_pool": ["q m", "m q", "q m q m", "m q m q", "q q m m"],
        "spawn_count": 12, "speed": 0.75, "win_condition": "clear_all",
    },
    "1.6c": {
        "name": "Low Reach: J and W",
        "phase": 1,
        "brief": "Deeper still. J (left middle) and W (right middle).",
        "skill": "Downward reach: J / W.",
        "enemy_type": "drone",
        "spawn_pool": ["j w", "w j", "j w j w", "w j w j", "j j w w"],
        "spawn_count": 12, "speed": 0.75, "win_condition": "clear_all",
    },
    "1.6d": {
        "name": "Low Reach: K and V",
        "phase": 1,
        "brief": "K (left index) and V (right ring). Almost through the sub-basement.",
        "skill": "Downward reach: K / V.",
        "enemy_type": "drone",
        "spawn_pool": ["k v", "v k", "k v k v", "v k v k", "k k v v"],
        "spawn_count": 12, "speed": 0.75, "win_condition": "clear_all",
    },
    "1.6e": {
        "name": "Low Reach: X and Z",
        "phase": 1,
        "brief": "The outermost archives: X (left index outer) and Z (right pinky).",
        "skill": "Downward reach: X / Z — the rarest letters.",
        "enemy_type": "drone",
        "spawn_pool": ["x z", "z x", "x z x z", "z x z x", "x x z z"],
        "spawn_count": 12, "speed": 0.75, "win_condition": "clear_all",
    },
    "1.6f": {
        "name": "Sub-Basement Sweep",
        "phase": 1,
        "brief": "Full bottom-row sweep. Every rare key, no anchor left behind.",
        "skill": "Mixed bottom-row combinations across both hands.",
        "enemy_type": "drone",
        "spawn_pool": ["q j", "j q", "k x", "x k", "m w", "w m", "w v", "v w",
                       "v b", "b v", "z m", "; q"],
        "spawn_count": 16, "speed": 0.8, "win_condition": "clear_all",
    },

    # ---- 1.7 Full Alpha Master: all three rows.
    "1.7a": {
        "name": "Full Spectrum I",
        "phase": 1,
        "brief": "All three rows live. The whole alpha grid is your weapon now.",
        "skill": "4-5 letter words spanning all rows, including rare letters.",
        "enemy_type": "drone",
        "spawn_pool": ["quick", "brown", "jumps", "vexed", "zebra", "waltz",
                       "jazz", "quiz", "maze", "expo"],
        "spawn_count": 16, "speed": 1.0, "win_condition": "clear_all",
    },
    "1.7b": {
        "name": "Full Spectrum II",
        "phase": 1,
        "brief": "Six-byte encrypted words. Hacker vocabulary — read fast, type faster.",
        "skill": "6-9 letter words; sustained multi-row sequences.",
        "enemy_type": "ice",
        "spawn_pool": ["cyborg", "matrix", "kernel", "binary", "cypher", "python",
                       "daemon", "socket", "packet", "buffer", "vector", "syntax",
                       "mainframe"],
        "spawn_count": 16, "speed": 1.0, "win_condition": "clear_all",
    },
    "1.7c": {
        "name": "Stress Test",
        "phase": 1,
        "brief": "Sixty seconds of maximum-entropy words. Survive the flood.",
        "skill": "Pangram-style stress words under time pressure.",
        "enemy_type": "drone",
        "spawn_pool": ["jackpot", "vortex", "quiver", "zombie", "wizard", "quartz",
                       "sphinx", "zephyr", "jukebox", "complex", "joking", "hexed"],
        "spawn_count": 30, "speed": 1.1,
        "win_condition": "survive_time", "survive_seconds": 60,
    },
    "1.7d": {
        "name": "ALPHA CLEARANCE",
        "phase": 1,
        "brief": "Final alpha gate. Full sentences, 90%+ accuracy required for clearance.",
        "skill": "Full sentences with spaces — alpha mastery certification.",
        "enemy_type": "ice",
        "spawn_pool": ["the quick node", "hack the matrix", "boot up now",
                       "purge the cache", "spoof the signal", "jack in and vanish",
                       "zero day exploit", "breach the kernel"],
        "spawn_count": 12, "speed": 1.0,
        "win_condition": "accuracy_threshold", "accuracy_target": 0.90,
    },

    # =====================================================================
    # PHASE 2 — PROGRAMMER'S LAYER (SYM held with right thumb)
    # SYM layer: left home ( { [ < =   right home + > ) } ]
    #            top row  ! @ # $ %    ^ & * \ |
    #            bottom   _ : ; ? /    - & | . ,
    # =====================================================================

    "2.1a": {
        "name": "Sym Layer: Openers",
        "phase": 2,
        "brief": "Hold SYM with your right thumb. Left home row becomes ( { [ < =.",
        "skill": "SYM layer, left home row: each opener on a home-position finger.",
        "enemy_type": "drone",
        "spawn_pool": ["(", "{", "[", "<", "=", "(", "{", "[", "<", "="],
        "spawn_count": 15, "speed": 0.7, "win_condition": "clear_all",
    },
    "2.1b": {
        "name": "Sym Layer: Closers",
        "phase": 2,
        "brief": "Right home row answers: + > ) } ]. Same thumb hold, other hand.",
        "skill": "SYM layer, right home row: closers and plus.",
        "enemy_type": "drone",
        "spawn_pool": [")", "}", "]", ">", "+", ")", "}", "]", ">", "+"],
        "spawn_count": 15, "speed": 0.7, "win_condition": "clear_all",
    },
    "2.1c": {
        "name": "Sym Layer: Top Deck",
        "phase": 2,
        "brief": "SYM top row: shell operators and shifted numbers, one keystroke each.",
        "skill": "SYM layer top row: ! @ # $ % (left) and ^ & * \\ | (right).",
        "enemy_type": "drone",
        "spawn_pool": ["!", "@", "#", "$", "%", "^", "&", "*", "\\", "|"],
        "spawn_count": 16, "speed": 0.7, "win_condition": "clear_all",
    },
    "2.1d": {
        "name": "Sym Layer: Lower Deck",
        "phase": 2,
        "brief": "SYM bottom row: the punctuation that glues code together.",
        "skill": "SYM layer bottom row: _ : ; ? / and - . ,",
        "enemy_type": "drone",
        "spawn_pool": ["_", ":", ";", "?", "/", "-", ".", ","],
        "spawn_count": 16, "speed": 0.7, "win_condition": "clear_all",
    },

    "2.2a": {
        "name": "Bracket Handshake",
        "phase": 2,
        "brief": "Open, close. Left hand opens, right hand closes — a cross-hand handshake.",
        "skill": "Open+close bracket pairs: mirrored home-row positions on SYM.",
        "enemy_type": "drone",
        "spawn_pool": ["()", "{}", "[]", "<>", "()", "{}", "[]", "<>"],
        "spawn_count": 16, "speed": 0.8, "win_condition": "clear_all",
    },
    "2.2b": {
        "name": "Nested Structures",
        "phase": 2,
        "brief": "Brackets inside brackets. Track depth like a parser.",
        "skill": "Nested bracket sequences; sustained SYM-layer holds.",
        "enemy_type": "ice",
        "spawn_pool": ["([])", "{[]}", "(())", "[{}]", "<[]>", "({})"],
        "spawn_count": 14, "speed": 0.8, "win_condition": "clear_all",
    },
    "2.2c": {
        "name": "Payload Wrapping",
        "phase": 2,
        "brief": "Brackets with cargo. Release SYM for the letter, re-hold to close.",
        "skill": "Layer toggling: SYM → base → SYM inside one payload. <T> needs home-row shift.",
        "enemy_type": "drone",
        "spawn_pool": ["(x)", "[i]", "{n}", "<T>", "(a)", "[0]", "{s}"],
        "spawn_count": 14, "speed": 0.85, "win_condition": "clear_all",
    },

    "2.3a": {
        "name": "Comparison Ops",
        "phase": 2,
        "brief": "The mainframe evaluates conditions. So do you: == != <= >=.",
        "skill": "Two-symbol comparison operators as single fluid motions.",
        "enemy_type": "drone",
        "spawn_pool": ["==", "!=", "<=", ">=", "<", ">"],
        "spawn_count": 15, "speed": 0.85, "win_condition": "clear_all",
    },
    "2.3b": {
        "name": "Assignment Ops",
        "phase": 2,
        "brief": "Mutate state faster than the garbage collector can watch.",
        "skill": "Assignment and arithmetic operator clusters.",
        "enemy_type": "drone",
        "spawn_pool": ["+=", "-=", "*=", "/=", "=", "++", "--", "**"],
        "spawn_count": 15, "speed": 0.85, "win_condition": "clear_all",
    },
    "2.3c": {
        "name": "Logic Gates",
        "phase": 2,
        "brief": "AND, OR, XOR, SHIFT. Think in bits, type in symbols.",
        "skill": "Logic and bitwise operators, including doubled symbols.",
        "enemy_type": "ice",
        "spawn_pool": ["&&", "||", "&", "|", "!", "^", "<<", ">>"],
        "spawn_count": 15, "speed": 0.85, "win_condition": "clear_all",
    },
    "2.3d": {
        "name": "Pointers & Arrows",
        "phase": 2,
        "brief": "Dereference the corporate data structure. Follow every arrow.",
        "skill": "Arrow, scope and access operators: -> => :: . .. ...",
        "enemy_type": "drone",
        "spawn_pool": ["->", "=>", "::", ".", "..", "...", ":"],
        "spawn_count": 15, "speed": 0.85, "win_condition": "clear_all",
    },

    "2.4a": {
        "name": "Syntax Splice I",
        "phase": 2,
        "brief": "Letters and symbols interleave now. Your thumb learns when to hold SYM.",
        "skill": "Alpha+symbol fragments — constant base↔SYM layer toggling.",
        "enemy_type": "drone",
        "spawn_pool": ["def()", "for()", "if()", "x=1", "i++", "a[0]", "f(x)"],
        "spawn_count": 15, "speed": 0.9, "win_condition": "clear_all",
    },
    "2.4b": {
        "name": "Syntax Splice II",
        "phase": 2,
        "brief": "Denser splices. Braces, semicolons, fat arrows.",
        "skill": "Fragment patterns from JS/TS/C: mixed rows and layers.",
        "enemy_type": "drone",
        "spawn_pool": ["fn()", "{};", "[];", "()=>", "key:val", "obj.x"],
        "spawn_count": 15, "speed": 0.9, "win_condition": "clear_all",
    },
    "2.4c": {
        "name": "Conditional Strike",
        "phase": 2,
        "brief": "Full boolean expressions. Evaluate the guard, execute the strike.",
        "skill": "Variable-operator-variable patterns; alternating alpha/symbol.",
        "enemy_type": "ice",
        "spawn_pool": ["a==b", "x!=y", "i+=1", "n<=9", "p||q", "a&&b", "x>>2"],
        "spawn_count": 15, "speed": 0.9, "win_condition": "clear_all",
    },

    "2.5a": {
        "name": "Code Injection I",
        "phase": 2,
        "brief": "Real code fragments. Inject them before the parser rejects you.",
        "skill": "Multi-token code snippets: brackets, operators, indices.",
        "enemy_type": "ice",
        "spawn_pool": ["if(x){", "for(i)", "a=[1]", "x->y", "s[i:j]", "(a,b)"],
        "spawn_count": 14, "speed": 0.9, "win_condition": "clear_all",
    },
    "2.5b": {
        "name": "Code Injection II",
        "phase": 2,
        "brief": "Python-flavored payloads, spaces included. Keep the thumb honest.",
        "skill": "Statements with spaces: alpha, SYM, and thumb keys together.",
        "enemy_type": "ice",
        "spawn_pool": ["def f():", "return 0;", "print()", "x={};", "y=[];", "a.b()"],
        "spawn_count": 14, "speed": 0.9, "win_condition": "clear_all",
    },
    "2.5c": {
        "name": "SYM CLEARANCE",
        "phase": 2,
        "brief": "Full lines of code, 90%+ accuracy. Pass this and the symbol layer is yours.",
        "skill": "Complete code lines — symbol-layer mastery certification.",
        "enemy_type": "ice",
        "spawn_pool": ["if x != 0:", "arr[i] += 1", "fn() => {}", "for i in s:",
                       "x = a || b", "ptr->next"],
        "spawn_count": 12, "speed": 0.95,
        "win_condition": "accuracy_threshold", "accuracy_target": 0.90,
    },

    # =====================================================================
    # PHASE 3 — NAVIGATION, CHORDS & UTILITY
    # Chords use the GACS home-row mods: hold A/O/E/U or H/T/N/S past the
    # tapping term and it becomes GUI/Alt/Ctrl/Shift. The game only sees the
    # OS-level chord (Ctrl+C etc.) — the firmware does the work.
    # =====================================================================

    "3.1a": {
        "name": "ICE Breaker: Clipboard",
        "phase": 3,
        "brief": "ICE walls only crack under chords. Hold E (Ctrl) on the home row, strike the letter.",
        "skill": "Home-row-mod Ctrl chords: copy / paste / cut / undo.",
        "enemy_type": "ice",
        "spawn_pool": ["C-c", "C-v", "C-x", "C-z"],
        "spawn_count": 12, "speed": 0.65, "win_condition": "clear_all",
    },
    "3.1b": {
        "name": "ICE Breaker: Ops",
        "phase": 3,
        "brief": "Save, select, search, redo. The four chords that run your editor.",
        "skill": "More Ctrl chords via home-row mods: C-s C-a C-f C-y.",
        "enemy_type": "ice",
        "spawn_pool": ["C-s", "C-a", "C-f", "C-y"],
        "spawn_count": 12, "speed": 0.65, "win_condition": "clear_all",
    },
    "3.1c": {
        "name": "ICE Breaker: GUI",
        "phase": 3,
        "brief": "GUI chords: hold A (left pinky) for the GUI mod. WARNING: your OS may "
                 "intercept these (Win+V opens clipboard history) — expect interference.",
        "skill": "GUI home-row-mod chords (pinky hold): G-c, G-v, G-space.",
        "enemy_type": "ice",
        "spawn_pool": ["G-c", "G-v", "G-space"],
        "spawn_count": 10, "speed": 0.6, "win_condition": "clear_all",
    },
    "3.1d": {
        "name": "ICE Breaker: Alt",
        "phase": 3,
        "brief": "Alt chords: hold O (ring) for Alt. The OS grabs Alt-Tab — fight through it.",
        "skill": "Alt home-row-mod chords (ring-finger hold).",
        "enemy_type": "ice",
        "spawn_pool": ["A-Tab", "A-f", "A-d", "A-e"],
        "spawn_count": 10, "speed": 0.6, "win_condition": "clear_all",
    },

    "3.2a": {
        "name": "Chord Chains I",
        "phase": 3,
        "brief": "Double-layer ICE. Two chords in sequence — release the mod fully between them.",
        "skill": "Chord sequences: clean mod release/re-press timing.",
        "enemy_type": "ice",
        "spawn_pool": ["C-c C-v", "C-a C-c", "C-z C-y"],
        "spawn_count": 12, "speed": 0.7, "win_condition": "clear_all",
    },
    "3.2b": {
        "name": "Chord Chains II",
        "phase": 3,
        "brief": "Heavier ICE. Save-close, cut-paste, find-all.",
        "skill": "More chord pairs; alternating chord fingers.",
        "enemy_type": "ice",
        "spawn_pool": ["C-s C-w", "C-x C-v", "C-f C-a"],
        "spawn_count": 12, "speed": 0.7, "win_condition": "clear_all",
    },

    "3.3a": {
        "name": "Sentry Scan: Arrows",
        "phase": 3,
        "brief": "Stealth sentries phase in and out. NAV layer: left thumb hold, arrows on HTNS.",
        "skill": "NAV-layer arrows: ← ↓ ↑ → on the right home positions.",
        "enemy_type": "sentry",
        "spawn_pool": ["<up>", "<down>", "<left>", "<right>"],
        "spawn_count": 12, "speed": 0.7, "win_condition": "clear_all",
    },
    "3.3b": {
        "name": "Sentry Scan: Vectors",
        "phase": 3,
        "brief": "Two-step movement vectors. Hold NAV, walk the arrows.",
        "skill": "Arrow sequences without releasing the NAV thumb hold.",
        "enemy_type": "sentry",
        "spawn_pool": ["<up> <up>", "<down> <down>", "<left> <left>",
                       "<right> <right>", "<up> <right>", "<down> <left>",
                       "<left> <up>", "<right> <down>"],
        "spawn_count": 14, "speed": 0.75, "win_condition": "clear_all",
    },
    "3.3c": {
        "name": "Sentry Scan: Jumps",
        "phase": 3,
        "brief": "Long-range jumps: Home/End flank the arrows, PgUp/PgDn sit below.",
        "skill": "NAV-layer Home / End / PgUp / PgDn positions.",
        "enemy_type": "sentry",
        "spawn_pool": ["<home>", "<end>", "<pgup>", "<pgdn>",
                       "<home> <end>", "<pgup> <pgdn>"],
        "spawn_count": 14, "speed": 0.75, "win_condition": "clear_all",
    },

    "3.4a": {
        "name": "Sniper Mode",
        "phase": 3,
        "brief": "Cloaked sentries on the targeting grid. Walk the crosshair onto them "
                 "with NAV arrows, then EXECUTE with Enter (right thumb).",
        "skill": "Crosshair pathing: arrow precision + Enter thumb confirm.",
        "enemy_type": "sniper",
        "spawn_pool": ["<right> <enter>", "<left> <enter>", "<up> <enter>",
                       "<down> <enter>", "<right> <right> <enter>",
                       "<left> <up> <enter>", "<right> <right> <up> <enter>",
                       "<left> <left> <down> <enter>", "<up> <up> <right> <enter>",
                       "<down> <right> <right> <enter>"],
        "spawn_count": 10, "speed": 0.8,
        "win_condition": "clear_all", "max_concurrent": 1,
    },

    "3.5a": {
        "name": "FN Layer: Numpad",
        "phase": 3,
        "brief": "Hold FN (right thumb): your right hand becomes a numpad. 7-8-9 on top.",
        "skill": "FN-layer numpad digits on the right hand.",
        "enemy_type": "drone",
        "spawn_pool": ["7", "8", "9", "4", "5", "6", "1", "2", "3", "0"],
        "spawn_count": 16, "speed": 0.75, "win_condition": "clear_all",
    },
    "3.5b": {
        "name": "FN Layer: Calculator",
        "phase": 3,
        "brief": "Forty-five seconds of arithmetic fire. Operators live on the outer column.",
        "skill": "Numpad digits + operators without leaving the FN hold.",
        "enemy_type": "drone",
        "spawn_pool": ["7+8", "4*5", "9-3", "1/2", "6+2", "8*0", "5-5", "9/3"],
        "spawn_count": 25, "speed": 0.85,
        "win_condition": "survive_time", "survive_seconds": 45,
    },
    "3.5c": {
        "name": "FN Layer: F-Keys",
        "phase": 3,
        "brief": "Left hand on FN: F1-F12 in a 3x4 grid. Refresh, rename, fullscreen, devtools.",
        "skill": "FN-layer function keys on the left hand.",
        "enemy_type": "drone",
        "spawn_pool": ["<f1>", "<f5>", "<f11>", "<f12>", "<f2>", "<f4>",
                       "<f7>", "<f10>"],
        "spawn_count": 14, "speed": 0.75, "win_condition": "clear_all",
    },

    # ---- 3.6 Boss Encounters: multi-stage shield layers.
    "3.6a": {
        "name": "BOSS: Sector Warden",
        "phase": 3,
        "brief": "A warden-class construct. Strip its shields: alpha core, symbol lattice, chord lock.",
        "skill": "Mode switching under pressure: words → symbols → chords per enemy.",
        "enemy_type": "boss",
        "spawn_pool": [
            {"stages": ["breach", "(){}", "C-c"]},
            {"stages": ["daemon", "!=", "C-x C-v"]},
            {"stages": ["cipher", "[0]+=1", "C-a C-s"]},
        ],
        "spawn_count": 3, "speed": 0.5, "win_condition": "clear_all",
        "max_concurrent": 1,
    },
    "3.6b": {
        "name": "BOSS: Kill Chain",
        "phase": 3,
        "brief": "Sequential shield layers: shell command, chord, command, confirm. "
                 "One clean kill chain per construct.",
        "skill": "Long mixed sequences: typing → chording → typing → thumb Enter.",
        "enemy_type": "boss",
        "spawn_pool": [
            {"stages": ["sudo rm", "C-c", "git push", "<enter>"]},
            {"stages": ["make all", "C-z", "git pull", "<enter>"]},
            {"stages": ["ssh root", "C-f", "ls -la", "<enter>"]},
        ],
        "spawn_count": 3, "speed": 0.5, "win_condition": "clear_all",
        "max_concurrent": 1,
    },
    "3.6c": {
        "name": "FINAL: The Mainframe",
        "phase": 3,
        "brief": "The core itself. Words, code, chords and navigation in one gauntlet. "
                 "85%+ accuracy or the trace completes and you burn.",
        "skill": "Everything: full-keymap fluency certification.",
        "enemy_type": "boss",
        "spawn_pool": [
            {"stages": ["the quick onyx sphinx", "if x != 0:", "C-a C-c C-v",
                        "<up> <up> <down> <enter>", "jack out now"]},
            {"stages": ["ghost in the machine", "arr[i] += 1", "C-s C-z C-y",
                        "<home> <end> <pgdn> <enter>", "vanish. zero trace"]},
        ],
        "spawn_count": 2, "speed": 0.45,
        "win_condition": "accuracy_threshold", "accuracy_target": 0.85,
        "max_concurrent": 1,
    },
}

# Progression order: levels unlock strictly in this sequence.
LEVEL_ORDER = [
    "1.1a", "1.1b", "1.1c", "1.1d", "1.1e", "1.1f",
    "1.2a", "1.2b",
    "1.3a", "1.3b", "1.3c",
    "1.4a", "1.4b", "1.4c", "1.4d", "1.4e",
    "1.5a", "1.5b", "1.5c",
    "1.6a", "1.6b", "1.6c", "1.6d", "1.6e", "1.6f",
    "1.7a", "1.7b", "1.7c", "1.7d",
    "2.1a", "2.1b", "2.1c", "2.1d",
    "2.2a", "2.2b", "2.2c",
    "2.3a", "2.3b", "2.3c", "2.3d",
    "2.4a", "2.4b", "2.4c",
    "2.5a", "2.5b", "2.5c",
    "3.1a", "3.1b", "3.1c", "3.1d",
    "3.2a", "3.2b",
    "3.3a", "3.3b", "3.3c",
    "3.4a",
    "3.5a", "3.5b", "3.5c",
    "3.6a", "3.6b", "3.6c",
]

PHASE_NAMES = {
    1: "PHASE 1 // ALPHA CORE",
    2: "PHASE 2 // PROGRAMMER'S LAYER",
    3: "PHASE 3 // NAV, CHORDS & UTILITY",
}
