# Mine on Edar

You predict where five satellites will be 1, 3, 6, 12 and 24 hours from now, and how sure you are. A CPU is enough.

**Right now it is two satellites.** GFZ, the source for GRACE-FO 1 and 2 and TerraSAR-X, [went off the public network](https://www.gfz.de/) on 31 December 2026. Until it is back, practice and
the model arena leave those three out and score Sentinel-1C and 1D. Nothing in your model has to change.

**Practice first, without a wallet.** This replays recent days with only the files that were out at the time, and scores you with
the real rules:

    git clone https://github.com/PugarHuda/edar && cd edar
    python -m venv venv && . venv/bin/activate && pip install -r requirements.txt
    cp model_awal.py mymodel.py          # the free model; change tebak()
    python latihan.py mymodel            # 10 rounds, takes some minutes; `latihan.py mymodel 28` is surer

[![a new miner](https://github.com/PugarHuda/edar/actions/workflows/miner-baru.yml/badge.svg)](https://github.com/PugarHuda/edar/actions/workflows/miner-baru.yml)
Every Monday an empty machine runs these commands with 6 rounds. On 30 Dec 2026 it took about two minutes from clone to score.

With Docker instead: `docker build -t edar . && docker run --rm edar` practises with the free model; the lines at the top of the `Dockerfile` show how to mine with it.

`model.py` is our better model. It is public too, but an exact copy of a miner that was there first earns nothing.
Your sigmas come from `data/sigma_mymodel.json` if you make one (same shape as `data/ref.json`); otherwise the reference is used. A row may have a seventh number: the correlation between your errors up and along the track (-0.99 to 0.99). A satellite that is too low runs ahead, so
it is usually strong; stating it raised our honesty score in December from 0.40 to 0.51. Our miner learns it by itself.
Either way the miner corrects them with its own settled misses (`jujur.py`). That alone does not get the free model paid.

**Where is the most to win?** In solar storms. In the two we tested, our stated uncertainty was 7 to 13 times too small, and 24 hours ahead our better model was no better than the free
one (`bukti-badai.txt`, errors of every forecast in `data/badai.jsonl`). Our miner now uses one simple rule for it (`storm` in `jujur.py`); it still scores below zero in a storm.

**No wallet? Use the model arena.** The short way is in your browser: [write a model, test it, hand it in](https://colab.research.google.com/github/PugarHuda/edar/blob/main/model.ipynb) (Google Colab, about ten minutes). The errors of our models on past rounds are also a
[dataset on Hugging Face](https://huggingface.co/datasets/PugarHuda/edar-orbit-forecasts). Open a pull request that adds `models/yourname.py` (start from
[models/contoh.py](models/contoh.py)). GitHub scores it on the last 10 rounds and shows the table on the page of the check. It is practice: those days are
over, so a model could look the answer up, and we read the code before we believe a score. After it is merged it stays in the [ranking](https://pugarhuda.github.io/edar/model.html), scored again twice a week,
and it joins the **live league**: twice a day GitHub lets every merged model forecast the next round of the subnet and publishes the result before the round starts (`liga.py`).
The rules are the same and no wallet is needed. Nobody is paid there; the page shows what the rules would have given.

**Seasons.** Every 28 rounds (two weeks) are a season. The first one runs from 30 December 2026 to 13 January 2027. The best average in each mechanism is its champion, if luck is ruled out at 99%; otherwise there is none. It is a title and
pays nothing extra. Standing on the [results page](https://pugarhuda.github.io/edar/papan.html). Joining late is fine for the pay, which goes round by round, but a round you were not there for counts against the title.

**Then join.** You need a testnet wallet with a little test TAO. **No server, no public IP, no open port:** your whole forecast is sealed on the chain itself, and the chain
opens it when the round starts. A laptop behind any router will do; it only has to be on twice a day, in the last 15 minutes before a round. Handing in cost 0.0004 test TAO when we tried. NetUID **823**.

    btcli tx burned-register --netuid 823 -w WALLET -H HOTKEY -n test
    python simpul.py miner --netuid 823 --wallet WALLET --hotkey HOTKEY --folder m --model mymodel

**Computer not always on?** Add `--once`. It makes one forecast for the next round, seals it on the chain and stops, in a few minutes. Any moment before the round starts is good, but the last
hour gives the freshest orbits. Rounds start at about 03:11 and 15:11 UTC. A missed round costs something (see below), so let `cron` or the Windows Task Scheduler run it twice a day if you can.

**What to expect**
- Two rounds a day. A round settles about 32 hours after it starts.
- Nothing is paid before 6 settled rounds, and only a lead that is proven at 99% counts. On old data our better model got there after 16 or 17 rounds, more than a week. The proof takes your best start day by itself: bad first rounds do not stay with you, and a second account with the same model brings nothing.
- Handing in the free model earns nothing. A missed round counts as a bit worse than the free model: one power cut costs about a third of the pay for the position, not two weeks of proof.
  Who is missing in the newest round is not paid in that round, and a miner that stops loses its place.
- Seniority counts: whoever is first with an improvement is paid for it. Among miners that start in the same round, the one that registered first counts as first.

Results are on the [testnet page](https://pugarhuda.github.io/edar/papan.html). Problems: open an issue on GitHub.

One run of the practice tool with `model.py` on the last 6 rounds (30 Dec 2026): better than the free model in 4 of 6, and not proven
yet, so 0% pay. That is normal: 6 rounds are the minimum, not the usual number.
