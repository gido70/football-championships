cd /home/claude/vid3
T=190; N=8
for k in $(seq 0 $((N-1))); do a=$(python3 -c "print($T*$k/$N)"); b=$(python3 -c "print($T*($k+1)/$N)"); python3 rend.py v3 $k $a $b & done
wait; echo done
