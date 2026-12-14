import os, subprocess, math
from PIL import Image, ImageDraw, ImageFont

FFMPEG = "/usr/local/lib/python3.11/dist-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2"
BASE = "/home/user/Rs-ai/s1000rr-video"
GEN = os.path.join(BASE, "generated_images")
BUILD = os.path.join(BASE, "build_tiktok")
AUDIO = os.path.join(BASE, "audio_tiktok")
OUT = os.path.join(BASE, "BMW_S1000RR_TikTok_60s.mp4")

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

os.makedirs(BUILD, exist_ok=True)

W,H = 1080, 1920  # 9:16

def run(cmd):
    print("+", " ".join(cmd[:8]), "...")
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode != 0:
        print(r.stdout[-3000:])
        raise SystemExit(r.returncode)
    return r.stdout

def make_title_card(path):
    img = Image.new("RGB", (W,H), (10,10,12))
    draw = ImageDraw.Draw(img)
    # diagonal lines
    for x in range(-600, W+600, 90):
        draw.line([(x,0),(x+600,H)], fill=(28,28,32), width=2)
    # red bars
    draw.rectangle([0, 760, W, 766], fill=(200,30,30))
    draw.rectangle([0, 1160, W, 1166], fill=(200,30,30))
    # corner accents
    draw.rectangle([60, 60, 140, 66], fill=(200,30,30))
    draw.rectangle([60, 60, 66, 140], fill=(200,30,30))
    draw.rectangle([W-140, H-66, W-60, H-60], fill=(200,30,30))
    draw.rectangle([W-66, H-140, W-60, H-60], fill=(200,30,30))

    font_tag = ImageFont.truetype(FONT_BOLD, 36)
    font_title = ImageFont.truetype(FONT_BOLD, 120)
    font_sub = ImageFont.truetype(FONT_REG, 52)
    font_specs = ImageFont.truetype(FONT_BOLD, 40)

    tag = "FULL REVIEW"
    bb = draw.textbbox((0,0), tag, font=font_tag)
    tw = bb[2]-bb[0]; th = bb[3]-bb[1]
    tx = (W-tw)//2
    draw.rectangle([tx-28, 640-16, tx+tw+28, 640+th+20], fill=(200,30,30))
    draw.text((tx, 640), tag, font=font_tag, fill=(255,255,255))

    t1 = "BMW"
    t2 = "S 1000 RR"
    for t, y, f in [(t1, 820, font_title), (t2, 960, font_title)]:
        bb = draw.textbbox((0,0), t, font=f)
        tw = bb[2]-bb[0]
        draw.text(((W-tw)//2+3, y+3), t, font=f, fill=(0,0,0))
        draw.text(((W-tw)//2, y), t, font=f, fill=(255,255,255))

    sub = "Superbike Review | Sinhala"
    bb = draw.textbbox((0,0), sub, font=font_sub)
    tw = bb[2]-bb[0]
    draw.text(((W-tw)//2, 1210), sub, font=font_sub, fill=(220,220,220))

    specs = "999cc  •  205 HP  •  303 km/h"
    bb = draw.textbbox((0,0), specs, font=font_specs)
    tw = bb[2]-bb[0]
    draw.text(((W-tw)//2, 1320), specs, font=font_specs, fill=(255,210,60))

    img.save(path, quality=95)
    print("made", path)

def make_end_card(path):
    img = Image.new("RGB", (W,H), (10,10,12))
    draw = ImageDraw.Draw(img)
    for x in range(-600, W+600, 90):
        draw.line([(x,0),(x+600,H)], fill=(28,28,32), width=2)
    draw.rectangle([0, 760, W, 766], fill=(200,30,30))
    draw.rectangle([0, 1180, W, 1186], fill=(200,30,30))
    draw.rectangle([60, 60, 140, 66], fill=(200,30,30))
    draw.rectangle([60, 60, 66, 140], fill=(200,30,30))
    draw.rectangle([W-140, H-66, W-60, H-60], fill=(200,30,30))
    draw.rectangle([W-66, H-140, W-60, H-60], fill=(200,30,30))

    font_title = ImageFont.truetype(FONT_BOLD, 110)
    font_cta = ImageFont.truetype(FONT_BOLD, 52)
    font_sub = ImageFont.truetype(FONT_REG, 42)

    for text, font, color, y in [
        ("RIDE SAFE", font_title, (255,255,255), 830),
        ("Like  •  Comment  •  Subscribe", font_cta, (220,40,40), 1020),
        ("BMW S 1000 RR", font_sub, (180,180,180), 1240),
    ]:
        bb = draw.textbbox((0,0), text, font=font)
        tw = bb[2]-bb[0]
        draw.text(((W-tw)//2+2, y+2), text, font=font, fill=(0,0,0))
        draw.text(((W-tw)//2, y), text, font=font, fill=color)

    img.save(path, quality=95)
    print("made", path)

def make_segment(image_path, duration, out_path, label=None, sublabel=None, zoom_dir="in", fade_in=0.3, fade_out=0.3):
    # blurred background fill + foreground fit for vertical 9:16
    if zoom_dir == "in":
        z_expr = "min(zoom+0.0010,1.18)"
    else:
        z_expr = "if(eq(on,1),1.18,max(1.0,zoom-0.0010))"

    # Build filter complex for blurred-bg + fg
    # bg: scale to cover 1080x1920, crop, blur, darken
    # fg: scale to fit width 1080, keep aspect
    # then overlay fg centered
    filter_complex = (
        f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        f"boxblur=20:2,eq=brightness=-0.25:saturation=0.8[bg];"
        f"[0:v]scale=1080:-2:force_original_aspect_ratio=decrease[fg];"
        f"[bg][fg]overlay=(W-w)/2:(H-h)/2:format=auto,"
        f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30"
    )

    # text overlays (applied after zoompan via a second filter pass is tricky; instead include in chain)
    # We'll append drawtext/box to the filter_complex output
    tail = []
    if label:
        safe = label.replace(":", "\\:").replace("'", "\\'").replace("%", "\\%")
        tail.append("drawbox=x=0:y=ih-420:w=iw:h=260:color=black@0.45:t=fill")
        tail.append(f"drawtext=fontfile={FONT_BOLD}:text='{safe}':fontcolor=white:fontsize=56:x=(w-text_w)/2:y=h-360:shadowcolor=black@0.8:shadowx=2:shadowy=2")
        tail.append("drawbox=x=(iw-160)/2:y=ih-280:w=160:h=6:color=0xC81E1E@1:t=fill")
    if sublabel:
        safe2 = sublabel.replace(":", "\\:").replace("'", "\\'").replace("%", "\\%")
        tail.append(f"drawtext=fontfile={FONT_REG}:text='{safe2}':fontcolor=0xFFE04A:fontsize=40:x=(w-text_w)/2:y=h-240:shadowcolor=black@0.8:shadowx=2:shadowy=2")
    # brand tag top
    tail.append("drawbox=x=(iw-360)/2:y=120:w=360:h=64:color=black@0.35:t=fill")
    tail.append(f"drawtext=fontfile={FONT_BOLD}:text='BMW S 1000 RR':fontcolor=white:fontsize=34:x=(w-text_w)/2:y=136:shadowcolor=black@0.6:shadowx=1:shadowy=1")

    if fade_in > 0:
        tail.append(f"fade=t=in:st=0:d={fade_in}")
    if fade_out > 0:
        st = max(0, duration - fade_out)
        tail.append(f"fade=t=out:st={st:.3f}:d={fade_out}")
    tail.append("format=yuv420p")

    filter_complex = filter_complex + "," + ",".join(tail) + "[vout]"

    cmd = [
        FFMPEG, "-y",
        "-loop", "1", "-i", image_path,
        "-filter_complex", filter_complex,
        "-map", "[vout]",
        "-t", f"{duration:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
        "-an",
        out_path
    ]
    run(cmd)
    return out_path

def mux_audio(video_path, audio_path, out_path, duration, atempo=1.1):
    # speed up audio slightly to fit ~60s
    af = f"atempo={atempo},afade=t=in:st=0:d=0.2,afade=t=out:st={max(0,duration-0.3):.3f}:d=0.3"
    cmd = [
        FFMPEG, "-y",
        "-i", video_path,
        "-i", audio_path,
        "-t", f"{duration:.3f}",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-af", af,
        "-movflags", "+faststart",
        out_path
    ]
    run(cmd)
    return out_path

def concat_segments(segment_paths, out_path):
    list_path = os.path.join(BUILD, "concat.txt")
    with open(list_path, "w") as f:
        for p in segment_paths:
            f.write(f"file '{p}'\n")
    cmd = [FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", list_path, "-c", "copy", "-movflags", "+faststart", out_path]
    run(cmd)
    return out_path

title_card = os.path.join(BUILD, "title_card.jpg")
end_card = os.path.join(BUILD, "end_card.jpg")
make_title_card(title_card)
make_end_card(end_card)

hero = os.path.join(GEN, "hero_track.jpg")
design_front = os.path.join(GEN, "design_front.jpg")
engine_action = os.path.join(GEN, "engine_action.jpg")
detail_front = os.path.join(GEN, "detail_front.jpg")
side_profile = os.path.join(GEN, "side_profile.jpg")
riding_action = os.path.join(GEN, "riding_action.jpg")
rear_detail = os.path.join(GEN, "rear_detail.jpg")

ATEMPO = 1.1
# Original durations: 26.00, 21.32, 18.92
# Adjusted = original / ATEMPO
D1 = 26.00 / ATEMPO  # 23.636
D2 = 21.32 / ATEMPO  # 19.382
D3 = 18.92 / ATEMPO  # 17.200

sections = [
    ("01", os.path.join(AUDIO, "01_hook.mp3"), D1, [
        (title_card, 2.5, None, None, "in"),
        (design_front, 8.5, "Track DNA Design", "Sharp Fairing • M Winglets • LED", "in"),
        (engine_action, D1 - 11.0, "999cc ShiftCam Power", "205 HP • 113 Nm • 303 km/h", "out"),
    ]),
    ("02", os.path.join(AUDIO, "02_features.mp3"), D2, [
        (detail_front, 9.7, "Race-Level Electronics", "DTC • ABS Pro • Quickshifter • TFT", "in"),
        (side_profile, D2 - 9.7, "Fully Adjustable Chassis", "Cornering Confidence • Firm Ride", "out"),
    ]),
    ("03", os.path.join(AUDIO, "03_verdict.mp3"), D3, [
        (riding_action, 8.6, "Pros & Cons", "Brutal Performance vs Cost", "in"),
        (end_card, D3 - 8.6, None, None, "in"),
    ]),
]

final_segments = []
for name, audio, dur, parts in sections:
    part_videos = []
    for i, (img, seg_dur, label, sublabel, zoom_dir) in enumerate(parts):
        part_path = os.path.join(BUILD, f"{name}_part{i}.mp4")
        fade_in = 0.4 if i == 0 else 0.25
        fade_out = 0.4 if i == len(parts)-1 else 0.25
        make_segment(img, seg_dur, part_path, label=label, sublabel=sublabel, zoom_dir=zoom_dir, fade_in=fade_in, fade_out=fade_out)
        part_videos.append(part_path)
    if len(part_videos) == 1:
        seg_video = part_videos[0]
    else:
        seg_video = os.path.join(BUILD, f"{name}_video.mp4")
        concat_segments(part_videos, seg_video)
    seg_final = os.path.join(BUILD, f"{name}_final.mp4")
    mux_audio(seg_video, audio, seg_final, dur, atempo=ATEMPO)
    final_segments.append(seg_final)
    print(f"=== section {name} done ===")

concat_segments(final_segments, OUT)
print("DONE:", OUT)
