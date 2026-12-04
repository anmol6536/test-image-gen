"""imagegen: generate images with FLUX.3 Image Klein, save them as ./out/<uuid>.<ext>, upload them to S3.

stdout gets only the written image path(s), one per line; logs go to stderr, so
`f=$(imagegen --prompt "$(cat p.txt)")` works in scripts.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = PROJECT_DIR / "imagegen.env"
FORMATS = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG", ".webp": "WEBP"}


def log(msg: str) -> None:
    print(f"[imagegen] {msg}", file=sys.stderr, flush=True)


def load_config() -> dict[str, str]:
    """KEY=VALUE lines from imagegen.env; environment variables win."""
    cfg: dict[str, str] = {}
    if CONFIG_FILE.exists():
        for line in CONFIG_FILE.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip().strip('"').strip("'")
    for k in list(cfg) + ["IMAGEGEN_S3_URI", "IMAGEGEN_MODEL", "IMAGEGEN_OUT_DIR"]:
        if k in os.environ:
            cfg[k] = os.environ[k]
    return cfg


@dataclass
class Job:
    prompt: str
    width: int
    height: int
    source: str | None  # "prompt.md#01 Hero: ..." for batch jobs
    boxes: list | None = None  # layout boxes for this job (overrides --boxes)


def parse_boxes(text: str, where: str = "--boxes") -> list:
    """Layout boxes as JSON: [{"id": "woman_1", "bbox": [y_min, x_min, y_max, x_max], "desc": "..."}], 0-1 coords."""
    try:
        boxes = json.loads(text)
    except json.JSONDecodeError as e:
        sys.exit(f"imagegen: {where}: boxes are not valid JSON ({e})")
    if not isinstance(boxes, list) or not all(isinstance(b, dict) and len(b.get("bbox") or []) == 4 for b in boxes):
        sys.exit(f"imagegen: {where}: boxes must be a list of objects with a 4-number bbox [y_min, x_min, y_max, x_max]")
    return boxes


def parse_prompts_md(path: Path, width: int, height: int) -> list[Job]:
    """Each '## title' section is one job: its non-empty lines (minus a 'size: WxH' line) form the prompt."""
    jobs, title, lines = [], None, []

    def flush():
        if title is None:
            return
        w, h, body, boxes = width, height, [], None
        for line in lines:
            m = re.fullmatch(r"\s*size:\s*(\d+)\s*[xX]\s*(\d+)\s*", line)
            b = re.fullmatch(r"\s*boxes:\s*(\[.*\])\s*", line)
            if m:
                w, h = int(m[1]), int(m[2])
            elif b:
                boxes = parse_boxes(b[1], f"{path.name}#{title}")
            elif line.strip():
                body.append(line.strip())
        if body:
            jobs.append(Job(" ".join(body), w, h, f"{path.name}#{title}", boxes))

    for line in path.read_text().splitlines():
        if line.startswith("## "):
            flush()
            title, lines = line[3:].strip(), []
        elif title is not None:
            lines.append(line)
    flush()
    return jobs


def parse_args(cfg: dict[str, str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="imagegen",
        description="Generate images with FLUX.3 Image Klein. Saves <uuid>.<ext> (+ <uuid>.json metadata) and uploads to S3.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--prompt", help='Prompt text, e.g. --prompt "$(cat prompt.txt)"')
    src.add_argument("--prompt-file", type=Path, help="Read the prompt from this file")
    src.add_argument("--prompts-md", type=Path,
                     help="Batch: one image per '## ' section of this markdown file (optional 'size: WxH' line); "
                          "the model loads once, and the file itself is uploaded to S3 too")
    p.add_argument(
        "--out",
        help="Output file (its extension sets the format) or directory. Default: <out dir>/<uuid>.<format>",
    )
    p.add_argument("--format", default="png", choices=["png", "jpg", "webp"], help="Used when --out has no extension")
    p.add_argument("--width", type=int, default=1024)
    p.add_argument("--height", type=int, default=1024)
    p.add_argument("--steps", type=int, default=None, help="Denoising steps (default: 16 distilled, 50 base model)")
    p.add_argument("--guidance", type=float, default=None, help="CFG scale; base model only (default 3.5 there)")
    p.add_argument("--seed", type=int, default=None, help="Random if omitted; always recorded in the .json")
    p.add_argument("--num-images", "-n", type=int, default=1, help="Images to generate; each gets its own uuid")
    p.add_argument("--image", action="append", default=[], metavar="PATH_OR_URL",
                   help="Reference image for editing; repeat up to 10 times")
    p.add_argument("--boxes", metavar="JSON",
                   help="Layout boxes as JSON, 0-1 coords [y_min, x_min, y_max, x_max], e.g. "
                        '[{"id":"woman_1","bbox":[0.25,0.25,1,0.75],"desc":"her head and shoulders"}]. '
                        "Needs the upsampler. A prompts-md section's own 'boxes:' line wins")
    p.add_argument("--no-upsample", action="store_true",
                   help="Skip the 9B prompt upsampler and encode the prompt as written (faster, less VRAM)")
    p.add_argument("--offload", action=argparse.BooleanOptionalAction, default=None,
                   help="Auto CPU offload. Default: on when the upsampler is used (all models don't fit in 46 GB)")
    p.add_argument("--model", default=cfg.get("IMAGEGEN_MODEL", "black-forest-labs/flux-3-image-klein"))
    p.add_argument("--quality", type=int, default=95, help="JPEG/WebP quality")
    p.add_argument("--no-meta", action="store_true", help="Don't write the <uuid>.json sidecar")
    p.add_argument("--no-sync", action="store_true", help="Don't upload to S3")
    p.add_argument("--s3-uri", default=cfg.get("IMAGEGEN_S3_URI", ""), help="Upload destination prefix")
    args = p.parse_args()

    if args.prompt_file:
        args.prompt = args.prompt_file.read_text()
    if args.prompts_md:
        args.jobs = parse_prompts_md(args.prompts_md, args.width, args.height)
        if not args.jobs:
            p.error(f"no '## ' sections with a prompt in {args.prompts_md}")
    else:
        args.prompt = args.prompt.strip()
        if not args.prompt:
            p.error("prompt is empty")
        args.jobs = [Job(args.prompt, args.width, args.height, None)]
    default_boxes = parse_boxes(args.boxes) if args.boxes else None
    for j in args.jobs:
        if j.boxes is None:
            j.boxes = default_boxes
    if args.no_upsample and any(j.boxes for j in args.jobs):
        p.error("layout boxes are applied by the prompt upsampler; drop --no-upsample to use them")
    args.jobs = [j for j in args.jobs for _ in range(args.num_images)]
    if len(args.image) > 10:
        p.error("at most 10 --image references")
    bad = [j.source or "--width/--height" for j in args.jobs if j.width % 16 or j.height % 16]
    if bad:
        p.error(f"width and height must be multiples of 16: {', '.join(dict.fromkeys(bad))}")
    if args.num_images < 1:
        p.error("--num-images must be >= 1")
    if args.offload is None:
        args.offload = not args.no_upsample
    return args


def output_paths(args: argparse.Namespace, cfg: dict[str, str]) -> list[Path]:
    """One path per job. A file --out is only valid for a single image."""
    n = len(args.jobs)
    default_dir = out_root(cfg)
    out = args.out
    if out is None:
        return [default_dir / f"{uuid.uuid4()}.{args.format}" for _ in range(n)]
    path = Path(out)
    if out.endswith("/") or path.is_dir() or not path.suffix:
        return [path / f"{uuid.uuid4()}.{args.format}" for _ in range(n)]
    if path.suffix.lower() not in FORMATS:
        sys.exit(f"imagegen: unsupported extension {path.suffix!r}; use one of {', '.join(FORMATS)}")
    if n > 1:
        sys.exit("imagegen: --out names a single file; give a directory to generate several images")
    return [path]


def load_pipeline(args: argparse.Namespace):
    import torch
    from diffusers import ComponentsManager, ModularPipeline

    t0 = time.time()
    manager = ComponentsManager() if args.offload else None
    pipe = ModularPipeline.from_pretrained(args.model, components_manager=manager)
    if args.no_upsample:
        blocks = pipe.blocks
        blocks.sub_blocks.pop("prompt_upsampler")
        pipe = blocks.init_pipeline(args.model, components_manager=manager)
    pipe.load_components(dtype={"vae": torch.float32, "default": torch.bfloat16})
    # diffusers only logs a warning when a component fails to load; fail now instead of mid-generation.
    missing = [s.name for s in pipe.blocks.expected_components
               if s.default_creation_method == "from_pretrained" and getattr(pipe, s.name, None) is None]
    if missing:
        sys.exit(f"imagegen: failed to load model component(s): {', '.join(missing)} (see the log above)")
    if manager is not None:
        manager.enable_auto_cpu_offload(device="cuda")
    else:
        pipe.to("cuda")
    if args.guidance is not None and hasattr(pipe, "guider") and pipe.guider is not None:
        pipe.guider = pipe.guider.new(guidance_scale=args.guidance)
    log(f"loaded {args.model} in {time.time() - t0:.1f}s (upsampler={'off' if args.no_upsample else 'on'}, "
        f"offload={'on' if args.offload else 'off'})")
    return pipe


def out_root(cfg: dict[str, str]) -> Path:
    return Path(cfg.get("IMAGEGEN_OUT_DIR", PROJECT_DIR / "out"))


def s3_upload(files: list[Path], s3_uri: str, root: Path) -> bool:
    """Upload each file to s3_uri, keeping its path relative to the out dir (out/a/b.png -> <s3_uri>/a/b.png)."""
    ok = True
    for f in files:
        try:
            key = f.resolve().relative_to(root.resolve()).as_posix()
        except ValueError:  # outside the out dir: upload flat
            key = f.name
        dest = s3_uri.rstrip("/") + "/" + key
        r = subprocess.run(["aws", "s3", "cp", "--only-show-errors", str(f), dest],
                           capture_output=True, text=True)
        if r.returncode == 0:
            log(f"uploaded {dest}")
        else:
            ok = False
            log(f"S3 upload FAILED for {f.name}: {r.stderr.strip()}")
    return ok


def main() -> None:
    cfg = load_config()
    args = parse_args(cfg)
    paths = output_paths(args, cfg)
    for p in paths:
        p.parent.mkdir(parents=True, exist_ok=True)

    import torch
    from diffusers.utils import load_image

    pipe = load_pipeline(args)
    refs = [load_image(i) for i in args.image]
    sync_failed = False
    sync = not args.no_sync and bool(args.s3_uri)
    if not args.no_sync and not args.s3_uri:
        log("no IMAGEGEN_S3_URI set (imagegen.env); skipping upload")
    root = out_root(cfg)
    if args.prompts_md:
        # keep the prompts with their images: copy the file into the (single) output folder, then upload it
        prompts_copy = args.prompts_md
        dirs = {p.parent.resolve() for p in paths}
        if len(dirs) == 1 and args.prompts_md.resolve().parent not in dirs:
            prompts_copy = dirs.pop() / args.prompts_md.name
            shutil.copy2(args.prompts_md, prompts_copy)
            log(f"copied {args.prompts_md} -> {prompts_copy}")
        if sync and not s3_upload([prompts_copy], args.s3_uri, root):
            sync_failed = True

    for i, (job, path) in enumerate(zip(args.jobs, paths)):
        if len(paths) > 1:
            log(f"[{i + 1}/{len(paths)}] {job.source or job.prompt[:60]}")
        seed = args.seed + i if args.seed is not None else random.randint(0, 2**32 - 1)
        call = dict(prompt=job.prompt, height=job.height, width=job.width,
                    generator=torch.Generator().manual_seed(seed))
        if args.steps is not None:
            call["num_inference_steps"] = args.steps
        if refs:
            call["image"] = refs if len(refs) > 1 else refs[0]
        if job.boxes:
            call["boxes"] = job.boxes

        t0 = time.time()
        result = pipe(**call, output=["images", "prompt"])
        elapsed = time.time() - t0
        image = result["images"][0]

        fmt = FORMATS[path.suffix.lower()]
        save_kw = {"quality": args.quality} if fmt in ("JPEG", "WEBP") else {}
        if fmt == "JPEG":
            image = image.convert("RGB")
        image.save(path, fmt, **save_kw)
        log(f"wrote {path} ({image.width}x{image.height}, seed {seed}, {elapsed:.1f}s)")
        written = [path]

        if not args.no_meta:
            meta = {
                "id": path.stem,
                "file": path.name,
                "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "model": args.model,
                "source": job.source,
                "prompt": job.prompt,
                "upsampled_prompt": None if args.no_upsample else result.get("prompt"),
                "seed": seed,
                "width": image.width,
                "height": image.height,
                "steps": args.steps,
                "guidance": args.guidance,
                "reference_images": args.image,
                "boxes": job.boxes,
                "seconds": round(elapsed, 2),
            }
            meta_path = path.with_suffix(".json")
            meta_path.write_text(json.dumps(meta, indent=2) + "\n")
            written.append(meta_path)

        if sync and not s3_upload(written, args.s3_uri, root):
            sync_failed = True

        print(path, flush=True)

    if sync_failed:
        log("images are saved locally; run `imagegen-sync` once S3 access works")
        sys.exit(3)


if __name__ == "__main__":
    main()
