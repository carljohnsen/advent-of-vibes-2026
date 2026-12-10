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

| Day   | Time to solution | Time to output done | Pi-bolt stats                       |
|-------|------------------|---------------------|-------------------------------------|
| Day 1 | 03:48.62         | 09:40.51            |  ↑39k ↓18k R1.1M CH98.7% 18.4%/262k |
| Day 2 | 05:27.40         | 08:19.67            |  ↑29k ↓18k R836k CH99.9% 17.6%/262k |
| Day 3 | 05:33.85         | 14:17.84            |  ↑48k ↓29k R1.5M CH99.9% 23.1%/262k |
| Day 4 | 06:16.22         | 11:03.51            |  ↑38k ↓24k R1.2M CH99.5% 20.7%/262k |
| Day 5 | 07:21.08         | 10:09.00            |  ↑42k ↓21k R1.1M CH99.7% 21.8%/262k |
| Day 6 | 10:08.87         | 25:46.04            | ↑110k ↓52k R3.4M CH99.9% 35.1%/262k |
| Day 8 | 08:16.75         | 17:28.10            |  ↑59k ↓35k R3.1M CH99.1% 26.7%/262k |

