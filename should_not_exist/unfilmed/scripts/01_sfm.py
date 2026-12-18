"""UNFILMED step 1: structure-from-motion on source frames 1150-1279 (S18b, rising aerial over the causeway).
pycolmap (CPU): SIFT features, sequential matching (+ loop overlap), incremental mapping, single shared camera."""
import pycolmap, os, shutil, pathlib
R = '/home/user/video-editing'; B = f'{R}/should_not_exist/unfilmed/build'
img = pathlib.Path(f'{B}/images'); img.mkdir(parents=True, exist_ok=True)
for f in range(1150, 1280):
    d = img / f'f{f:05d}.jpg'
    if not d.exists(): os.symlink(f'{R}/fpv_stress_test/cache/src1k/f{f:05d}.jpg', d)
db = f'{B}/db.db'
if os.path.exists(db): os.remove(db)
ext = pycolmap.FeatureExtractionOptions(); ext.sift.max_num_features = 12000
pycolmap.extract_features(db, str(img), camera_mode=pycolmap.CameraMode.SINGLE, extraction_options=ext)
mo = pycolmap.SequentialPairingOptions(); mo.overlap = 15
pycolmap.match_sequential(db, pairing_options=mo)
out = pathlib.Path(f'{B}/sparse'); shutil.rmtree(out, ignore_errors=True); out.mkdir()
maps = pycolmap.incremental_mapping(db, str(img), str(out))
for k, m in maps.items(): print(k, m.summary())
