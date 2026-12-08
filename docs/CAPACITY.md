# How many students can use VidyaVoice at the same time?

## Short answer
| Setup | Phones at the same time | What limits it |
|---|---|---|
| Pi 4 built-in hotspot, **standard** WiFi firmware | **7** | Pi WiFi chip firmware |
| Pi 4 built-in hotspot, **minimal** WiFi firmware (setup does this automatically) | **≈ 19** | Pi WiFi chip firmware |
| Pi 4 + ordinary WiFi router in Access Point mode (`tools/router_mode.sh`) | **≈ 50–100+** (depends on the router) | The router's WiFi; the Pi server has headroom |

The **server software is not the bottleneck**. The **WiFi** is.

## Measured server load test (tools/load_test.py)
Test setup:
- The server ran on **one CPU core** of a cloud VM (Waitress, 12 threads), using the full 12.47 lakh question bank.
- Each virtual student behaves like a child:
  - opens the page (HTML, CSS, JS, font), logs in, opens home and a subject,
  - takes a 10-question quiz (or a 20-question test 1 time in 5), thinking 6 s per question,
  - submits, then checks home and the leaderboard.
- All students start within the first 5 seconds (the "everyone opens at once" moment).

| Students | Requests/s | p50 | p95 | p99 | Errors |
|---:|---:|---:|---:|---:|---:|
| 100 | 20 | 1 ms | 10 ms | 30 ms | 0 |
| 200 | 41 | 2 ms | 29 ms | 107 ms | 0 |
| 400 | 81 | 123 ms | 308 ms | 532 ms | 0 |
| 600 | 121 | 298 ms | 600 ms | 755 ms | 0 |

Stress test (children 12× faster than real, think 0.5 s/question):

| Students | Requests/s | p95 | Errors |
|---:|---:|---:|---:|
| 300 | 302 | 48 ms | 0 |
| 500 | 427 | 497 ms | 0 |
| 800 | 454 (ceiling) | 1.5 s | 0 |

**One real child generates about 0.2 requests per second.** Throughput topped out at about 450 requests/s, which is roughly 2,000 active children per core for this VM, with no failed request.

### Raspberry Pi 4 estimate
A Pi 4 core runs Python roughly **4–6× slower** than the VM core used here. That puts it at about **75–110 requests/s**, or roughly **350–500 active children** on the server side.

This is an estimate; please measure on your own Pi with `python3 tools/load_test.py --students 20 50 100`. Run it from a laptop on the Pi's network so the test tool doesn't steal the Pi's CPU.

## Bug found and fixed by this test
Waitress allows only **100 open connections** by default. Each phone browser keeps up to **6** connections open, so after about 17 phones, new children waited up to **57 seconds** for the first page.

v4 now starts Waitress with:
- `connection_limit=3000`, `backlog=2048`
- `asyncore_use_poll=True` (no 1024-socket ceiling)
- `channel_timeout=60`

The systemd service also sets `LimitNOFILE=8192`.

## Tips for a smooth class
- For more than 19 phones, use a router: `sudo bash tools/router_mode.sh`. Phones then open http://10.43.0.1:5000.
- Use a good **A1/A2 microSD card**. The first quizzes after boot read from the card; a background warm-up preloads the index.
- Ask children to open the page a few seconds apart (row by row). That's polite to the WiFi, though the server copes either way.
- Check health any time: `bash tools/check_network.sh`

Sources on the WiFi limit:
- [Home Assistant OS issue #3502](https://github.com/home-assistant/operating-system/issues/3502): Pi 4 AP mode has a 7-client limit, and the minimal firmware allows about 19.
- [RaspAP FAQ](https://docs.raspap.com/faq/): `update-alternatives --config cyfmac43455-sdio.bin`, about 19 clients.
