# test-imagegen

FLUX.3 Image Klein on the L40S. Every image lands in `./out/<uuid>.<ext>` with a `<uuid>.json` sidecar
(prompt, upsampled prompt, seed, size, timing) and is uploaded to `IMAGEGEN_S3_URI` (see `imagegen.env`).

```bash
imagegen --prompt "$(cat prompts/fox.txt)"                    # -> out/<uuid>.png, uploaded to S3
imagegen --prompt-file prompts/fox.txt -n 4 --format jpg      # 4 images, 4 uuids
imagegen --prompt "..." --out ./out/$(uuidgen).webp --seed 42  # explicit file name
imagegen --prompt "put a red bandana on the dog" --image dog.png   # editing, up to 10 --image
imagegen --prompt "..." --boxes '[{"id":"woman_1","bbox":[0.25,0.25,1,0.75],"desc":"her head and shoulders"}]'  # layout boxes, 0-1 [y_min,x_min,y_max,x_max]
imagegen --prompt "..." --no-upsample                         # skip the 9B prompt upsampler (faster)
imagegen --prompt "..." --no-sync                             # local only
imagegen --prompts-md prompt.md                               # batch: one image per "## " section, model loads once
imagegen-sync                                                 # push all of ./out to S3 (--pull, --dryrun)
```

Subfolders are kept in S3 (`--out out/prompt-2/` → `<s3>/prompt-2/<uuid>.png`); a `--prompts-md` file is
copied into its output folder and uploaded with the images.

stdout prints only the written image path(s), so `f=$(imagegen --prompt "...")` works.
Exit code 3 means the images were saved but the S3 upload failed.

## Setup (fresh machine)

```bash
sudo apt-get install -y python3.12-venv
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/pip install -e .
ln -sf "$PWD/.venv/bin/imagegen" ~/.local/bin/imagegen && ln -sf "$PWD/bin/imagegen-sync" ~/.local/bin/imagegen-sync
.venv/bin/hf auth login      # after accepting the licenses of flux-3-image-klein and flux-3-image-klein-pup
.venv/bin/hf download black-forest-labs/flux-3-image-klein --include "transformer/*" --include "text_encoder/*" --include "vae/*" --include "*.json"
.venv/bin/hf download black-forest-labs/flux-3-image-klein-pup
```
(`--include`/`--exclude` take one pattern each: repeat the flag. Weights: ~38 GB in `~/.cache/huggingface`.)
AWS credentials must be able to write to the bucket in `imagegen.env`.

Memory: transformer (6B) + text encoder (4B) + prompt upsampler (9B) don't all fit in 46 GB, so with the
upsampler on, `--offload` (auto CPU offload) is on by default. `--no-upsample` runs fully on the GPU.
