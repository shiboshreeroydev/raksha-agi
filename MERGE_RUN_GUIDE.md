# Merge Rescue Guide — Raksha-AGI v1.0 (checkpoint-1400 → GGUF)
**Developed by Shiboshree Roy**

Training Version 1 timed out at Kaggle's 12-hour limit at step 1400/1452
(epoch 1.926/2, loss 0.0415, eval_loss 0.0427). The checkpoint-1400 LoRA
adapter survived in that notebook's Output, so **no retraining is needed** —
this merge-only notebook turns it into the GGUF. Expected runtime ~1 hour.

> **v2 disk fix (2026-12-19):** merge rescue v1 failed with *disk full*
> (Errno 28) writing the f16 GGUF, after smoke tests all passed and merge
> completed. v2 purges the HF base-model cache before saving the merged
> model, writes no adapter copy, skips smoke tests by default
> (`RUN_SMOKE=False`, already passed in v1), builds llama-quantize early
> and slims llama.cpp, deletes the merged model before quantizing, and
> picks the intermediate GGUF (f16 on /tmp or working, else q8_0) by
> free space. Disk usage is printed before/after every big step.
>
> **v3 reorder fix (2026-12-19):** v2 failed at merge import —
> llama.cpp requirements installed *before* merge broke transformers
> (`layer_type_validation` ImportError); the disk fix itself validated
> (working 21.0 GB total, /tmp 2683.8 GB free). v3 merges + saves
> **before** installing llama.cpp, pins `transformers==4.49.0` /
> `peft==0.14.0` exactly, and smoke-imports Qwen2Config in the deps
> cell so any breakage fails in ~1 minute, not after the build.
> Import as a new notebook (e.g. `raksha-agi-v1-0-merge-gguf-rescue-v3`).

## English steps
1. **Import the notebook:** Kaggle → Code → New Notebook → File → Import
   Notebook → upload `raksha-agi-merge-gguf.ipynb`.
2. **Settings (right panel):** Accelerator = **GPU T4 x2**, Internet = **ON**.
3. **Attach the training output:** Add Input → search your notebooks →
   select the output of `raksha-agi-v1-0-train-7b-defensive-security`.
   This puts `checkpoint-1200` and `checkpoint-1400` under `/kaggle/input`;
   the notebook automatically picks checkpoint-1400. (Do **not** attach
   `raksha-agi-dataset` — no training data is needed.)
4. **Run:** click **Save & Run All** (important — this makes the GGUF output
   persist). Do not just run cells interactively.
5. **Wait ~1 hour:** dependency install + import smoke, base-model
   download (~15 GB, cache purged before merged save), CPU merge,
   then llama.cpp clone/build,
   GGUF Q4_K_M export. Smoke tests are skipped (passed in v1).
6. **Download outputs:** `raksha-agi-v1.0-q4_k_m.gguf` (~4.7 GB) and
   `training_summary.json` (honest timeout + v1 disk-full record, trainer
   metrics, smoke results from v1, SHA256). No adapter folder is written
   in v2 — the adapter stays in the training notebook's Output.
7. **Run locally:** put the GGUF beside `Modelfile`, then
   `ollama create raksha-agi -f Modelfile` and `ollama run raksha-agi`.
8. **Evaluate:** `python eval/run_eval.py --base-url http://localhost:11434 --model raksha-agi`

### If it fails
- *"No adapter_model.safetensors under /kaggle/input"* → the training
  notebook's output was not attached (step 3). Attach it and re-run.
- Smoke tests are off by default in v2 (`RUN_SMOKE=False`; all passed in
  v1). If re-enabled and they fail, the merge still proceeds and the
  error is recorded in `training_summary.json`.
- *Disk full again?* Check the `[disk:...]` log lines — they show free
  space before/after each big step and which intermediate (f16/q8_0)
  was chosen.
- Re-running from the top is safe; nothing is trained, so a re-run only
  repeats the merge/export (~1 h).

## বাংলা ধাপসমূহ (সহজ করে)
1. **নোটবুক ইমপোর্ট করুন:** Kaggle → Code → New Notebook → File → Import
   Notebook → `raksha-agi-merge-gguf.ipynb` আপলোড করুন।
2. **সেটিংস:** ডান পাশের প্যানেলে Accelerator = **GPU T4 x2**, Internet = **ON** করুন।
3. **ট্রেনিং আউটপুট যোগ করুন:** Add Input → আপনার নোটবুক খুঁজুন →
   `raksha-agi-v1-0-train-7b-defensive-security`-এর Output সিলেক্ট করুন।
   এতে checkpoint-1400 পাওয়া যাবে; নোটবুক নিজেই সেটা বেছে নেবে।
   ডেটাসেট যোগ করার দরকার নেই — এখানে কোনো ট্রেনিং হবে না।
4. **রান করুন:** **Save & Run All** বাটনে ক্লিক করুন — এতে GGUF ফাইল সেভ থাকবে।
5. **অপেক্ষা করুন:** আনুমানিক **১ ঘণ্টা** (মডেল ডাউনলোড + merge + GGUF তৈরি)।
   v2-তে ডিস্ক ফুল হওয়ার সমস্যা ঠিক করা হয়েছে — cache আগে মুছে ফেলা হয়।
6. **ডাউনলোড করুন:** Output থেকে `raksha-agi-v1.0-q4_k_m.gguf` এবং
   `training_summary.json` ডাউনলোড করুন।
7. **নিজের PC-তে চালান:** GGUF ফাইলটি `Modelfile`-এর পাশে রেখে
   `ollama create raksha-agi -f Modelfile` তারপর `ollama run raksha-agi`।
8. **সমস্যা হলে:** "No adapter found" লিখলে বুঝবেন ধাপ ৩-এ ট্রেনিং
   নোটবুকের Output যোগ করা হয়নি — যোগ করে আবার রান করুন।
