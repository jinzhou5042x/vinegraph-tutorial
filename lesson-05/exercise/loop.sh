for f in stations/*.txt
do
    sort -k3nr $f | head -n 1 > $f.top
done
cat stations/*.top | sort -k3nr | head -n 1
