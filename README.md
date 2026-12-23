# Advent of vibes

Attempt at throwing the advent of code problems at a local LLM.

# Host machine:

|||
|---------|-----------------------|
| OS      | Windows 11            |
| CPU     | AMD Ryzen 9800x3D     |
| RAM     | 96 GB DDR5 6400       |
| GPU     | RTX 2080 Ti 11 GB     |
| Strata  | 0.2.24, engine 0.1.72 |
| Model   | Qwen 3.8 Flash Next   |
| Quant   | Unsloth IQ3_XXS 3.1   |
| Harness | Pi-bolt 1.7.0         |

The model is being served from Windows, but tests and harness is running in
WSL. It gets ~1000 tps prefill and ~50 tps decode.

# Wall clock generation times

These times were _very_ scientifically captured using a manual stopwatch. The
"time to solution" were recorded when the model had a program that produced the
correct answer. Time to output done contains general model faffing about, the
model fighting with the language server, report generation, and benchmarking.

| Day    | Time to solution (part 1) | Time to output done | Pi-bolt stats                       |
|--------|---------------------------|---------------------|-------------------------------------|
| Day 1  | 0:03:48.62                | 0:09:40.51          |  ↑39k ↓18k R1.1M CH98.7% 18.4%/262k |
| Day 2  | 0:05:27.40                | 0:08:19.67          |  ↑29k ↓18k R836k CH99.9% 17.6%/262k |
| Day 3  | 0:05:33.85                | 0:14:17.84          |  ↑48k ↓29k R1.5M CH99.9% 23.1%/262k |
| Day 4  | 0:06:16.22                | 0:11:03.51          |  ↑38k ↓24k R1.2M CH99.5% 20.7%/262k |
| Day 5  | 0:07:21.08                | 0:10:09.00          |  ↑42k ↓21k R1.1M CH99.7% 21.8%/262k |
| Day 6  | 0:10:08.87                | 0:25:46.04          | ↑110k ↓52k R3.4M CH99.9% 35.1%/262k |
| Day 7  | 0:12:40.43                | 0:26:34.48          |  ↑43k ↓55k R2.3M CH99.8% 32.5%/262k |
| Day 8  | 0:08:16.75                | 0:17:28.10          |  ↑59k ↓35k R3.1M CH99.1% 26.7%/262k |
| Day 9  | 1:01:26.26 (06:19.63)     | 1:37:17.55          | ↑306k ↓173k R10M CH99.8% 34.9%/262k |
| Day 10 | 0:48:33.91                | 1:04:28.91          | ↑39k ↓81k R3.8M CH100.0% 43.2%/262k |
| Day 11 | 0:10:34.15 (05:44.71)     | 0:35:57.47          | ↑154k ↓68k R3.5M CH99.9% 20.6%/262k |
| Day 12 | 0:05:14.54                | 0:25:06.74          |  ↑80k ↓52k R1.6M CH99.4% 31.2%/262k |

# Qwen 4


| Day    | Time to solution (part 1) | Time to output done | Pi-bolt stats                       |
|--------|---------------------------|---------------------|-------------------------------------|
| Day 1  | 0:02:35.53                | 0:03:51.69          | ↑59k ↓15k R743k CH99.8% 3.9%/1.0M |
