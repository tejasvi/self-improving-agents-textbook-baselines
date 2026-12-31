#!/bin/bash
set -u; L=$HOME/pilot/ledger; PY=$HOME/pilot/pvenv/bin/python
sudo -n iptables -S DOCKER-USER | grep -q 169.254.0.0/16 || { echo "containers not locked down"; exit 2; }
[ -s $L/proxy_secret ] || (umask 077; head -c 32 /dev/urandom > $L/proxy_secret)
[ -S $L/proxy.sock ] && kill -0 "$(cat $L/proxy.pid 2>/dev/null)" 2>/dev/null && { echo already up; exit 0; }
setsid nohup $PY -I $HOME/pilot/infra/llm_proxy_tb.py --sock $L/proxy.sock --registry $L/registry.json --ledger $L/ledger.jsonl --global-cap "$(cat $L/global_cap.txt)" --stopfile $HOME/pilot/STOP >> $L/proxy.log 2>&1 < /dev/null &
echo $! > $L/proxy.pid; for i in $(seq 40); do [ -S $L/proxy.sock ] && break; sleep .5; done
setsid nohup $PY -I $HOME/pilot/infra/tcp_uds_fwd.py 172.17.0.1 8080 $L/proxy.sock >> $L/fwd.log 2>&1 < /dev/null &
echo $! > $L/fwd.pid; sleep 1; tail -1 $L/proxy.log
