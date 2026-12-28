"""Karma Shorts bloklarını doğrula ve video kesitlerini sessiz, kare-sayısı kesin MP4'e çevir.

Görüntü kaynağı ve etiket birbirinden ayrılmaz. Video olan işlerde hiçbir blok etiketsiz değildir.
"""
import json
import math
import os
import subprocess

AI = "AI reconstruction"
REAL = "Actual footage"
MAP = "Explanatory map"


def etiket(value):
    if value is True:
        return AI
    if value is None or value is False:
        return None
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > 40:
        raise ValueError("blok label: true, false veya en çok 40 karakterlik metin olmalı")
    return " ".join(value.split())


def hybrid(spec):
    return any("video" in b or "label" in b for b in spec["blocks"])


def dogrula(spec, base):
    """Legacy görsel/harita girdisini değiştirme; karma girdilerde açık kaynak ve etiket iste."""
    if not hybrid(spec):
        return False
    for i, b in enumerate(spec["blocks"], 1):
        if "video" in b:
            if b.get("image") or b.get("map"):
                raise ValueError(f"Blok {i}: video, image/map ile birlikte kullanılamaz")
            path = b["video"]
            if not isinstance(path, str) or not path or not os.path.isfile(os.path.join(base, path)):
                raise ValueError(f"Blok {i}: video dosyası yok")
            start = b.get("video_start", 0)
            end = b.get("video_end")
            for field, value in (("video_start", start), ("video_end", end)):
                if value is None and field == "video_end":
                    continue
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                    raise ValueError(f"Blok {i}: {field} geçersiz")
            if end is not None and end <= start:
                raise ValueError(f"Blok {i}: video_end > video_start olmalı")
            if b.get("video_fit", "contain") not in ("contain", "cover"):
                raise ValueError(f"Blok {i}: video_fit contain veya cover olmalı")
            if etiket(b.get("label")) not in (REAL, AI):
                raise ValueError(f"Blok {i}: video için label 'Actual footage' veya 'AI reconstruction' açıkça yazılmalı")
        else:
            if not b.get("map") and not b.get("image"):
                raise ValueError(f"Blok {i}: image/map/video kaynağı yok")
            # Görsel/harita, video içeren işte kaynak türünü açıkça beyan eder.
            if any("video" in x for x in spec["blocks"]) and not etiket(b.get("label")):
                raise ValueError(f"Blok {i}: karma işte her görsel/harita için label gerekli")
            etiket(b.get("label"))
    return True


def video_kes(src, dst, frames, fps, start=0, end=None, fit="contain", width=1080, height=1920):
    """Yalnız izinli kaynak aralığını kullan; kısa kesitte döngü/donmuş kare üretmek yerine hata ver."""
    if frames < 1:
        raise ValueError("video bloğu boş")
    need = frames / fps
    if end is not None and start + need > end + 1e-7:
        raise ValueError(f"video aralığı kısa: {need:.3f} sn gerekli")
    if fit == "cover":
        layout = f"scale={width}:{height}:force_original_aspect_ratio=increase:force_divisible_by=2,crop={width}:{height}"
    else:
        layout = f"scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=0x05090e"
    # Kareleri CFR'ye getir, kaynak sesi hiç taşıma. Geçici dosya tamamlanmadan hedefe yazılmaz.
    tmp = dst + ".yarim.mp4"
    try:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(start), "-i", src,
                        "-map", "0:v:0", "-an", "-sn", "-dn", "-vf", f"fps={fps},{layout},setsar=1,format=yuv420p",
                        "-frames:v", str(frames), "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], check=True)
        raw = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                                       "-show_entries", "stream=nb_read_frames", "-of", "json", tmp], text=True)
        observed = int(json.loads(raw)["streams"][0]["nb_read_frames"])
        if observed != frames:
            raise ValueError(f"video aralığı kısa/okunamadı: {observed}/{frames} kare")
        os.replace(tmp, dst)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return {"baslangic_sn": start, "bitis_sn": round(start + need, 3), "kare": frames, "yerlesim": fit}
