# Kaggle Run Guide — Raksha-AGI v1.0
**Developed by Shiboshree Roy**

## English steps
1. **Create the dataset:** Kaggle -> Datasets -> New Dataset. Upload these 3 files
   from this package: `data/train.jsonl`, `data/val.jsonl`, `eval/eval_tasks.jsonl`.
   Name it e.g. `raksha-agi-dataset`. Keep it **private** if you prefer.
2. **Import the notebook:** Kaggle -> Code -> New Notebook -> File -> Import Notebook
   -> upload `raksha-agi-train.ipynb`.
3. **Settings (right panel):** Accelerator = **GPU T4 x2**, Internet = **ON**.
4. **Attach data:** Add Input -> your `raksha-agi-dataset`.
5. **Run:** click **Save & Run All** (important — this makes outputs persist).
   Do not just run cells interactively; a committed run is what saves the GGUF.
6. **Wait:** estimated **3.5–7 hours** training (11,623 rows, 2 epochs, 7B QLoRA
   on T4 x2) + ~30–60 min merge/GGUF export. Kaggle weekly GPU quota is 30 h;
   a single session can run up to ~12 h.
7. **Download outputs:** `raksha-agi-v1.0-q4_k_m.gguf` (~4.7 GB) and
   `training_summary.json` (metrics, smoke checks, SHA256). Also keep the
   adapter folder if you want to re-merge later.
8. **Run locally:** put the GGUF beside `Modelfile`, then
   `ollama create raksha-agi -f Modelfile` and `ollama run raksha-agi`.
9. **Evaluate:** `python eval/run_eval.py --base-url http://localhost:11434 --model raksha-agi`

### If you hit CUDA out-of-memory
In the config cell set `PER_DEVICE_BATCH = 1`, `GRAD_ACCUM = 16`, and if still
OOM, `MAX_LENGTH = 1024`. Then Save & Run All again.

### If the run fails midway
Checkpoints are saved every 200 steps; the merge cell automatically uses the
latest `checkpoint-*` adapter. Re-running the notebook from the top is safe —
but note a fresh committed run starts training from scratch, so prefer fixing
the cause (usually dataset attachment or OOM) before restarting.

## বাংলা ধাপসমূহ (সহজ করে)
1. **ডেটাসেট বানান:** Kaggle -> Datasets -> New Dataset. এই প্যাকেজ থেকে ৩টি ফাইল
   আপলোড করুন: `data/train.jsonl`, `data/val.jsonl`, `eval/eval_tasks.jsonl`।
   নাম দিন `raksha-agi-dataset`।
2. **নোটবুক ইমপোর্ট করুন:** Kaggle -> Code -> New Notebook -> File -> Import Notebook
   -> `raksha-agi-train.ipynb` আপলোড করুন।
3. **সেটিংস:** ডান পাশের প্যানেলে Accelerator = **GPU T4 x2**, Internet = **ON** করুন।
4. **ডেটা যোগ করুন:** Add Input -> আপনার `raksha-agi-dataset` সিলেক্ট করুন।
5. **রান করুন:** **Save & Run All** বাটনে ক্লিক করুন। এটাই সবচেয়ে গুরুত্বপূর্ণ —
   এতে আউটপুট (GGUF ফাইল) সেভ থাকবে।
6. **অপেক্ষা করুন:** আনুমানিক **৩.৫–৭ ঘণ্টা** ট্রেনিং + ৩০–৬০ মিনিট GGUF তৈরি।
7. **ডাউনলোড করুন:** Output থেকে `raksha-agi-v1.0-q4_k_m.gguf` এবং
   `training_summary.json` ডাউনলোড করুন।
8. **নিজের PC-তে চালান:** GGUF ফাইলটি `Modelfile`-এর পাশে রেখে
   `ollama create raksha-agi -f Modelfile` তারপর `ollama run raksha-agi`।
9. **মেমরি (OOM) সমস্যা হলে:** কনফিগ সেলে `PER_DEVICE_BATCH = 1`,
   `GRAD_ACCUM = 16` করুন, প্রয়োজনে `MAX_LENGTH = 1024`।
