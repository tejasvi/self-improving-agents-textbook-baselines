#!/bin/bash
# containers: no metadata service (DNS only), no internal network, no host ports except the model proxy
set -eu
iptables -F DOCKER-USER
iptables -A DOCKER-USER -o ens4 -d 169.254.169.254 -p udp --dport 53 -j RETURN
iptables -A DOCKER-USER -o ens4 -d 169.254.169.254 -p tcp --dport 53 -j RETURN
for n in 169.254.0.0/16 10.0.0.0/8 192.168.0.0/16 172.16.0.0/12 100.64.0.0/10; do iptables -A DOCKER-USER -o ens4 -d $n -j REJECT; done
iptables -N SHI-IN 2>/dev/null || iptables -F SHI-IN
iptables -C INPUT -j SHI-IN 2>/dev/null || iptables -I INPUT -j SHI-IN
iptables -A SHI-IN -i ens4 -j RETURN
iptables -A SHI-IN -i lo -j RETURN
iptables -A SHI-IN -p tcp -d 172.17.0.1 --dport 8080 -j RETURN
iptables -A SHI-IN -m conntrack --ctstate ESTABLISHED,RELATED -j RETURN
iptables -A SHI-IN -j REJECT
iptables -S DOCKER-USER; iptables -S SHI-IN
