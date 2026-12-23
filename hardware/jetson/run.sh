#!/bin/bash
cd /home/kmit/Desktop/terravigil
unset QT_QPA_PLATFORM
python3 -u start_terravigil.py \
>> /home/kmit/Desktop/terravigil/terravigil.log 2>&1
