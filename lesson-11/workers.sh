vine_factory -T slurm -M galaxies-ana \
    --cores 4 --memory 8000 --disk 16000 \
    --min-workers 0 --max-workers 10 \
    --batch-options="--time=02:00:00 --partition=NAME"
