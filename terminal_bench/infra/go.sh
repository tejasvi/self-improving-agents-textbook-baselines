#!/bin/bash
# go.sh NAME : run job cfg/NAME.json detached
cd ~/pilot; sudo -n iptables -S DOCKER-USER | grep -q 169.254.0.0/16 || { echo "not locked down"; exit 2; }
export PYTHONPATH=$HOME/pilot/infra PATH=$HOME/pilot/hvenv/bin:$PATH HARBOR_TELEMETRY=0 DO_NOT_TRACK=1
setsid nohup harbor run -y -c cfg/$1.json > cfg/$1.log 2>&1 < /dev/null &
echo $! > cfg/$1.pid; echo started $1 $!
