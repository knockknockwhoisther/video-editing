"""ONE LINE — the 25-second timeline. Reel time t (s); the music enters at song 6.862 s, so reel = song - M0."""
from ol import BEAT, SONG_DROP

M0 = SONG_DROP - 8 * BEAT          # song 6.862 = reel 0
DUR = 25.0


def b(k):
    """Reel time of beat k (beat 0 = reel 0; the drop is beat 8)."""
    return k * BEAT


DROP = b(8)          # 4.884  page -> floor
SEAM_23 = b(12)      # 7.326
PORTAL = b(16)       # 9.768  the visor (bar line)
SEAM_45 = b(21)      # 12.821 crest over the exit window
SEAM_56 = b(28)      # 17.094
SEAM_67 = b(31)      # 18.926 C -> D
LOCK = b(36)         # 21.978 the music cut, the mark locks

SEQS = [  # id, name, reel in, reel out
    ("S1", "THE PAGE", 0.0, DROP),
    ("S2", "THE FLOOR", DROP, SEAM_23),
    ("S3", "THE VISOR", SEAM_23, PORTAL),
    ("S4", "THE CORRIDOR", PORTAL, SEAM_45),
    ("S5", "THE WORD", SEAM_45, SEAM_56),
    ("S6", "THE COUNTER", SEAM_56, SEAM_67),
    ("S7", "THE MARK", SEAM_67, LOCK),
    ("S8", "THE LOCK", LOCK, DUR),
]
