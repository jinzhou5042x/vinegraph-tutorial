for f in tiles/*.npy
do
    python3 find.py $f > $f.csv &
done
wait
cat tiles/*.csv > catalog.csv
sort -t, -k4,4nr catalog.csv | head -n 3
