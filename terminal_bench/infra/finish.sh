#!/bin/bash
# waits for stage 2, swaps to the fixed proxy when no job that needs the old one runs, then runs the remaining repeats
cd ~/pilot; exec > finish.log 2>&1
alive(){ for f in cfg/$1.pid; do [ -e $f ] && kill -0 $(cat $f) 2>/dev/null && return 0; done; return 1; }
while alive 's2_*' || alive 't?_claude*' || alive 'q2_claude*'; do sleep 20; done
date -u; echo "main batch over"; python3 infra/mkrep.py | tee cfg/mkrep.out
kill $(cat ledger/proxy.pid) $(cat ledger/fwd.pid); sleep 3; rm -f ledger/proxy.sock
sed 's/llm_proxy_tb.py --sock/llm_proxy_tb_v2.py --sock/' infra/start_proxy.sh > infra/start_proxy_v2.sh; bash infra/start_proxy_v2.sh
curl -s http://172.17.0.1:8080/spent || { echo "PROXY DOWN"; exit 1; }
for j in $(cut -d' ' -f1 cfg/mkrep.out | grep '^t[12]_gemini\|^q2_gemini\|^g2_\|^x2_'); do bash infra/go.sh $j; done
sleep 20; while alive 't?_*' || alive 'q2_*' || alive 'g2_*' || alive 'x2_*'; do sleep 20; done; date -u; echo ALL_DONE
