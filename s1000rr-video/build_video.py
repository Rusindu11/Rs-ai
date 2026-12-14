import os
import subprocess
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FFMPEG = "/usr/local/lib/python3.11/dist-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2"
BASE = "/home/user/Rs-ai/s1000rr-video"
IMG_DIR = "/home/user/Rs-ai/image-search"
BUILD = os.path.join(BASE, "build")
AUDIO = os.path.join(BASE, "audio")
OUT = os.path.join(BASE, "BMW_S1000RR_Review_Sinhala.mp4")

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

os.makedirs(BUILD, exist_ok=True)

def run(cmd):
    print("+", " ".join(cmd[:6]), "...")
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode != 0:
        print(r.stdout[-2000:])
        raise SystemExit(r.returncode)
    return r.stdout

def make_title_card(path, title, subtitle="", footer=""):
    W, H = 1920, 1080
    # dark gradient background
    img = Image.new("RGB", (W, H), (10, 10, 12))
    draw = ImageDraw.Draw(img)
    # subtle red accent lines
    for i in range(0, W, 4):
        alpha = int(20 * (1 - abs(i - W*0.5) / (W*0.5)))
        draw.line([(i, 0), (i, H)], fill=(20+alpha//4, 20, 22))
    # red accent bar
    draw.rectangle([0, 470, W, 474], fill=(200, 30, 30))
    draw.rectangle([0, 640, W, 644], fill=(200, 30, 30))
    # diagonal accent
    for x in range(-200, W+200, 120):
        draw.line([(x, 0), (x+400, H)], fill=(35, 35, 40), width=2)

    font_title = ImageFont.truetype(FONT_BOLD, 118)
    font_sub = ImageFont.truetype(FONT_REG, 52)
    font_footer = ImageFont.truetype(FONT_REG, 36)

    # title shadow
    bbox = draw.textbbox((0,0), title, font=font_title)
    tw = bbox[2]-bbox[0]
    tx = (W - tw)//2
    ty = 500
    draw.text((tx+3, ty+3), title, font=font_title, fill=(0,0,0))
    draw.text((tx, ty), title, font=font_title, fill=(255,255,255))

    if subtitle:
        bbox = draw.textbbox((0,0), subtitle, font=font_sub)
        sw = bbox[2]-bbox[0]
        sx = (W - sw)//2
        sy = 670
        draw.text((sx+2, sy+2), subtitle, font=font_sub, fill=(0,0,0))
        draw.text((sx, sy), subtitle, font=font_sub, fill=(220, 220, 220))

    if footer:
        bbox = draw.textbbox((0,0), footer, font=font_footer)
        fw = bbox[2]-bbox[0]
        fx = (W - fw)//2
        fy = 960
        draw.text((fx, fy), footer, font=font_footer, fill=(160,160,160))

    # small BMW-ish accent blocks
    draw.rectangle([80, 80, 140, 86], fill=(200,30,30))
    draw.rectangle([80, 86, 86, 140], fill=(200,30,30))
    draw.rectangle([W-140, H-86, W-80, H-80], fill=(200,30,30))
    draw.rectangle([W-86, H-140, W-80, H-80], fill=(200,30,30))

    img.save(path, quality=95)
    print("made", path)

def make_end_card(path):
    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), (10, 10, 12))
    draw = ImageDraw.Draw(img)
    for x in range(-200, W+200, 120):
        draw.line([(x, 0), (x+400, H)], fill=(35, 35, 40), width=2)
    draw.rectangle([0, 420, W, 424], fill=(200, 30, 30))
    draw.rectangle([0, 700, W, 704], fill=(200, 30, 30))

    font_title = ImageFont.truetype(FONT_BOLD, 100)
    font_sub = ImageFont.truetype(FONT_REG, 50)
    font_small = ImageFont.truetype(FONT_REG, 40)

    title = "Ride Safe"
    bbox = draw.textbbox((0,0), title, font=font_title)
    tw = bbox[2]-bbox[0]
    draw.text(((W-tw)//2+3, 453), title, font=font_title, fill=(0,0,0))
    draw.text(((W-tw)//2, 450), title, font=font_title, fill=(255,255,255))

    sub = "Like  •  Comment  •  Subscribe"
    bbox = draw.textbbox((0,0), sub, font=font_sub)
    sw = bbox[2]-bbox[0]
    draw.text(((W-sw)//2, 590), sub, font=font_sub, fill=(230,230,230))

    small = "BMW S 1000 RR | Superbike Review"
    bbox = draw.textbbox((0,0), small, font=font_small)
    sw = bbox[2]-bbox[0]
    draw.text(((W-sw)//2, 760), small, font=font_small, fill=(160,160,160))

    draw.rectangle([80, 80, 140, 86], fill=(200,30,30))
    draw.rectangle([80, 86, 86, 140], fill=(200,30,30))
    draw.rectangle([W-140, H-86, W-80, H-80], fill=(200,30,30))
    draw.rectangle([W-86, H-140, W-80, H-80], fill=(200,30,30))

    img.save(path, quality=95)
    print("made", path)

def make_section_card(path, heading, sub=""):
    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), (12, 12, 14))
    draw = ImageDraw.Draw(img)
    for x in range(-200, W+200, 140):
        draw.line([(x, 0), (x+500, H)], fill=(28, 28, 32), width=2)
    # red block left
    draw.rectangle([0, 0, 18, H], fill=(200, 30, 30))
    font_title = ImageFont.truetype(FONT_BOLD, 96)
    font_sub = ImageFont.truetype(FONT_REG, 44)
    bbox = draw.textbbox((0,0), heading, font=font_title)
    tw = bbox[2]-bbox[0]
    tx = (W-tw)//2
    ty = 460
    draw.text((tx+3, ty+3), heading, font=font_title, fill=(0,0,0))
    draw.text((tx, ty), heading, font=font_title, fill=(255,255,255))
    draw.rectangle([(W-tw)//2, 590, (W+tw)//2, 595], fill=(200,30,30))
    if sub:
        bbox = draw.textbbox((0,0), sub, font=font_sub)
        sw = bbox[2]-bbox[0]
        draw.text(((W-sw)//2, 630), sub, font=font_sub, fill=(200,200,200))
    img.save(path, quality=95)
    print("made", path)

def prepare_image(src, dst, target=(1920,1080)):
    # cover crop to target
    img = Image.open(src).convert("RGB")
    tw, th = target
    # scale to cover
    scale = max(tw / img.size[0], th / img.size[1])
    nw, nh = int(img.size[0]*scale), int(img.size[1]*scale)
    img = img.resize((nw, nh), Image.LANCZOS)
    left = (nw - tw)//2
    top = (nh - th)//2
    img = img.crop((left, top, left+tw, top+th))
    img.save(dst, quality=95)
    return dst

def make_segment(image_path, duration, out_path, label=None, zoom_dir="in", fade_in=0.4, fade_out=0.4):
    """
    Create a silent video segment from a still image with Ken Burns effect.
    zoom_dir: 'in' or 'out'
    """
    # Pre-scale image to larger size for zoom headroom
    # We'll do it via ffmpeg filters.
    total_frames = int(math.ceil(duration * 30))
    if zoom_dir == "in":
        z_expr = "min(zoom+0.0008,1.18)"
    else:
        # zoom out: start at 1.18 and decrease
        z_expr = "if(eq(on,1),1.18,max(1.0,zoom-0.0008))"

    vf_parts = [
        "scale=2880:1620:force_original_aspect_ratio=increase",
        "crop=2880:1620",
        f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30"
    ]

    # dark gradient at bottom for text readability + label
    if label:
        # draw a semi-transparent box and text
        # escape colons and special chars for ffmpeg drawtext
        safe = label.replace(":", "\\:").replace("'", "\\'")
        vf_parts.append(
            "drawbox=x=0:y=ih-130:w=iw:h=130:color=black@0.45:t=fill"
        )
        vf_parts.append(
            f"drawtext=fontfile={FONT_BOLD}:text='{safe}':fontcolor=white:fontsize=48:x=80:y=h-90:shadowcolor=black@0.8:shadowx=2:shadowy=2"
        )
        # small red accent line
        vf_parts.append(
            "drawbox=x=80:y=ih-38:w=120:h=4:color=0xC81E1E@1:t=fill"
        )

    # fades
    if fade_in > 0:
        vf_parts.append(f"fade=t=in:st=0:d={fade_in}")
    if fade_out > 0:
        st = max(0, duration - fade_out)
        vf_parts.append(f"fade=t=out:st={st:.3f}:d={fade_out}")

    vf_parts.append("format=yuv420p")
    vf = ",".join(vf_parts)

    cmd = [
        FFMPEG, "-y",
        "-loop", "1", "-i", image_path,
        "-vf", vf,
        "-t", f"{duration:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-an",
        out_path
    ]
    run(cmd)
    return out_path

def mux_audio(video_path, audio_path, out_path, duration):
    cmd = [
        FFMPEG, "-y",
        "-i", video_path,
        "-i", audio_path,
        "-t", f"{duration:.3f}",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-af", f"afade=t=in:st=0:d=0.2,afade=t=out:st={max(0,duration-0.3):.3f}:d=0.3",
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
    cmd = [
        FFMPEG, "-y",
        "-f", "concat", "-safe", "0", "-i", list_path,
        "-c", "copy",
        "-movflags", "+faststart",
        out_path
    ]
    run(cmd)
    return out_path

# ---- Assets ----
title_card = os.path.join(BUILD, "title_card.jpg")
end_card = os.path.join(BUILD, "end_card.jpg")
make_title_card(title_card, "BMW S 1000 RR", "Superbike Review", "Design  |  Engine  |  Features  |  Ownership")
make_end_card(end_card)

# Source images
img_hero = os.path.join(IMG_DIR, "bmw-s1000rr-2023-black-detail-headlight--2.jpg")   # 1920x1080
img_studio_big = os.path.join(IMG_DIR, "bmw-s-1000-rr-superbike-studio-photo-2.jpg")  # 2657x1771
img_action = os.path.join(IMG_DIR, "bmw-s-1000-rr-motorcycle-riding-action-f-2.jpg")  # 1693x1270
img_action2 = os.path.join(IMG_DIR, "bmw-s-1000-rr-motorcycle-riding-action-f-1.jpg") # 720x441
img_studio = os.path.join(IMG_DIR, "bmw-s-1000-rr-superbike-studio-photo-1.jpg")     # 960x639
img_side = os.path.join(IMG_DIR, "bmw-s1000rr-2023-black-detail-headlight--3.jpg")    # 954x1200 portrait
img_front = os.path.join(IMG_DIR, "bmw-s1000rr-2023-black-detail-headlight--4.jpg")   # 1080x723

# ---- Sections ----
# Each section: (name, audio_file, duration, [(image, seg_dur, label, zoom_dir), ...])
# Durations must sum to audio duration
sections = [
    ("01_hook", os.path.join(AUDIO, "01_hook.mp3"), 15.28, [
        (title_card, 3.0, None, "in"),
        (img_hero, 12.28, "BMW S 1000 RR  |  Superbike Review", "in"),
    ]),
    ("02_intro", os.path.join(AUDIO, "02_intro.mp3"), 19.52, [
        (img_studio_big, 10.0, "Design & Overview", "in"),
        (img_front, 9.52, "Race-Inspired Design", "out"),
    ]),
    ("03_engine", os.path.join(AUDIO, "03_engine.mp3"), 22.92, [
        (img_action, 11.5, "999cc Inline-Four Engine", "in"),
        (img_side, 11.42, "Performance (Specs Vary by Year)", "out"),
    ]),
    ("04_features", os.path.join(AUDIO, "04_features.mp3"), 19.40, [
        (img_hero, 10.0, "Electronics & Rider Aids", "out"),
        (img_front, 9.40, "Check the Exact Version", "in"),
    ]),
    ("05_ride", os.path.join(AUDIO, "05_ride.mp3"), 20.60, [
        (img_action, 10.3, "Ride & Ownership Feel", "in"),
        (img_studio_big, 10.3, "Comfort • Handling • Braking", "out"),
    ]),
    ("06_pros", os.path.join(AUDIO, "06_pros.mp3"), 22.88, [
        (img_studio_big, 11.5, "Before You Buy", "out"),
        (img_side, 11.38, "Maintenance • Parts • Insurance", "in"),
    ]),
    ("07_outro", os.path.join(AUDIO, "07_outro.mp3"), 24.20, [
        (img_hero, 12.0, "BMW S 1000 RR", "in"),
        (end_card, 12.20, None, "in"),
    ]),
]

final_segments = []
for name, audio, dur, parts in sections:
    # build part videos
    part_videos = []
    for i, (img, seg_dur, label, zoom_dir) in enumerate(parts):
        part_path = os.path.join(BUILD, f"{name}_part{i}.mp4")
        # fade in only on first part of section, fade out only on last? 
        # actually fade on each part gives a nice dip; keep it subtle
        fade_in = 0.5 if i == 0 else 0.3
        fade_out = 0.5 if i == len(parts)-1 else 0.3
        make_segment(img, seg_dur, part_path, label=label, zoom_dir=zoom_dir, fade_in=fade_in, fade_out=fade_out)
        part_videos.append(part_path)

    # concat parts (all same codec/params)
    if len(part_videos) == 1:
        seg_video = part_videos[0]
    else:
        seg_video = os.path.join(BUILD, f"{name}_video.mp4")
        concat_segments(part_videos, seg_video)

    # mux audio
    seg_final = os.path.join(BUILD, f"{name}_final.mp4")
    mux_audio(seg_video, audio, seg_final, dur)
    final_segments.append(seg_final)
    print(f"=== section {name} done ===")

# Final concat
concat_segments(final_segments, OUT)
print("DONE:", OUT)
