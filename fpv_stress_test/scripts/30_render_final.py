"""Final render: full film at 3840x2160 from the 4K source frame cache (resumable)."""
import zcore as Z, film
assert Z.W == 3840, 'run with ZSCALE=1.0'
Z.render_range('FINAL_4K', range(0, film.LAST + 1), film.frame, workers=4)
